from research_agent.models.state import ResearchState
from research_agent.orchestration.workflow import ResearchWorkflow


def test_workflow_runs_to_human_gate() -> None:
    workflow = ResearchWorkflow()
    initial_state = ResearchState(topic="test-time reasoning")

    result = workflow.run(initial_state)

    assert result.plan is not None
    assert result.hypotheses
    assert result.critiques
    assert result.decision == "pending_human_review"
