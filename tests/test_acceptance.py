import hashlib
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def run_cli(in_dir, out_file):
    return subprocess.run(
        [sys.executable, "-m", "handover", "--in", str(in_dir), "--out", str(out_file)],
        cwd=str(ROOT),
        capture_output=True,
        text=True,
    )


def test_at1_cli_success_on_samples():
    out = ROOT / "brief.md"
    if out.exists():
        out.unlink()
    res = run_cli(ROOT / "samples", out)
    assert res.returncode == 0, res.stderr
    assert out.exists(), "brief.md not created"


def test_at2_at_least_three_bullet_items():
    out = ROOT / "brief.md"
    res = run_cli(ROOT / "samples", out)
    assert res.returncode == 0, res.stderr
    text = out.read_text(encoding="utf-8")
    bullets = [ln for ln in text.splitlines() if ln.startswith("- ")]
    assert len(bullets) >= 3, "expected >=3 bullets, got " + str(len(bullets))


def test_at3_traceability_gpu7_present():
    out = ROOT / "brief.md"
    res = run_cli(ROOT / "samples", out)
    assert res.returncode == 0, res.stderr
    text = out.read_text(encoding="utf-8")
    assert "GPU-7" in text, "GPU-7 change missing from brief"


def test_at4_empty_folder_refuses_to_fabricate(tmp_path):
    empty = tmp_path / "empty"
    empty.mkdir()
    out = tmp_path / "brief.md"
    res = run_cli(empty, out)
    assert res.returncode == 0, res.stderr
    text = out.read_text(encoding="utf-8")
    assert "No shift notes found" in text
    bullets = [ln for ln in text.splitlines() if ln.startswith("- ")]
    assert len(bullets) == 0, "fabricated items in empty-folder brief"


def test_at5_deterministic_output(tmp_path):
    out1 = tmp_path / "a.md"
    out2 = tmp_path / "b.md"
    r1 = run_cli(ROOT / "samples", out1)
    r2 = run_cli(ROOT / "samples", out2)
    assert r1.returncode == 0 and r2.returncode == 0
    h1 = hashlib.sha256(out1.read_bytes()).hexdigest()
    h2 = hashlib.sha256(out2.read_bytes()).hexdigest()
    assert h1 == h2, "output not deterministic"
