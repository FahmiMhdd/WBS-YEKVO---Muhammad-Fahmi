"""Chapter 1 executable models, exercises, Bitfield Inspector, and PASS-FAIL-PASS tests."""
from __future__ import annotations

import csv
import random
from pathlib import Path
from typing import Callable


def mask(width: int) -> int:
    if not isinstance(width, int) or width <= 0:
        raise ValueError("width must be a positive integer")
    return (1 << width) - 1


def to_bits(value: int, width: int) -> str:
    return format(value & mask(width), f"0{width}b")


def as_unsigned(value: int, width: int) -> int:
    return value & mask(width)


def as_signed(pattern: int, width: int) -> int:
    p = pattern & mask(width)
    sign_bit = 1 << (width - 1)
    return p - (1 << width) if (p & sign_bit) else p


def as_signed_defect_wrong_threshold(pattern: int, width: int) -> int:
    """Injected defect: uses (1 << width) instead of (1 << (width - 1))."""
    p = pattern & mask(width)
    wrong_sign_bit = 1 << width
    return p - (1 << width) if (p & wrong_sign_bit) else p


def generate_truth_table(fn: Callable[..., int], num_inputs: int, declared_width: int) -> list[tuple[tuple[int, ...], int]]:
    if num_inputs <= 0 or num_inputs != declared_width:
        raise ValueError(f"Inconsistent width declaration: num_inputs={num_inputs}, declared_width={declared_width}")
    rows = []
    for v in range(1 << num_inputs):
        inputs = tuple((v >> (num_inputs - 1 - i)) & 1 for i in range(num_inputs))
        out = int(bool(fn(*inputs)))
        rows.append((inputs, out))
    return rows


def extract_field(word: int, hi: int, lo: int) -> int:
    if not (0 <= lo <= hi < 32):
        raise ValueError(f"Invalid slice [{hi}:{lo}]")
    return ((word & mask(32)) >> lo) & mask(hi - lo + 1)


def inspect_bitfield(word: int, slices: list[tuple[str, int, int]]) -> dict:
    w = as_unsigned(word, 32)
    extracted = {}
    reconstructed = 0
    for name, hi, lo in slices:
        val = extract_field(w, hi, lo)
        extracted[name] = {"range": f"[{hi}:{lo}]", "value": val, "hex": f"0x{val:X}", "bin": to_bits(val, hi - lo + 1)}
        reconstructed |= (val << lo)
    return {
        "hex32": f"0x{w:08X}",
        "bin32": to_bits(w, 32),
        "unsigned": w,
        "signed": as_signed(w, 32),
        "fields": extracted,
        "reconstructed_hex": f"0x{reconstructed:08X}",
        "roundtrip_ok": (reconstructed == w),
    }


def dut_bitfield_mask_clean(word: int, m: int, width: int = 32) -> tuple[int, int]:
    masked = (word & mask(width)) & (m & mask(width))
    return masked, int(masked != 0)


def dut_bitfield_mask_defect_16bit(word: int, m: int, width: int = 32) -> tuple[int, int]:
    """Injected mask-width defect: silently truncates mask to 16 bits."""
    masked = (word & mask(width)) & (m & 0xFFFF)
    return masked, int(masked != 0)


def dut_logic_unit_clean(a: int, b: int) -> dict[str, int]:
    return {
        "and": a & b,
        "or": a | b,
        "xor": a ^ b,
        "not_a": (~a) & 1,
        "nand": (~(a & b)) & 1,
        "nor": (~(a | b)) & 1,
        "xnor": (~(a ^ b)) & 1,
    }


def dut_logic_unit_mutant_xor(a: int, b: int) -> dict[str, int]:
    d = dut_logic_unit_clean(a, b)
    d["xor"] = a | b
    return d


def dut_mask_unit_32(a: int, b: int, op: int) -> int:
    a &= mask(32)
    b &= mask(32)
    if op == 0:
        return a & b
    if op == 1:
        return a | b
    if op == 2:
        return a ^ b
    if op == 3:
        return (~a) & mask(32)
    raise ValueError(f"Unsupported op {op}")


