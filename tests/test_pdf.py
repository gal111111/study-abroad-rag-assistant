import json
import subprocess
import sys

import pytest
from pypdf import PdfWriter
from pypdf.generic import DecodedStreamObject, DictionaryObject, NameObject

from app.config import Settings
from app.rag import RAGService


def make_pdf(path, *texts, encrypted=False):
    """Make a real text PDF without test data files or a rendering dependency."""
    writer = PdfWriter()
    font = DictionaryObject({
        NameObject("/Type"): NameObject("/Font"),
        NameObject("/Subtype"): NameObject("/Type1"),
        NameObject("/BaseFont"): NameObject("/Helvetica"),
    })
    for text in texts:
        page = writer.add_blank_page(width=550, height=720)
        if not text:
            continue
        page["/Resources"][NameObject("/Font")] = DictionaryObject({NameObject("/F1"): font})
        stream = DecodedStreamObject()
        stream.set_data(f"BT /F1 12 Tf 50 650 Td ({text}) Tj ET".encode("ascii"))
        page.replace_contents(stream)
    if encrypted:
        writer.encrypt("example")
    writer.write(path)


def search_service(path, **options):
    return RAGService(Settings(_env_file=None, knowledge_base_path=path, **options))


def test_page_citations_survive_blank_pages_and_hashes(tmp_path):
    path = tmp_path / "guide.pdf"
    make_pdf(path, "Accommodation", "", "# Transcript requirements", "# Transcript requirements")
    service = search_service(path)
    first, second = service.search("transcript")
    assert [first.title, second.title] == ["Page 3", "Page 4"]
    assert first.source == "guide.pdf"
    assert first.content == "# Transcript requirements"
    assert first.id != second.id
    assert service.search("accommodation")[0].title == "Page 1"


def test_mixed_folder_requires_explicit_opt_in(tmp_path):
    (tmp_path / "info.md").write_text("# Checklist\nPassport", encoding="utf-8")
    make_pdf(tmp_path / "fees.PDF", "Bursaries")
    folder = tmp_path / "other"
    folder.mkdir()
    make_pdf(folder / "draft.pdf", "Reserved")
    (tmp_path / "link.pdf").symlink_to(folder / "draft.pdf")
    assert search_service(tmp_path, include_pdfs=False).search("bursaries") == []
    service = search_service(tmp_path, include_pdfs=True)
    assert service.search("bursaries")[0].source == "fees.PDF"
    assert service.search("passport")[0].source == "info.md"
    assert service.search("reserved") == []


def test_offline_export_keeps_pdf_pages(tmp_path):
    make_pdf(tmp_path / "guide.pdf", "", "Financial aid")
    out = tmp_path / "index.html"
    subprocess.run(
        [
            sys.executable, "-m", "scripts.build_browser_demo",
            "--knowledge-base", str(tmp_path), "--include-pdfs", "--output", str(out),
        ],
        check=True,
    )
    data = out.read_text(encoding="utf-8").split('id="index-data">')[1].split("</script>")[0]
    (source,) = json.loads(data)["sources"]
    assert source["title"] == "Page 2"
    assert source["source"] == "guide.pdf"


def test_diagnose_unreadable_or_empty_pdf(tmp_path):
    path = tmp_path / "guide.pdf"
    make_pdf(path, "")
    with pytest.raises(ValueError, match="OCR"):
        search_service(path)
    make_pdf(path, "Example", encrypted=True)
    with pytest.raises(ValueError, match="encrypted"):
        search_service(path)
    path.write_bytes(b"not a document")
    with pytest.raises(ValueError, match="guide.pdf"):
        search_service(path)


async def test_mcp_pdf_citation(tmp_path):
    mcp = pytest.importorskip("mcp")
    pdf = tmp_path / "handbook.pdf"
    make_pdf(pdf, "Statement", "Tuition")
    target = mcp.StdioServerParameters(
        command=sys.executable,
        args=["-m", "app.mcp_server", "--knowledge-base", str(pdf)],
        cwd=tmp_path,
    )
    async with mcp.Client(target, mode="2026-07-28", read_timeout_seconds=15) as client:
        response = await client.call_tool("search_knowledge_base", {"query": "tuition"})
        (citation,) = response.structured_content["results"]
        assert (citation["source"], citation["title"]) == ("handbook.pdf", "Page 2")
