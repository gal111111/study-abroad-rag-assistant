import sys

import pytest

mcp = pytest.importorskip("mcp")


@pytest.mark.parametrize("mode", ["legacy", "2026-07-28"])
async def test_mcp_stdio_search(tmp_path, mode):
    corpus = tmp_path / "sample.md"
    corpus.write_text(
        "# 香港碩士申請\n\n 香港碩士申請通常需要提交成績單。\n\n"
        "# Visa checklist\n\n Bring your passport to the appointment.\n",
        encoding="utf-8",
    )
    target = mcp.StdioServerParameters(
        command=sys.executable,
        args=["-m", "app.mcp_server", "--knowledge-base", str(corpus)],
        cwd=tmp_path,
    )
    async with mcp.Client(target, mode=mode, read_timeout_seconds=15) as client:
        listed = await client.list_tools()
        assert [tool.name for tool in listed.tools] == ["search_knowledge_base"]
        assert listed.tools[0].annotations.read_only_hint
        matches = await client.call_tool("search_knowledge_base", {"query": "香港碩士申請成績單"})
        assert not matches.is_error
        assert matches.structured_content["results"][0]["title"] == "香港碩士申請"
        assert matches.structured_content["results"][0]["source"] == "sample.md"
        simplified = await client.call_tool("search_knowledge_base", {"query": "成绩单"})
        assert not simplified.is_error
        first = simplified.structured_content["results"][0]
        assert first["id"] == matches.structured_content["results"][0]["id"]
        assert first["content"] == "香港碩士申請通常需要提交成績單。"
        english = await client.call_tool("search_knowledge_base", {"query": "passport", "top_k": 1})
        assert english.structured_content["results"][0]["title"] == "Visa checklist"
        missing = await client.call_tool(
            "search_knowledge_base", {"query": "zirconium quasicrystals"}
        )
        assert not missing.is_error
        assert missing.structured_content["results"] == []
        invalid = await client.call_tool("search_knowledge_base", {"query": "  ", "top_k": 99})
        assert invalid.is_error
