# Connect to an MCP client

The server indexes Markdown locally and exposes one read-only tool,
`search_knowledge_base`. It returns filenames, headings, excerpts and match
scores. It makes no model requests and exposes no HTTP listener.

Use Python 3.11+ and run these from the repo:

```bash
python3 -m venv .venv
.venv/bin/python -m pip install ".[mcp]"
```

In an MCP host that supports local stdio servers, use the absolute path to the
environment's Python executable. A typical configuration looks like this:

```json
{
  "mcpServers": {
    "study-abroad-rag": {
      "command": "/absolute/path/to/study-abroad-rag-assistant/.venv/bin/python",
      "args": ["-m", "app.mcp_server"]
    }
  }
}
```

Try asking your host to use the tool for
「香港碩士申請要準備甚麼文件？」 and cite the filename and heading it returns.
The server uses the packaged sample unless you append
`"--knowledge-base", "/absolute/path/to/your-markdown"` to the argument list.
That argument can point to one Markdown file or a directory with Markdown files
at its top level. The host receives matched excerpts, so review its data
settings before connecting a private corpus.

The transport has been tested with the official MCP Python SDK over stdio in
both legacy mode and the 2026-07-28 protocol. Host-specific configuration
formats may vary.
