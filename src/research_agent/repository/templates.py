from research_agent.models.domain import RepoSpec


def build_readme(repo_spec: RepoSpec) -> str:
    return (
        f"# {repo_spec.name}\n\n"
        f"{repo_spec.summary}\n\n"
        "## Modules\n\n"
        + "\n".join(f"- {module}" for module in repo_spec.modules)
        + "\n"
    )
