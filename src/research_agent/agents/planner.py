from __future__ import annotations

from research_agent.agents.base import Agent
from research_agent.models.api import (
    ChatCompletionRequest,
    ChatMessage,
)
from research_agent.models.state import ResearchState, WorkflowEvent
from research_agent.services.inference import InferenceClient
from research_agent.tools.base import PlannerAction
from research_agent.tools.critic_tool import CriticTool
from research_agent.tools.file_tools import FileTool
from research_agent.tools.human_approval import HumanApprovalGateTool
from research_agent.tools.hypothesis_tool import HypothesisTool
from research_agent.tools.research_tool import ResearchTool
from research_agent.tools.tool_use import ToolUse


class PlannerAgent(Agent):
    name = "planner"

    def __init__(
        self,
        inference_client: InferenceClient | None = None,
        research_tool: ResearchTool | None = None,
        hypothesis_tool: HypothesisTool | None = None,
        critic_tool: CriticTool | None = None,
        human_approval_gate: HumanApprovalGateTool | None = None,
        file_tool: FileTool | None = None,
        max_planner_steps: int = 12,
        max_revision_cycles: int = 1,
    ) -> None:
        self.inference_client = inference_client or InferenceClient()
        self.tool_use = ToolUse(
            inference_client=self.inference_client,
            research_tool=research_tool,
            hypothesis_tool=hypothesis_tool,
            critic_tool=critic_tool,
            human_approval_gate=human_approval_gate,
            file_tool=file_tool,
            planner_name=self.name,
        )
        self.max_planner_steps = max_planner_steps
        self.max_revision_cycles = max_revision_cycles

    def run(self, state: ResearchState) -> ResearchState:
        state.status = "planning"
        state.events.append(WorkflowEvent(type="topic_submitted", payload={"topic": state.topic}))
        transcript = self._initial_transcript(state)

        for step_index in range(self.max_planner_steps):
            action = self._next_planner_action(state, transcript, step_index)
            state.events.append(
                WorkflowEvent(
                    type="planner_action_selected",
                    payload={"tool_name": action.tool_name},
                )
            )
            transcript.append(ChatMessage(role="assistant", content=action.model_dump_json()))

            if action.tool_name == "finish":
                self.tool_use.apply_finish_action(state, action)
                return state

            response = self.tool_use.dispatch(state, action)
            self.tool_use.record_response(state, action, response)
            self.tool_use.apply_response(state, response)
            transcript.append(
                ChatMessage(
                    role="user",
                    content=self.tool_use.tool_observation_prompt(response),
                )
            )

            if state.status in {"approved", "awaiting_human_review", "rejected"}:
                return state

        state.status = "awaiting_human_review"
        state.decision = "pending_human_review"
        state.events.append(
            WorkflowEvent(
                type="planner_step_limit_reached",
                payload={"max_planner_steps": self.max_planner_steps},
            )
        )
        return state

    def _initial_transcript(self, state: ResearchState) -> list[ChatMessage]:
        return [
            ChatMessage(role="system", content=self._planner_system_prompt()),
            ChatMessage(role="user", content=self._build_user_prompt(state)),
        ]

    def _next_planner_action(
        self,
        state: ResearchState,
        transcript: list[ChatMessage],
        step_index: int,
    ) -> PlannerAction:
        request = ChatCompletionRequest(
            messages=transcript,
            temperature=0.2,
            max_tokens=2000,
            tools=self.tool_use.tool_schemas(),
            tool_choice="auto",
        )
        response = self.inference_client.chat_sync(request)
        tool_action = self.tool_use.parse_tool_action(response)
        if tool_action is None:
            raise ValueError("Planner response did not include a tool call.")
        return tool_action

    def _planner_system_prompt(self) -> str:
        return (
            "You are the agent for a multi-agent autonomous research generation system."
            "Given a topic, you will conduct reseach and generate a narrow, specific hypothesis for novel research.\n"
            "Here is the suggested workflow to follow:\n"
            "1. Receive the user's research topic and constraints.\n"
            "2. Construct focused research subquestions.\n"
            "3. Call the research tool with queries based on those subquestions to find relevant papers."
            "These queries should just be keywords that reflect the subquestions.\n"
            "4. The research tool returns raw paper metadata only: titles, authors, abstracts, "
            "sources, URLs, and the queries that produced them. It does not synthesize findings for you. "
            "You must inspect the returned papers, decide which content is relevant to the user's topic, "
            "discard off-topic papers, and call file_write to create a curated background research file. "
            "That file should contain the original topic, constraints, relevant papers, concise planner-written "
            "background notes, evidence gaps, limitations visible from the abstracts, and any downstream "
            "context needed by the hypothesis and critic tools.\n"
            "5. Decide whether there is enough information, and if not, "
            "then call research again with deeper or more specific subquestions. "
            "Every research subquestion must be fully specified and self-contained for search "
            "in the research paper catalog. \n"
            "6. Use hypothesis tool with the topic and research context file path.\n"
            "7. Use critic tool with the topic, hypotheses, and research context file path.\n"
            "8. Use the critic output to decide whether to revise by either research more, calling hypothesis "
            "again. Only once the hypothesis is viable, call human_approval_gate to present the "
            "hypothesis to the user and ask for a yes/no approval answer. Otherwise, continue "
            "doing research.\n\n"
            "Available tools:\n"
            '- research: arguments {"subquestions": [str, ...], "max_results": int optional, '
            '"subtopics": [str, ...] optional, "retrieval_objectives": [str, ...] optional}. '
            "Each subquestion must be a complete, standalone arXiv search query/question that "
            "does not depend on prior conversation context. Good: "
            '"test-time planning language models '
            'mathematical reasoning benchmarks?" Bad: "more specific benchmarks". Returns arXiv '
            "paper metadata and the query that produced each result. It does not create summaries, "
            "synthesis, clusters, limitations, or relevance judgments; you must do that before file_write.\n"
            '- file_write: arguments {"filepath": str, "content": str}. Use this when a later '
            "subagent needs substantial context. The content can be plain text, markdown, JSON, or any "
            "format useful for the subagent; it does not need a specific schema. It should include topic, constraints, "
            "retrieval objectives, subquestions, a curated papers list, planner-written background "
            "research notes, relevance judgments, limitations, evidence gaps, open questions, and any "
            "planner notes needed downstream.\n"
            '- file_read: arguments {"filepath": str}. Use this to inspect any saved file.\n'
            '- hypothesis: arguments {"topic": str, "context_file": str}. context_file must be an explicit '
            "path returned by file_write. Do not omit it and do not assume a default or hardcoded file. "
            "Returns one hypothesis and next steps.\n"
            '- critic: arguments {"topic": str, "context_file": str, "hypotheses": [str, ...]}. '
            "context_file must be an explicit path returned by file_write. Do not omit it and do not "
            "assume a default or hardcoded file. "
            "Returns 0.0 to 10.0 ratings for novelty, feasibility, literature support, "
            "scope/specificity, and overall quality, plus natural-language comments. "
            "You decide whether to research more, revise, or proceed to human approval "
            "based on those ratings and comments.\n"
            '- human_approval_gate: arguments {"topic": str, "hypotheses": [str, ...], '
            '"critique": object}. Call only when the hypothesis is topic-aligned, novel enough, '
            "reasonably implementable, and supported by the retrieved literature. It presents the "
            "hypothesis and asks the user to answer yes or no. If the user answers no, continue "
            "planning by revising the hypothesis or doing more research.\n"
            '- finish: arguments {"status": "rejected" | "awaiting_human_review", '
            '"decision": str, "reason": str}. Use finish only when no further tool call is appropriate.\n\n'
            "Every tool call response will include suggested next steps, but you remain responsible for "
            "the final decision about what to call next."
        )

    def _build_user_prompt(self, state: ResearchState) -> str:
        constraints = ", ".join(state.constraints) if state.constraints else "none"
        return (
            f"User research topic: {state.topic}\n"
            f"Constraints: {constraints}\n"
            "Choose the first tool call. Start by calling research with focused subquestions unless "
            "there is a strong reason to do something else."
        )
