"""Chapter 0 baseline model and PASS-FAIL-PASS harness (PR-01 Muhammad Fahmi)."""
from __future__ import annotations


def oracle_and(a: int, b: int) -> int:
    """Independent truth-table oracle: 1 iff both inputs are 1."""
    if a not in (0, 1) or b not in (0, 1):
        raise ValueError(f"Inputs must be 0 or 1, got ({a}, {b})")
    return 1 if (a == 1 and b == 1) else 0


def dut_and_clean(a: int, b: int) -> int:
    return a & b


def dut_and_mutant_or(a: int, b: int) -> int:
    return a | b


def run_self_check(dut_fn) -> tuple[bool, str]:
    for a in (0, 1):
        for b in (0, 1):
            exp = oracle_and(a, b)
            obs = dut_fn(a, b)
            if obs != exp:
                return False, f"FAIL a={a} b={b} y={obs} expected={exp}"
    return True, "PASS: all 4 input combinations verified"


def run_chapter0() -> dict:
    p1_ok, p1_msg = run_self_check(dut_and_clean)
    f_ok, f_msg = run_self_check(dut_and_mutant_or)
    p2_ok, p2_msg = run_self_check(dut_and_clean)

    sequence_ok = p1_ok and (not f_ok) and p2_ok
    return {
        "chapter": "CH00",
        "wbs": "PR-D1.00",
        "pass_baseline": {"passed": p1_ok, "message": p1_msg},
        "fail_mutant_or": {"passed": f_ok, "message": f_msg, "detected_as_expected": not f_ok},
        "pass_repaired": {"passed": p2_ok, "message": p2_msg},
        "overall_status": "PASS" if sequence_ok else "FAIL",
    }


if __name__ == "__main__":
    import json
    result = run_chapter0()
    print(json.dumps(result, indent=2))
    raise SystemExit(0 if result["overall_status"] == "PASS" else 1)
