"""Claude Code reads its home file and the project's together: each pinned memory
is in one of them. Codex may not see the project's file, so its home file keeps all."""
import os
import subprocess
import sys

_SCRIPT = r'''
import os
from pathlib import Path
from priorstates.core.config import load_config
from priorstates.memory.api import add_memory, render_pinned
home, proj = Path(os.environ["HOME"]), Path(os.getcwd())
cfg = load_config()
assert cfg.project_root == proj, cfg.project_root
add_memory(cfg, name="everywhere", type_str="preference", description="", body="b", pinned=True, scope="global")
add_memory(cfg, name="here", type_str="preference", description="", body="b", pinned=True, scope="project")
def has(p):
    s = Path(p).read_text()
    return s.count("## everywhere"), s.count("## here")
assert has(home / ".claude/CLAUDE.md") == (1, 0)
assert has(proj / "CLAUDE.md") == (0, 1)
assert has(home / ".codex/AGENTS.md") == (1, 1)
assert has(proj / "AGENTS.md") == (1, 1)
(proj / "CLAUDE.md").unlink()
(proj / "CLAUDE.md").symlink_to("AGENTS.md")
render_pinned(cfg)
assert has(proj / "CLAUDE.md") == (1, 1)
'''


def test_pinned_split(tmp_path):
    home, proj = (tmp_path / "home").resolve(), (tmp_path / "proj").resolve()
    for d in (home / ".claude", home / ".codex", proj / ".priorstates/memory"):
        d.mkdir(parents=True)
    env = {k: v for k, v in os.environ.items() if not k.startswith("PRIORSTATES_")}
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    env.update(HOME=str(home), PRIORSTATES_HOME=str(home / ".priorstates"), PRIORSTATES_EMBEDDER="hash", PYTHONPATH=root)
    r = subprocess.run([sys.executable, "-c", _SCRIPT], cwd=proj, env=env, capture_output=True, text=True)
    assert r.returncode == 0, r.stderr