def dut_mask_unit_32_mutant_op(a: int, b: int, op: int) -> int:
    if op == 2:
        return (a | b) & mask(32)  # wrong op selection for XOR
    return dut_mask_unit_32(a, b, op)


def run_chapter1(evidence_dir: Path | None = None, seed: int = 20260101) -> dict:
    # Noise margin check
    nml = round(0.8 - 0.4, 3)
    nmh = round(2.4 - 2.0, 3)
    assert nml == 0.4 and nmh == 0.4

    # NB01-001: -13 prediction, 4-bit sweep, wraparound, defect
    neg13_8b = as_unsigned(-13, 8)
    assert to_bits(neg13_8b, 8) == "11110011" and neg13_8b == 0xF3
    sweep4 = [{"pat": to_bits(p, 4), "unsigned": as_unsigned(p, 4), "signed": as_signed(p, 4)} for p in range(16)]
    nb01_defect_fails = [
        p for p in range(16) if as_signed_defect_wrong_threshold(p, 4) != as_signed(p, 4)
    ]
    assert nb01_defect_fails == list(range(8, 16))
    wrap_u4 = as_unsigned(15 + 1, 4)
    wrap_s4 = as_signed(7 + 1, 4)
    assert wrap_u4 == 0 and wrap_s4 == -8

    # NB01-002: truth tables + width rejection
    tt_and = generate_truth_table(lambda a, b: a & b, 2, 2)
    tt_or = generate_truth_table(lambda a, b: a | b, 2, 2)
    tt_xor = generate_truth_table(lambda a, b: a ^ b, 2, 2)
    tt_exec = generate_truth_table(lambda e, r, i: e and (not r) and (not i), 3, 3)
    assert sum(row[1] for row in tt_exec) == 1
    rejected_bad_width = False
    try:
        generate_truth_table(lambda a, b: a & b, 2, 3)
    except ValueError:
        rejected_bad_width = True
    assert rejected_bad_width

    # RTL01-001 exhaustive + PASS-FAIL-PASS
    def check_logic(fn) -> tuple[bool, str]:
        for v in range(4):
            a, b = (v >> 1) & 1, v & 1
            exp = {
                "and": int(a == 1 and b == 1),
                "or": int(a == 1 or b == 1),
                "xor": int(a != b),
                "not_a": int(a == 0),
                "nand": int(not (a == 1 and b == 1)),
                "nor": int(not (a == 1 or b == 1)),
                "xnor": int(a == b),
            }
            obs = fn(a, b)
            if obs != exp:
                return False, f"FAIL a={a} b={b} obs={obs} exp={exp}"
        return True, "PASS: all 4 logic-unit combinations verified"

    rtl01_001_p1 = check_logic(dut_logic_unit_clean)
    rtl01_001_f = check_logic(dut_logic_unit_mutant_xor)
    rtl01_001_p2 = check_logic(dut_logic_unit_clean)
    assert rtl01_001_p1[0] and (not rtl01_001_f[0]) and rtl01_001_p2[0]

    # RTL01-002 32-bit mask unit
    rng = random.Random(seed)
    directed_pairs = [
        (0x00000000, 0x00000000),
        (0xFFFFFFFF, 0xFFFFFFFF),
        (0xAAAAAAAA, 0x55555555),
        (0x00000001, 0x80000000),
    ]
    mask_vectors = directed_pairs + [(rng.getrandbits(32), rng.getrandbits(32)) for _ in range(50)]
    rtl01_002_clean_ok = True
    rtl01_002_mutant_fail = ""
    for a, b in mask_vectors:
        for op in range(4):
            exp = [a & b, a | b, a ^ b, (~a) & 0xFFFFFFFF][op]
            if dut_mask_unit_32(a, b, op) != exp:
                rtl01_002_clean_ok = False
            if not rtl01_002_mutant_fail and dut_mask_unit_32_mutant_op(a, b, op) != exp:
                rtl01_002_mutant_fail = f"FAIL op={op} a=0x{a:08X} b=0x{b:08X}"
    assert rtl01_002_clean_ok and rtl01_002_mutant_fail

    # ISA01-001, ISA01-002, ISA01-003
    isa_slices = [
        ("funct7", 31, 25),
        ("rs2", 24, 20),
        ("rs1", 19, 15),
        ("funct3", 14, 12),
        ("rd", 11, 7),
        ("opcode", 6, 0),
    ]
    isa_words = [0x003100B3, 0xFFF28293, 0x00000013]
    isa_inspections = [inspect_bitfield(w, isa_slices) for w in isa_words]
    assert all(x["roundtrip_ok"] for x in isa_inspections)
    pat12 = 0b1111_1111_1101
    sext32 = as_unsigned(as_signed(pat12, 12), 32)
    assert as_unsigned(pat12, 12) == 4093 and as_signed(pat12, 12) == -3 and sext32 == 0xFFFFFFFD

    # Mini project: Bitfield Inspector 100+ deterministic pairs
    rng_bf = random.Random(seed)
    bf_rows = []
    clean_mismatches = 0
    mutant_mismatches = 0
    first_mutant_fail = ""
    for i in range(120):
        w = rng_bf.getrandbits(32)
        m = rng_bf.getrandbits(32)
        exp_m = w & m
        exp_nz = int(exp_m != 0)
        obs_m, obs_nz = dut_bitfield_mask_clean(w, m)
        if (obs_m, obs_nz) != (exp_m, exp_nz):
            clean_mismatches += 1
        mut_m, mut_nz = dut_bitfield_mask_defect_16bit(w, m)
        if (mut_m, mut_nz) != (exp_m, exp_nz):
            mutant_mismatches += 1
            if not first_mutant_fail:
                first_mutant_fail = f"idx={i} w=0x{w:08X} m=0x{m:08X} obs=0x{mut_m:08X} exp=0x{exp_m:08X}"
        bf_rows.append((i, f"0x{w:08X}", f"0x{m:08X}", f"0x{exp_m:08X}", exp_nz, f"0x{obs_m:08X}", obs_nz))

    assert clean_mismatches == 0 and mutant_mismatches > 0

    if evidence_dir is not None:
        evidence_dir.mkdir(parents=True, exist_ok=True)
        with (evidence_dir / "ch01_bitfield_120_vectors.csv").open("w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow(["idx", "word", "mask", "exp_masked", "exp_nonzero", "obs_masked", "obs_nonzero"])
            writer.writerows(bf_rows)
        with (evidence_dir / "ch01_nb01_001_4bit_sweep.csv").open("w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow(["pattern_4b", "unsigned", "signed_2c"])
            for r in sweep4:
                writer.writerow([r["pat"], r["unsigned"], r["signed"]])

    return {
        "chapter": "CH01",
        "wbs": "PR-D1.01",
        "seed": seed,
        "noise_margin": {"NML_V": nml, "NMH_V": nmh},
        "nb01_001": {
            "neg13_8bit_hex": f"0x{neg13_8b:02X}",
            "neg13_8bit_bin": to_bits(neg13_8b, 8),
            "wrap_u4_15_plus_1": wrap_u4,
            "wrap_s4_7_plus_1": wrap_s4,
            "defect_failed_patterns": nb01_defect_fails,
        },
        "nb01_002": {"width_mismatch_rejected": rejected_bad_width, "exec_allowed_true_rows": 1},
        "rtl01_001_pass_fail_pass": {
            "baseline": rtl01_001_p1[1],
            "mutant_xor_as_or": rtl01_001_f[1],
            "repaired": rtl01_001_p2[1],
        },
        "rtl01_002_mask32": {
            "vectors_tested": len(mask_vectors) * 4,
            "clean_ok": rtl01_002_clean_ok,
            "mutant_first_fail": rtl01_002_mutant_fail,
        },
        "isa01": {
            "words_roundtrip_ok": True,
            "sext_111111111101": {"unsigned12": 4093, "signed12": -3, "sext32": f"0x{sext32:08X}"},
            "inspections": isa_inspections,
        },
        "mini_project_bitfield_inspector": {
            "vectors": len(bf_rows),
            "clean_mismatches": clean_mismatches,
            "mutant_16bit_mismatches": mutant_mismatches,
            "mutant_first_fail": first_mutant_fail,
        },
        "overall_status": "PASS",
    }


if __name__ == "__main__":
    import json
    print(json.dumps(run_chapter1(), indent=2))
