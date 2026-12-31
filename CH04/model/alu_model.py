"""Chapter 4 independent ALU Python reference model, NB4-001..004, ISA4-001..004, and 8 mutants."""
from __future__ import annotations

import csv
import random
from pathlib import Path

MASK32 = 0xFFFF_FFFF
SIGN32 = 0x8000_0000

ALU_ADD  = 0x0
ALU_SUB  = 0x1
ALU_AND  = 0x2
ALU_OR   = 0x3
ALU_XOR  = 0x4
ALU_SLL  = 0x5
ALU_SRL  = 0x6
ALU_SRA  = 0x7
ALU_SLT  = 0x8
ALU_SLTU = 0x9

BOUNDARY_VALS = [
    0x00000000, 0x00000001, 0x00000002,
    0x7FFFFFFF, 0x80000000, 0xFFFFFFFE,
    0xFFFFFFFF, 0xAAAAAAAA, 0x55555555,
]


def u32(x: int) -> int:
    return x & MASK32


def s32(x: int) -> int:
    x &= MASK32
    return x - (1 << 32) if (x & SIGN32) else x


def alu_model(a: int, b: int, op: int) -> dict[str, int]:
    """Independent oracle matching Chapter 4 HDS and Table 4.8."""
    au, bu = u32(a), u32(b)
    result = 0
    carry = 0
    overflow = 0
    illegal = 0

    if op == ALU_ADD:
        total = au + bu
        result = u32(total)
        carry = (total >> 32) & 1
        overflow = int(((au ^ bu) & SIGN32) == 0 and ((au ^ result) & SIGN32) != 0)
    elif op == ALU_SUB:
        total = au + ((~bu) & MASK32) + 1
        result = u32(total)
        carry = (total >> 32) & 1
        overflow = int(((au ^ bu) & SIGN32) != 0 and ((au ^ result) & SIGN32) != 0)
    elif op == ALU_AND:
        result = au & bu
    elif op == ALU_OR:
        result = au | bu
    elif op == ALU_XOR:
        result = au ^ bu
    elif op == ALU_SLL:
        result = u32(au << (bu & 0x1F))
    elif op == ALU_SRL:
        result = au >> (bu & 0x1F)
    elif op == ALU_SRA:
        result = u32(s32(au) >> (bu & 0x1F))
    elif op == ALU_SLT:
        result = int(s32(au) < s32(bu))
    elif op == ALU_SLTU:
        result = int(au < bu)
    else:
        result = 0
        carry = 0
        overflow = 0
        illegal = 1

    return {
        "result": result,
        "zero": int(result == 0),
        "negative": (result >> 31) & 1,
        "carry": carry,
        "overflow": overflow,
        "illegal": illegal,
    }


def ripple_adder_nb(a: int, b: int, width: int, break_bit: int | None = None) -> tuple[int, int]:
    c = 0
    s = 0
    for i in range(width):
        ai = (a >> i) & 1
        bi = (b >> i) & 1
        if break_bit is not None and i == break_bit:
            c = 0  # injected broken carry dependency
        si = ai ^ bi ^ c
        c = (ai & bi) | (ai & c) | (bi & c)
        s |= (si << i)
    return s, c


def make_mutant(name: str):
    def _mut(a: int, b: int, op: int) -> dict[str, int]:
        au, bu = u32(a), u32(b)
        if name == "broken_carry" and op == ALU_ADD:
            res, c = ripple_adder_nb(au, bu, 32, break_bit=4)
            ov = int(((au ^ bu) & SIGN32) == 0 and ((au ^ res) & SIGN32) != 0)
            return {"result": res, "zero": int(res == 0), "negative": (res >> 31) & 1, "carry": c, "overflow": ov, "illegal": 0}
        if name == "forgot_sub_plus1" and op == ALU_SUB:
            total = au + ((~bu) & MASK32)  # missing +1
            res = u32(total)
            ov = int(((au ^ bu) & SIGN32) != 0 and ((au ^ res) & SIGN32) != 0)
            return {"result": res, "zero": int(res == 0), "negative": (res >> 31) & 1, "carry": (total >> 32) & 1, "overflow": ov, "illegal": 0}
        if name == "carry_as_overflow" and op in (ALU_ADD, ALU_SUB):
            d = alu_model(au, bu, op)
            d["overflow"] = d["carry"]
            return d
        if name == "slt_as_unsigned" and op == ALU_SLT:
            return alu_model(au, bu, ALU_SLTU)
        if name == "sra_as_srl" and op == ALU_SRA:
            return alu_model(au, bu, ALU_SRL)
        if name == "unbounded_shift" and op in (ALU_SLL, ALU_SRL, ALU_SRA):
            sh = bu & 0x3F  # leaks bit 5!
            if op == ALU_SLL:
                res = u32(au << sh)
            elif op == ALU_SRL:
                res = u32(au >> sh)
            else:
                res = u32(s32(au) >> sh)
            return {"result": res, "zero": int(res == 0), "negative": (res >> 31) & 1, "carry": 0, "overflow": 0, "illegal": 0}
        if name == "alias_sub_to_add" and op == ALU_SUB:
            return alu_model(au, bu, ALU_ADD)
        if name == "remove_illegal_default" and op >= 0xA:
            d = alu_model(au, bu, ALU_ADD)
            d["illegal"] = 0
            return d
        return alu_model(au, bu, op)
    return _mut


