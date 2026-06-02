from __future__ import annotations

from pathlib import Path

from research_agent.tools.base import ToolResponse


class FileTool:
    name = "file"

    def __init__(self, root_dir: Path | None = None) -> None:
        self.root_dir = root_dir or Path.cwd() / "artifacts" / "files"
        self.root_dir.mkdir(parents=True, exist_ok=True)

    def write(self, filepath: str, content: str) -> ToolResponse:
        path = self._resolve(filepath)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8")
        return ToolResponse(
            tool_name="file_write",
            summary=f"Wrote file to {path}.",
            data={"path": str(path), "bytes": path.stat().st_size},
            next_steps=["Pass the file path to a subagent that needs to reference it."],
        )

    def read(self, filepath: str) -> ToolResponse:
        path = self._resolve(filepath)
        return ToolResponse(
            tool_name="file_read",
            summary=f"Read file from {path}.",
            data={"path": str(path), "content": path.read_text(encoding="utf-8")},
            next_steps=["Use the loaded file content to decide the next tool call."],
        )

    def _resolve(self, filepath: str) -> Path:
        path = Path(filepath)
        if path.is_absolute():
            return path
        return self.root_dir / path
