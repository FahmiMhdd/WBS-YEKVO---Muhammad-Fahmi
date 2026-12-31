"""Chapter 2 executable models, DAG estimator, Instruction Field Router, and PASS-FAIL-PASS tests."""
from __future__ import annotations

import csv
from pathlib import Path
from typing import Callable


def mux_model(values: list[int], select: int) -> tuple[int, int]:
    """Returns (output, illegal_sel)."""
    if 0 <= select < len(values):
        return values[select], 0
    return 0, 1


def decoder_model(index: int, width: int, enable: bool = True) -> int:
    if width <= 0:
        raise ValueError("width must be positive")
    if not 0 <= index < (1 << width):
        raise ValueError("index out of range")
    return (1 << index) if enable else 0


def decoder_mutant_alias_31_30(index: int, width: int, enable: bool = True) -> int:
    if not enable:
        return 0
    if width == 5 and index == 31:
        return 1 << 30
    return 1 << index


def decoder_mutant_off_by_one(index: int, width: int, enable: bool = True) -> int:
    if not enable:
        return 0
    return (1 << (index + 1)) & ((1 << (1 << width)) - 1)


def priority_enc8_model(req: int) -> tuple[int, int]:
    """MSB (bit 7) has highest priority. Returns (index, valid)."""
    req &= 0xFF
    for idx in range(7, -1, -1):
        if (req >> idx) & 1:
            return idx, 1
    return 0, 0


def priority_enc8_mutant_reversed(req: int) -> tuple[int, int]:
    req &= 0xFF
    for idx in range(8):
        if (req >> idx) & 1:
            return idx, 1
    return 0, 0


def compare32_model(a: int, b: int) -> dict[str, int]:
    au, bu = a & 0xFFFFFFFF, b & 0xFFFFFFFF
    sa = au - (1 << 32) if au & 0x80000000 else au
    sb = bu - (1 << 32) if bu & 0x80000000 else bu
    return {
        "eq": int(au == bu),
        "ult": int(au < bu),
        "ugt": int(au > bu),
        "slt": int(sa < sb),
        "sgt": int(sa > sb),
    }


def check_bool_equiv(fn_a: Callable[..., int], fn_b: Callable[..., int], n_inputs: int) -> tuple[bool, tuple[int, ...] | None]:
    for v in range(1 << n_inputs):
        inp = tuple((v >> (n_inputs - 1 - i)) & 1 for i in range(n_inputs))
        if int(bool(fn_a(*inp))) != int(bool(fn_b(*inp))):
            return False, inp
    return True, None


def dag_critical_path(nodes: dict[str, tuple[float, list[str]]]) -> dict:
    """nodes[name] = (delay_ps, [predecessors]). Returns total delay, src, dst, ordered path."""
    memo: dict[str, tuple[float, list[str]]] = {}

    def solve(n: str) -> tuple[float, list[str]]:
        if n in memo:
            return memo[n]
        delay, preds = nodes[n]
        if not preds:
            res = (delay, [n])
        else:
            best_d, best_p = max((solve(p) for p in preds), key=lambda x: x[0])
            res = (best_d + delay, best_p + [n])
        memo[n] = res
        return res

    best_total, best_path = max((solve(k) for k in nodes), key=lambda x: x[0])
    return {
        "total_delay_ps": best_total,
        "source": best_path[0],
        "destination": best_path[-1],
        "path": best_path,
    }


def field_router_model(rs1: int, rs2: int, rd: int, sel: int) -> tuple[int, int, int]:
    """Returns (selected_idx, onehot32, illegal_sel)."""
    if sel == 0:
        idx, ill = rs1 & 0x1F, 0
    elif sel == 1:
        idx, ill = rs2 & 0x1F, 0
    elif sel == 2:
        idx, ill = rd & 0x1F, 0
    else:
        return 0, 0, 1
    return idx, (1 << idx), ill


