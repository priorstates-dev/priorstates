"""A journal entry whose frontmatter parser turned a tag into a number (`tags: [2025, 10A]`)
must still search and re-serialize: every consumer joins and compares strings."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from priorstates.core import journal as J  # noqa: E402


def test_numeric_tag_survives_parse_search_and_format(tmp_path):
    (tmp_path / "entries").mkdir()
    p = tmp_path / "entries" / "20260101_lane_abc123.md"
    p.write_text(
        "---\nid: 20260101_lane_abc123\ndate: 2026-01-01\ntopic: lane\noutcome: note\n"
        "title: t\ntags: [2025, abc]\nevidence: [42]\n---\n\n**TL;DR**: x\n", encoding="utf-8")
    e = J._parse_entry_file(p)
    assert e is not None
    assert e.tags == ["2025", "abc"] and e.evidence == ["42"]
    assert "tags: [2025, abc]" in J._entry_to_file(e)

    class Cfg:  # the two things search() reads
        journal_dir = tmp_path
        journal_bin = None

    rows = J.search(Cfg(), tag="2025")
    assert [r["tags"] for r in rows] == ["2025, abc"]
