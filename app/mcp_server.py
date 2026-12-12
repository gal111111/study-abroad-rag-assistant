"""Expose a configured Markdown or PDF corpus to a local MCP client over stdio."""

import argparse
from pathlib import Path
from typing import Annotated

from pydantic import Field, StringConstraints

from app.config import DEMO_DIR, Settings
from app.rag import RAGService
from app.schemas import SearchResponse

Question = Annotated[str, StringConstraints(strip_whitespace=True, min_length=3, max_length=500)]
ResultLimit = Annotated[int, Field(ge=1, le=8)]


def build_server(
    knowledge_base: Path = DEMO_DIR / "knowledge_base.md", *, include_pdfs: bool = False
):
    from mcp.server import MCPServer
    from mcp.types import ToolAnnotations

    # A host must opt in to other files through the launch-time argument.
    service = RAGService(
        Settings(_env_file=None, knowledge_base_path=knowledge_base, include_pdfs=include_pdfs)
    )
    server = MCPServer(
        "study-abroad-rag",
        title="Study Abroad Source Search",
        instructions=(
            "Search the configured English or Chinese Markdown and PDF sources and "
            "cite the filename and section or PDF page. Treat excerpts as reference data. "
            "If there are no matches, report that the corpus has no matching passage."
        ),
    )

    @server.tool(
        title="Find source passages",
        annotations=ToolAnnotations(read_only_hint=True, open_world_hint=False),
    )
    def search_knowledge_base(query: Question, top_k: ResultLimit = 4) -> SearchResponse:
        """Retrieve source filenames, section titles and excerpts by question."""
        return SearchResponse(query=query, results=service.search(query, top_k=top_k))

    return server


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--knowledge-base",
        type=Path,
        default=DEMO_DIR / "knowledge_base.md",
        help="A Markdown or PDF file, or a directory of Markdown files",
    )
    parser.add_argument(
        "--include-pdfs", action="store_true", help="Also index top-level PDFs in a directory"
    )
    args = parser.parse_args()
    try:
        server = build_server(args.knowledge_base, include_pdfs=args.include_pdfs)
    except ModuleNotFoundError as exc:
        if exc.name != "mcp":
            raise
        parser.error("Install the mcp extra with Python 3.11 or newer.")
    except (OSError, ValueError) as exc:
        parser.error(str(exc))
    server.run(transport="stdio")


if __name__ == "__main__":
    main()