def run_chapter4(evidence_dir: Path | None = None, seed: int = 20260401) -> dict:
    # NB4-001: Width-bounded arithmetic (widths 2..8 exhaustive ADD)
    nb4_001_counts = {}
    for w in range(2, 9):
        mod = 1 << w
        wraps = sum(1 for a in range(mod) for b in range(mod) if (a + b) >= mod)
        nb4_001_counts[f"w{w}"] = {"pairs": mod * mod, "unsigned_wraps": wraps}

    # NB4-003: Exhaustive 4-bit adder vs broken carry chain
    mismatches_4b = []
    for a in range(16):
        for b in range(16):
            exp = ripple_adder_nb(a, b, 4)
            obs = ripple_adder_nb(a, b, 4, break_bit=2)
            if obs != exp:
                mismatches_4b.append((a, b, exp, obs))
    assert len(mismatches_4b) > 0

    # NB4-004: Carry vs Overflow 4-class table (4-bit signed/unsigned ADD)
    classes = {(0, 0): [], (1, 0): [], (0, 1): [], (1, 1): []}
    for a in range(16):
        for b in range(16):
            tot = a + b
            r = tot & 0xF
            c = (tot >> 4) & 1
            ov = int(((a ^ b) & 0x8) == 0 and ((a ^ r) & 0x8) != 0)
            if len(classes[(c, ov)]) < 2:
                classes[(c, ov)].append((a, b, r))
    assert all(len(v) > 0 for v in classes.values())

    # ISA4-002, ISA4-003, ISA4-004
    assert alu_model(0xFFFFFFFF, 1, ALU_SLT)["result"] == 1
    assert alu_model(0xFFFFFFFF, 1, ALU_SLTU)["result"] == 0
    sh_b = 0x12345621
    assert (sh_b & 0x1F) == 1
    assert alu_model(0x80000000, sh_b, ALU_SLL)["result"] == 0x00000000
    assert alu_model(0x80000000, sh_b, ALU_SRL)["result"] == 0x40000000
    assert alu_model(0x80000000, sh_b, ALU_SRA)["result"] == 0xC0000000

    t1 = alu_model(5, 7, ALU_ADD)
    t2 = alu_model(t1["result"], 2, ALU_SUB)
    t3 = alu_model(t2["result"], 0xFFFFFFFF, ALU_XOR)
    t4 = alu_model(t3["result"], 0x10, ALU_SLTU)
    assert (t1["result"], t2["result"], t3["result"], t4["result"]) == (12, 10, 0xFFFFFFF5, 0)

    # Full regression suite (boundary + cross-status + illegal + 500 seeded random)
    suite: list[tuple[int, int, int]] = []
    for op in range(10):
        for a in BOUNDARY_VALS:
            for b in BOUNDARY_VALS:
                suite.append((a, b, op))
    for op in range(0xA, 0x10):
        suite.append((0x12345678, 0x87654321, op))
    rng = random.Random(seed)
    for _ in range(500):
        suite.append((rng.getrandbits(32), rng.getrandbits(32), rng.randrange(10)))

    # Invariant verification on clean oracle
    for a, b, op in suite:
        d = alu_model(a, b, op)
        assert d["zero"] == int(d["result"] == 0)
        assert d["negative"] == ((d["result"] >> 31) & 1)
        if op >= 0xA:
            assert d["illegal"] == 1 and d["result"] == 0 and d["carry"] == 0 and d["overflow"] == 0
        if op in (ALU_SLT, ALU_SLTU):
            assert d["result"] in (0, 1)
        if op not in (ALU_ADD, ALU_SUB):
            assert d["carry"] == 0 and d["overflow"] == 0

    # All 8 required defect injections (PASS -> FAIL -> PASS)
    mutant_names = [
        "broken_carry", "forgot_sub_plus1", "carry_as_overflow",
        "slt_as_unsigned", "sra_as_srl", "unbounded_shift",
        "alias_sub_to_add", "remove_illegal_default",
    ]
    mutant_results = {}
    for mname in mutant_names:
        mfn = make_mutant(mname)
        first_fail = None
        for a, b, op in suite:
            exp = alu_model(a, b, op)
            obs = mfn(a, b, op)
            if obs != exp:
                first_fail = f"a=0x{a:08X} b=0x{b:08X} op=0x{op:X} exp={exp} obs={obs}"
                break
        assert first_fail is not None, f"Mutant {mname} escaped detection!"
        mutant_results[mname] = {"detected": True, "first_fail": first_fail}

    if evidence_dir is not None:
        evidence_dir.mkdir(parents=True, exist_ok=True)
        with (evidence_dir / "ch04_alu_directed_vectors.csv").open("w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow(["a", "b", "op", "result", "zero", "negative", "carry", "overflow", "illegal"])
            for a, b, op in suite[:120]:
                d = alu_model(a, b, op)
                writer.writerow([f"0x{a:08X}", f"0x{b:08X}", op, f"0x{d['result']:08X}", d["zero"], d["negative"], d["carry"], d["overflow"], d["illegal"]])

    return {
        "chapter": "CH04",
        "wbs": "PR-D1.04",
        "seed": seed,
        "suite_vectors": len(suite),
        "nb4_001_widths": nb4_001_counts,
        "nb4_003_4bit_broken_carry": {"total_pairs": 256, "mismatches": len(mismatches_4b), "first_mismatch": mismatches_4b[0]},
        "nb4_004_carry_overflow_4_classes": {f"c{k[0]}_v{k[1]}": v for k, v in classes.items()},
        "isa4_004_trace": [t1, t2, t3, t4],
        "mutants_8_of_8_detected": mutant_results,
        "overall_status": "PASS",
    }


if __name__ == "__main__":
    import json
    print(json.dumps(run_chapter4(), indent=2))
