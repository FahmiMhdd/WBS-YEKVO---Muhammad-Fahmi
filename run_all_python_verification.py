"""Run all Hari 01 (CH00-CH06) Python verification models, export evidence, and build SHA-256 manifest."""
from __future__ import annotations

import hashlib
import json
import platform
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent
EVIDENCE = ROOT / "evidence"

sys.path.insert(0, str(ROOT / "CH00" / "model"))
sys.path.insert(0, str(ROOT / "CH01" / "model"))
sys.path.insert(0, str(ROOT / "CH02" / "model"))
sys.path.insert(0, str(ROOT / "CH03" / "model"))
sys.path.insert(0, str(ROOT / "CH04" / "model"))
sys.path.insert(0, str(ROOT / "CH05" / "model"))
sys.path.insert(0, str(ROOT / "CH06" / "model"))

import and_gate_model  # noqa: E402
import ch01_models     # noqa: E402
import ch02_models     # noqa: E402
import ch03_models     # noqa: E402
import alu_model       # noqa: E402
import regfile_model   # noqa: E402
import decode_model    # noqa: E402


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def probe_cmd(cmd: list[str]) -> str:
    try:
        out = subprocess.check_output(cmd, stderr=subprocess.STDOUT, text=True, timeout=5)
        return out.strip().splitlines()[0] if out.strip() else "(no output)"
    except Exception as exc:
        return f"NOT INSTALLED / UNAVAILABLE ({type(exc).__name__})"


def main() -> int:
    EVIDENCE.mkdir(parents=True, exist_ok=True)
    ts = datetime.now(timezone.utc).isoformat()

    tool_lines = [
        f"Timestamp (UTC): {ts}",
        f"Platform: {platform.platform()}",
        f"Python: {sys.version.splitlines()[0]} ({sys.executable})",
        f"Git: {probe_cmd(['git', '--version'])}",
        f"iverilog: {probe_cmd(['iverilog', '-V'])}",
        f"vvp: {probe_cmd(['vvp', '-V'])}",
        f"verilator: {probe_cmd(['verilator', '--version'])}",
        f"yosys: {probe_cmd(['yosys', '-V'])}",
        f"gtkwave: {probe_cmd(['gtkwave', '--version'])}",
        f"riscv64-unknown-elf-gcc: {probe_cmd(['riscv64-unknown-elf-gcc', '--version'])}",
    ]
    (EVIDENCE / "tool_versions.txt").write_text("\n".join(tool_lines) + "\n", encoding="utf-8")

    runs = [
        ("ch00", lambda d: and_gate_model.run_chapter0()),
        ("ch01", lambda d: ch01_models.run_chapter1(d)),
        ("ch02", lambda d: ch02_models.run_chapter2(d)),
        ("ch03", lambda d: ch03_models.run_chapter3(d)),
        ("ch04", lambda d: alu_model.run_chapter4(d)),
        ("ch05", lambda d: regfile_model.run_chapter5(d)),
        ("ch06", lambda d: decode_model.run_chapter6(d)),
    ]

    summary: dict[str, dict] = {}
    all_pass = True
    for key, fn in runs:
        out_dir = EVIDENCE / key
        out_dir.mkdir(parents=True, exist_ok=True)
        res = fn(out_dir)
        summary[key.upper()] = res
        (out_dir / f"{key}_python_result.json").write_text(json.dumps(res, indent=2) + "\n", encoding="utf-8")
        (out_dir / f"{key}_sv_simulation_status.txt").write_text(
            "STATUS: OPEN/NOT RUN\n"
            "REASON: iverilog/vvp/verilator/yosys/gtkwave not installed on local Windows host.\n"
            "ACTION: Run run_all_sv_when_toolchain_ready.sh in WSL/Ubuntu/Colab.\n",
            encoding="utf-8",
        )
        if res.get("overall_status") != "PASS":
            all_pass = False

    # Build manifest of all files except manifest files themselves
    artifacts = []
    for p in sorted(ROOT.rglob("*")):
        if not p.is_file():
            continue
        if "__pycache__" in p.parts:
            continue
        if p.name in ("MANIFEST_HARI_01.json", "MANIFEST_HARI_01.md"):
            continue
        rel = p.relative_to(ROOT).as_posix()
        artifacts.append({
            "path": rel,
            "size_bytes": p.stat().st_size,
            "sha256": sha256_file(p),
        })

    manifest = {
        "participant_id": "PR-01",
        "participant_name": "Muhammad Fahmi",
        "scope": "Hari 01 — Bab 0 sampai Bab 6 (halaman tercetak 1–222)",
        "generated_utc": ts,
        "command": f"{sys.executable} run_all_python_verification.py",
        "python_version": sys.version.splitlines()[0],
        "python_overall_status": "PASS" if all_pass else "FAIL",
        "sv_simulation_status": "OPEN/NOT RUN",
        "chapter_statuses": {k: v["overall_status"] for k, v in summary.items()},
        "artifact_count": len(artifacts),
        "artifacts": artifacts,
    }
    (EVIDENCE / "MANIFEST_HARI_01.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")

    md_lines = [
        "# Evidence Manifest — Hari 01 (`PR-01` Muhammad Fahmi)",
        "",
        f"- **Generated (UTC)**: `{ts}`",
        f"- **Python Overall Status**: **`{manifest['python_overall_status']}`**",
        f"- **SystemVerilog Simulation / Lint / Synthesis**: **`OPEN/NOT RUN`** (EDA tools belum terpasang lokal)",
        f"- **Command**: `{manifest['command']}`",
        f"- **Total Artifacts**: `{len(artifacts)}`",
        "",
        "## Status Per Bab (Python Reference & Defect Suites)",
        "| Bab | WBS | Python Status | SV Sim / Lint / Synth |",
        "| --- | --- | --- | --- |",
    ]
    for key, res in summary.items():
        md_lines.append(f"| {key} | {res['wbs']} | **{res['overall_status']}** | `OPEN/NOT RUN` |")

    md_lines += [
        "",
        "## SHA-256 Artifact Hashes",
        "| File | Size (B) | SHA-256 (prefix 16) |",
        "| --- | ---: | --- |",
    ]
    for a in artifacts:
        md_lines.append(f"| `{a['path']}` | {a['size_bytes']} | `{a['sha256'][:16]}...` |")

    (EVIDENCE / "MANIFEST_HARI_01.md").write_text("\n".join(md_lines) + "\n", encoding="utf-8")

    print(f"Python Verification Overall: {manifest['python_overall_status']}")
    print(f"Chapters: {manifest['chapter_statuses']}")
    print(f"Total Artifacts Hashed: {len(artifacts)}")
    return 0 if all_pass else 1


if __name__ == "__main__":
    raise SystemExit(main())
