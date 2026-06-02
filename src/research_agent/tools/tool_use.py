from __future__ import annotations

import json
import logging
from typing import Any

from research_agent.agents.critic import CriticAgent
from research_agent.agents.hypothesis import HypothesisAgent
from research_agent.models.api import ChatToolSchema
from research_agent.models.domain import Critique, Paper, ResearchPlan, ToolCallRecord
from research_agent.models.state import HistoryEntry, ResearchState, WorkflowEvent
from research_agent.services.inference import InferenceClient
from research_agent.tools.base import PlannerAction, ToolResponse
from research_agent.tools.critic_tool import CriticTool
from research_agent.tools.file_tools import FileTool
from research_agent.tools.human_approval import HumanApprovalGateTool
from research_agent.tools.hypothesis_tool import HypothesisTool
from research_agent.tools.research_tool import ResearchTool

logger = logging.getLogger(__name__)


class ToolUse:
    """Tool definitions, dispatch, and state updates for the planner loop."""

    def __init__(
        self,
        inference_client: InferenceClient,
        research_tool: ResearchTool | None = None,
        hypothesis_tool: HypothesisTool | None = None,
        critic_tool: CriticTool | None = None,
        human_approval_gate: HumanApprovalGateTool | None = None,
        file_tool: FileTool | None = None,
        planner_name: str = "planner",
    ) -> None:
        self.inference_client = inference_client
        self.planner_name = planner_name
        self.file_tool = file_tool or FileTool()
        self.research_tool = research_tool or ResearchTool()
        self.hypothesis_tool = hypothesis_tool or HypothesisTool(
            hypothesis_agent=HypothesisAgent(inference_client=self.inference_client),
            file_tool=self.file_tool,
        )
        self.critic_tool = critic_tool or CriticTool(
            critic_agent=CriticAgent(inference_client=self.inference_client),
            file_tool=self.file_tool,
        )
        self.human_approval_gate = human_approval_gate or HumanApprovalGateTool()

    def tool_schemas(self) -> list[ChatToolSchema]:
        return [
            self._tool_schema(
                name="research",
                description=(
                    "Search research paper repository for literature relevant to specified questions. "
                    "Use complete, standalone search queries that include precise technical keywords; "
                    "do not pass vague follow-up instructions such as 'more specific' or "
                    "'look for limitations'."
                ),
                properties={
                    "subquestions": {
                        "type": "array",
                        "items": {"type": "string"},
                        "description": (
                            "Fully specified, standalone keyword queries for search in the arXiv "
                            "research paper catalog. Each item must include enough detail to work "
                            "as an independent arXiv query. Good: 'test-time planning language "
                            "models mathematical reasoning benchmarks' Bad: 'more specific "
                            "benchmarks'."
                        ),
                    },
                    "max_results": {
                        "type": "integer",
                        "minimum": 1,
                        "maximum": 20,
                        "description": "Maximum arXiv results per subquestion.",
                    },
                    "subtopics": {
                        "type": "array",
                        "items": {"type": "string"},
                        "description": "High-level topic decomposition for the research plan.",
                    },
                    "retrieval_objectives": {
                        "type": "array",
                        "items": {"type": "string"},
                        "description": "What the retrieval step should learn for downstream agents.",
                    },
                },
                required=["subquestions"],
            ),
            self._tool_schema(
                name="file_write",
                description="Write content to a file. You provide the filepath and content.",
                properties={
                    "filepath": {
                        "type": "string",
                        "description": (
                            "File path to write. Relative paths are written under the artifacts "
                            "file directory."
                        ),
                    },
                    "content": {
                        "type": "string",
                        "description": "Content to put in the file. Can be in any format.",
                    },
                },
                required=["filepath", "content"],
            ),
            self._tool_schema(
                name="file_read",
                description="Read a previously written file.",
                properties={
                    "filepath": {
                        "type": "string",
                        "description": "Path returned by file_write or a relative context filename.",
                    },
                },
                required=["filepath"],
            ),
            self._tool_schema(
                name="hypothesis",
                description="Ask the hypothesis subagent to generate one hypothesis from a context file.",
                properties={
                    "topic": {
                        "type": "string",
                        "description": "Original user research topic.",
                    },
                    "context_file": {
                        "type": "string",
                        "description": (
                            "Explicit background research file path returned by file_write. Do not "
                            "use a default, inferred, or hardcoded file path."
                        ),
                    },
                },
                required=["topic", "context_file"],
            ),
            self._tool_schema(
                name="critic",
                description=(
                    "Ask the critic subagent to rate hypotheses for novelty, feasibility, "
                    "literature support, scope/specificity, and overall quality, with "
                    "natural-language comments."
                ),
                properties={
                    "topic": {
                        "type": "string",
                        "description": "Original user research topic.",
                    },
                    "context_file": {
                        "type": "string",
                        "description": (
                            "Explicit background research file path returned by file_write. Do not "
                            "use a default, inferred, or hardcoded file path."
                        ),
                    },
                    "hypotheses": {
                        "type": "array",
                        "items": {"type": "string"},
                        "description": "Hypothesis strings returned by the hypothesis tool.",
                    },
                },
                required=["topic", "context_file", "hypotheses"],
            ),
            self._tool_schema(
                name="human_approval_gate",
                description=(
                    "Present a sufficiently strong hypothesis to the user and ask for a yes/no "
                    "approval answer."
                ),
                properties={
                    "topic": {
                        "type": "string",
                        "description": "Original user research topic.",
                    },
                    "hypotheses": {
                        "type": "array",
                        "items": {"type": "string"},
                        "description": "Candidate hypothesis strings to present for approval.",
                    },
                    "critique": self._critique_schema(),
                },
                required=["topic", "hypotheses", "critique"],
            ),
            self._tool_schema(
                name="finish",
                description="End planner execution when no further tool call is appropriate.",
                properties={
                    "status": {
                        "type": "string",
                        "enum": ["rejected", "awaiting_human_review"],
                        "description": "Final workflow status.",
                    },
                    "decision": {
                        "type": "string",
                        "description": "Final decision label.",
                    },
                    "reason": {
                        "type": "string",
                        "description": "Concise reason for stopping.",
                    },
                },
                required=["status", "decision", "reason"],
            ),
        ]

    def parse_tool_action(self, response: object) -> PlannerAction | None:
        choices = getattr(response, "choices", [])
        if not choices:
            return None
        tool_calls = getattr(choices[0].message, "tool_calls", None) or []
        if not tool_calls:
            return None
        tool_call = tool_calls[0]
        arguments = json.loads(tool_call.function.arguments or "{}")
        return PlannerAction(
            tool_name=tool_call.function.name,
            arguments=arguments,
        )

    def tool_observation_prompt(self, response: ToolResponse) -> str:
        return (
            "Tool observation:\n"
            f"{json.dumps(response.model_dump(), indent=2)}\n\n"
            "Choose the next planner action as JSON."
        )

    def dispatch(self, state: ResearchState, action: PlannerAction) -> ToolResponse:
        arguments = action.arguments
        tool_name = action.tool_name
        if tool_name == "research":
            subquestions = list(arguments.get("subquestions", []))
            if state.critique is not None:
                state.revision_count += 1
                state.events.append(
                    WorkflowEvent(
                        type="revision_requested",
                        payload={
                            "revision_count": state.revision_count,
                            "overall_score": state.critique.overall_score,
                            "subquestions": subquestions,
                        },
                    )
                )
            self._capture_research_plan(state, arguments)
            return self.research_tool(
                subquestions=subquestions,
                max_results=int(arguments.get("max_results", 5)),
            )
        if tool_name == "file_write":
            return self.file_tool.write(
                filepath=str(arguments["filepath"]),
                content=str(arguments["content"]),
            )
        if tool_name == "file_read":
            return self.file_tool.read(filepath=str(arguments["filepath"]))
        if tool_name == "hypothesis":
            self._require_context_file_argument(arguments, tool_name)
            return self.hypothesis_tool(
                topic=str(arguments.get("topic", state.topic)),
                context_file=str(arguments["context_file"]),
            )
        if tool_name == "critic":
            self._require_context_file_argument(arguments, tool_name)
            hypotheses = [str(item) for item in arguments.get("hypotheses", [])]
            return self.critic_tool(
                topic=str(arguments.get("topic", state.topic)),
                hypotheses=hypotheses,
                context_file=str(arguments["context_file"]),
            )
        if tool_name == "human_approval_gate":
            hypotheses = [str(item) for item in arguments.get("hypotheses", [])]
            critique = Critique.model_validate(arguments["critique"])
            return self.human_approval_gate(
                topic=str(arguments.get("topic", state.topic)),
                hypotheses=hypotheses,
                critique=critique,
            )
        raise ValueError(f"Unsupported planner tool: {tool_name}")

    def record_response(
        self,
        state: ResearchState,
        action: PlannerAction,
        response: ToolResponse,
    ) -> None:
        state.tool_calls.append(
            ToolCallRecord(
                tool_name=response.tool_name,
                arguments=action.arguments,
                summary=response.summary,
                next_steps=response.next_steps,
            )
        )
        state.history.append(
            HistoryEntry(agent=f"tool:{response.tool_name}", summary=response.summary)
        )
        logger.info(
            "planner tool result tool=%s topic=%r summary=%r result=%s next_steps=%s",
            response.tool_name,
            state.topic,
            response.summary,
            self._tool_result_log_payload(response),
            response.next_steps,
        )
        state.events.append(
            WorkflowEvent(
                type="tool_called",
                payload={
                    "tool_name": response.tool_name,
                    "summary": response.summary,
                    "next_steps": response.next_steps,
                },
            )
        )

    def apply_response(self, state: ResearchState, response: ToolResponse) -> None:
        if response.tool_name == "research":
            self._merge_research_response(state, response)
            state.status = "researching"
            return
        if response.tool_name == "file_write":
            path = str(response.data["path"])
            state.research_context_file = path
            if path not in state.artifact_files:
                state.artifact_files.append(path)
            state.status = "synthesizing_research"
            state.events.append(
                WorkflowEvent(type="research_context_written", payload={"path": path})
            )
            return
        if response.tool_name == "hypothesis":
            state.hypotheses = self._hypotheses_from_tool_response(response)
            state.status = "generating_hypothesis"
            state.events.append(
                WorkflowEvent(
                    type="hypothesis_generated",
                    payload={"hypothesis_count": len(state.hypotheses)},
                )
            )
            return
        if response.tool_name == "critic":
            raw_critique = response.data.get("critique")
            state.critique = Critique.model_validate(raw_critique) if raw_critique else None
            state.status = "critiquing"
            state.events.append(
                WorkflowEvent(
                    type="critique_completed",
                    payload={
                        "overall_score": state.critique.overall_score if state.critique else None,
                    },
                )
            )
            return
        if response.tool_name == "human_approval_gate":
            state.decision = str(response.data.get("decision", "pending_human_review"))
            state.approval_prompt = str(response.data["approval_prompt"])
            state.status = (
                "approved" if state.decision == "approved" else "human_rejected_hypothesis"
            )
            state.events.append(
                WorkflowEvent(
                    type="human_approval_decision",
                    payload={
                        "decision": state.decision,
                        "approval_prompt": state.approval_prompt,
                    },
                )
            )

    def apply_finish_action(self, state: ResearchState, action: PlannerAction) -> None:
        status = str(action.arguments.get("status", "awaiting_human_review"))
        state.status = status
        state.decision = str(action.arguments.get("decision", status))
        state.events.append(
            WorkflowEvent(
                type="planner_finished",
                payload={
                    "status": state.status,
                    "decision": state.decision,
                    "reason": action.arguments.get("reason"),
                },
            )
        )

    def _tool_schema(
        self,
        name: str,
        description: str,
        properties: dict[str, Any],
        required: list[str],
    ) -> ChatToolSchema:
        return ChatToolSchema(
            function={
                "name": name,
                "description": description,
                "parameters": {
                    "type": "object",
                    "properties": properties,
                    "required": required,
                    "additionalProperties": False,
                },
            }
        )

    def _critique_schema(self) -> dict[str, Any]:
        rating = {"type": "number", "minimum": 0.0, "maximum": 10.0}
        return {
            "type": "object",
            "properties": {
                "novelty": rating,
                "feasibility": rating,
                "literature_support": rating,
                "scope_specificity": rating,
                "overall_score": rating,
                "comments": {"type": "string"},
            },
            "required": [
                "novelty",
                "feasibility",
                "literature_support",
                "scope_specificity",
                "overall_score",
                "comments",
            ],
            "additionalProperties": False,
        }

    def _require_context_file_argument(self, arguments: dict[str, Any], tool_name: str) -> None:
        context_file = str(arguments.get("context_file", "")).strip()
        if not context_file:
            raise ValueError(f"{tool_name} requires an explicit context_file path from file_write.")

    def _capture_research_plan(self, state: ResearchState, arguments: dict[str, Any]) -> None:
        if state.plan is not None:
            return
        state.plan = ResearchPlan(
            subtopics=list(arguments.get("subtopics", [])),
            retrieval_objectives=list(arguments.get("retrieval_objectives", [])),
            search_queries=list(arguments.get("subquestions", [])),
        )
        state.history.append(
            HistoryEntry(agent=self.planner_name, summary="Planner selected initial research call.")
        )
        state.events.append(
            WorkflowEvent(
                type="plan_created",
                payload={
                    "subtopics": state.plan.subtopics,
                    "subquestions": state.plan.search_queries,
                    "source": "planner_action",
                },
            )
        )

    def _tool_result_log_payload(self, response: ToolResponse) -> dict[str, Any]:
        if response.tool_name == "research":
            return {
                "query_count": len(response.data.get("query_results", [])),
                "paper_count": len(response.data.get("papers", [])),
                "paper_titles": [
                    paper.get("title")
                    for paper in response.data.get("papers", [])[:5]
                    if isinstance(paper, dict)
                ],
            }
        if response.tool_name == "file_write":
            return {
                "path": response.data.get("path"),
                "bytes": response.data.get("bytes"),
            }
        if response.tool_name == "file_read":
            content = str(response.data.get("content", ""))
            return {
                "path": response.data.get("path"),
                "bytes": len(content.encode("utf-8")),
                "preview": content[:240],
            }
        if response.tool_name == "hypothesis":
            hypotheses = self._hypotheses_from_tool_response(response)
            return {
                "hypothesis_count": len(hypotheses),
                "hypotheses": hypotheses[:5],
            }
        if response.tool_name == "critic":
            critique = response.data.get("critique") or {}
            return {
                "novelty": critique.get("novelty"),
                "feasibility": critique.get("feasibility"),
                "literature_support": critique.get("literature_support"),
                "scope_specificity": critique.get("scope_specificity"),
                "overall_score": critique.get("overall_score"),
                "comments": critique.get("comments"),
            }
        if response.tool_name == "human_approval_gate":
            return {
                "decision": response.data.get("decision"),
                "approval_prompt": response.data.get("approval_prompt"),
                "hypothesis_count": len(response.data.get("hypotheses", [])),
            }
        return {"data_keys": sorted(response.data.keys())}

    def _hypotheses_from_tool_response(self, response: ToolResponse) -> list[str]:
        if response.data.get("hypothesis"):
            return [str(response.data["hypothesis"])]
        return [str(item) for item in response.data.get("hypotheses", [])]

    def _merge_research_response(self, state: ResearchState, response: ToolResponse) -> None:
        state.papers = [Paper.model_validate(item) for item in response.data.get("papers", [])]
        state.events.append(
            WorkflowEvent(
                type="research_completed",
                payload={
                    "query_count": len(response.data.get("query_results", [])),
                    "paper_count": len(state.papers),
                },
            )
        )
