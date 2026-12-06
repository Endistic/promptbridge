import sys
from pathlib import Path

from promptbridge import server

SKILL = Path(__file__).parents[1] / "skills" / "spec" / "SKILL.md"


def test_install_skill_copies_the_one_spec_skill(tmp_path, monkeypatch, capsys):
    monkeypatch.setenv("HOME", str(tmp_path))
    monkeypatch.setenv("USERPROFILE", str(tmp_path))
    monkeypatch.setattr(sys, "argv", ["promptbridge-mcp", "install-skill"])
    server.main()  # must return without starting the MCP server
    dest = tmp_path / ".claude" / "skills" / "spec" / "SKILL.md"
    assert dest.read_text(encoding="utf-8") == SKILL.read_text(encoding="utf-8")
    assert str(dest) in capsys.readouterr().out
    text = dest.read_text(encoding="utf-8")
    assert text.startswith("---\nname: spec\n")
    for rule in ("Plan gate", "Chaos Thinking", "`cause` only if", "never more", "ponytail", "`cwd`"):
        assert rule in text
    assert sorted(p.name for p in SKILL.parents[1].iterdir()) == ["spec"]  # promptbridge-spec merged in