def run_chapter2(evidence_dir: Path | None = None) -> dict:
    # NB02-001: 4-input MUX + 5-to-32 decoder + off-by-one defect
    vals = [0x11, 0x22, 0x33, 0x44]
    mux_table = [{"sel": s, "out": mux_model(vals, s)[0], "illegal": mux_model(vals, s)[1]} for s in range(4)]
    assert mux_model(vals, 4) == (0, 1)

    dec_ok = all(decoder_model(i, 5, True).bit_count() == 1 for i in range(32)) and (decoder_model(12, 5, False) == 0)
    off_by_one_fails = [i for i in range(32) if decoder_mutant_off_by_one(i, 5, True) != decoder_model(i, 5, True)]
    alias_fails = [i for i in range(32) if decoder_mutant_alias_31_30(i, 5, True) != decoder_model(i, 5, True)]
    assert dec_ok and off_by_one_fails[0] == 0 and alias_fails == [31]

    # NB02-002: SOP vs simplified vs wrong
    sop = lambda a, b, c: (not a and not b and c) or (not a and b and c) or (a and not b and c) or (a and b and c)
    simp = lambda a, b, c: c
    wrong = lambda a, b, c: b & c
    eq_ok, ce_ok = check_bool_equiv(sop, simp, 3)
    eq_bad, ce_bad = check_bool_equiv(sop, wrong, 3)
    assert eq_ok and ce_ok is None and (not eq_bad) and ce_bad == (0, 0, 1)

    # NB02-003: Serial vs Balanced 4-input reduction (100 ps per 2-input AND)
    serial_dag = {
        "in0": (0, []), "in1": (0, []), "in2": (0, []), "in3": (0, []),
        "g1": (100, ["in0", "in1"]),
        "g2": (100, ["g1", "in2"]),
        "g3": (100, ["g2", "in3"]),
    }
    balanced_dag = {
        "in0": (0, []), "in1": (0, []), "in2": (0, []), "in3": (0, []),
        "g1": (100, ["in0", "in1"]),
        "g2": (100, ["in2", "in3"]),
        "g3": (100, ["g1", "g2"]),
    }
    serial_cp = dag_critical_path(serial_dag)
    balanced_cp = dag_critical_path(balanced_dag)
    assert serial_cp["total_delay_ps"] == 300 and balanced_cp["total_delay_ps"] == 200

    # RTL02-003: Exhaustive 256-pattern priority encoder + reversed defect
    first_prio_fail = None
    for req in range(256):
        exp = priority_enc8_model(req)
        obs = priority_enc8_mutant_reversed(req)
        if obs != exp and first_prio_fail is None:
            first_prio_fail = {"req_bin": f"{req:08b}", "exp": exp, "obs": obs}
    assert first_prio_fail is not None

    # RTL02-004: 32-bit comparator boundary pairs
    bvals = [0x00000000, 0x00000001, 0x7FFFFFFF, 0x80000000, 0xFFFFFFFF]
    disagree_pairs = []
    for a in bvals:
        for b in bvals:
            c = compare32_model(a, b)
            assert (not c["eq"]) or (not c["ult"] and not c["ugt"] and not c["slt"] and not c["sgt"])
            if c["ult"] != c["slt"]:
                disagree_pairs.append((f"0x{a:08X}", f"0x{b:08X}", c["ult"], c["slt"]))
    assert len(disagree_pairs) > 0

    # ISA02-001..003
    isa02_words = [0x003100B3, 0x00012083, 0x00112223, 0x00000013]
    opcodes = [w & 0x7F for w in isa02_words]
    assert len(set(opcodes)) == 4
    pat12 = 0xFFD
    imm_zext = pat12
    imm_sext = (pat12 - 0x1000) & 0xFFFFFFFF
    assert imm_zext == 0x00000FFD and imm_sext == 0xFFFFFFFD

    # Mini Project: Instruction Field Router
    router_rows = []
    for sel in range(4):
        for idx in range(32):
            rs1, rs2, rd = idx, (idx + 3) & 0x1F, (idx + 7) & 0x1F
            got = field_router_model(rs1, rs2, rd, sel)
            router_rows.append((sel, rs1, rs2, rd, got[0], f"0x{got[1]:08X}", got[2]))
    # Swapped rs1/rs2 defect check
    swapped_detected = field_router_model(12, 5, 7, 0) != field_router_model(5, 12, 7, 0)
    assert swapped_detected

    if evidence_dir is not None:
        evidence_dir.mkdir(parents=True, exist_ok=True)
        with (evidence_dir / "ch02_field_router_vectors.csv").open("w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow(["sel", "rs1", "rs2", "rd", "selected_idx", "onehot32", "illegal_sel"])
            writer.writerows(router_rows)

    return {
        "chapter": "CH02",
        "wbs": "PR-D1.02",
        "nb02_001": {"mux_table": mux_table, "decoder_ok": dec_ok, "off_by_one_first_fail": off_by_one_fails[0], "alias_31_30_fails": alias_fails},
        "nb02_002": {"sop_vs_simplified_equiv": eq_ok, "sop_vs_wrong_counterexample": ce_bad},
        "nb02_003": {"serial_cp": serial_cp, "balanced_cp": balanced_cp},
        "rtl02_003_priority8": {"patterns_checked": 256, "reversed_mutant_first_fail": first_prio_fail},
        "rtl02_004_compare32": {"signed_unsigned_disagree_count": len(disagree_pairs), "sample_disagree": disagree_pairs[:4]},
        "isa02": {"distinct_opcodes": [f"0x{x:02X}" for x in opcodes], "imm12_zext": f"0x{imm_zext:08X}", "imm12_sext": f"0x{imm_sext:08X}"},
        "mini_project_field_router": {"rows_exported": len(router_rows), "swapped_defect_detected": swapped_detected},
        "overall_status": "PASS",
    }


if __name__ == "__main__":
    import json
    print(json.dumps(run_chapter2(), indent=2))
