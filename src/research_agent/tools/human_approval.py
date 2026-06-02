from __future__ import annotations

from research_agent.models.domain import Critique
from research_agent.tools.base import ToolResponse


class HumanApprovalGateTool:
    name = "human_approval_gate"

    def __call__(self, topic: str, hypotheses: list[str], critique: Critique) -> ToolResponse:
        hypothesis_text = "\n".join(f"- {hypothesis}" for hypothesis in hypotheses)
        approval_prompt = (
            "Do you approve this hypothesis? Answer yes or no.\n\n"
            f"Topic: {topic}\n"
            f"Hypothesis:\n{hypothesis_text}"
        )

        print("\n=== HUMAN APPROVAL REQUIRED ===")
        print(approval_prompt)

        decision = input("Approve? (y/n): ").strip().lower()

        return ToolResponse(
            tool_name=self.name,
            summary=approval_prompt,
            data={
                "topic": topic,
                "hypotheses": hypotheses,
                "critique": critique.model_dump(),
                "decision": "approved" if decision == "y" else "rejected",
                "approval_prompt": approval_prompt,
            },
            next_steps=[
                "If the decision is rejected, decide whether to revise the hypothesis "
                "based on the critique comments or do more research.",
            ],
        )
