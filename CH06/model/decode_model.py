"""Chapter 6 independent instruction decode oracle, round-trip tests, 9 mutants, and word->ALU slice."""
from __future__ import annotations

import csv
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "CH04" / "model"))
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "CH05" / "model"))
import alu_model as ch4_alu  # noqa: E402
import regfile_model as ch5_rf  # noqa: E402

MASK32 = 0xFFFF_FFFF
OPCODE_OP     = 0b0110011
OPCODE_OP_IMM = 0b0010011
OPCODE_LOAD   = 0b0000011
OPCODE_STORE  = 0b0100011
OPCODE_BRANCH = 0b1100011
OPCODE_JALR   = 0b1100111
OPCODE_JAL    = 0b1101111
OPCODE_LUI    = 0b0110111
OPCODE_AUIPC  = 0b0010111

IMM_I, IMM_S, IMM_B, IMM_U, IMM_J = 0, 1, 2, 3, 4

OP_TABLE = {
    (0b0000000, 0b000): ch4_alu.ALU_ADD,
    (0b0100000, 0b000): ch4_alu.ALU_SUB,
    (0b0000000, 0b111): ch4_alu.ALU_AND,
    (0b0000000, 0b110): ch4_alu.ALU_OR,
    (0b0000000, 0b100): ch4_alu.ALU_XOR,
    (0b0000000, 0b001): ch4_alu.ALU_SLL,
    (0b0000000, 0b101): ch4_alu.ALU_SRL,
    (0b0100000, 0b101): ch4_alu.ALU_SRA,
    (0b0000000, 0b010): ch4_alu.ALU_SLT,
    (0b0000000, 0b011): ch4_alu.ALU_SLTU,
}


def bits(x: int, hi: int, lo: int) -> int:
    return ((x & MASK32) >> lo) & ((1 << (hi - lo + 1)) - 1)


def sext(val: int, width: int) -> int:
    sign = 1 << (width - 1)
    val &= (1 << width) - 1
    return (val ^ sign) - sign


def extract_fields(inst: int, mutant: str | None = None) -> dict[str, int]:
    w = inst & MASK32
    return {
        "opcode": bits(w, 6, 0),
        "rd": bits(w, 15, 11) if mutant == "wrong_rd_slice" else bits(w, 11, 7),
        "funct3": bits(w, 14, 12),
        "rs1": bits(w, 24, 20) if mutant == "rs1_from_24_20" else bits(w, 19, 15),
        "rs2": bits(w, 24, 20),
        "funct7": bits(w, 31, 25),
    }


def gen_imm(inst: int, kind: int, mutant: str | None = None) -> tuple[int, int]:
    """Returns (imm32_unsigned_pattern, illegal_kind)."""
    w = inst & MASK32
    if kind == IMM_I:
        raw = bits(w, 31, 20)
        return (raw if mutant == "zero_extend_imm" else (sext(raw, 12) & MASK32)), 0
    if kind == IMM_S:
        raw = (bits(w, 31, 25) << 5) | bits(w, 11, 7)
        return (raw if mutant == "zero_extend_imm" else (sext(raw, 12) & MASK32)), 0
    if kind == IMM_B:
        b11 = 0 if mutant == "drop_b_inst7" else bits(w, 7, 7)
        b0 = 1 if mutant == "forget_bj_zero" else 0
        raw = (bits(w, 31, 31) << 12) | (b11 << 11) | (bits(w, 30, 25) << 5) | (bits(w, 11, 8) << 1) | b0
        return (raw if mutant == "zero_extend_imm" else (sext(raw, 13) & MASK32)), 0
    if kind == IMM_U:
        return w & 0xFFFFF000, 0
    if kind == IMM_J:
        b0 = 1 if mutant == "forget_bj_zero" else 0
        raw = (bits(w, 31, 31) << 20) | (bits(w, 19, 12) << 12) | (bits(w, 20, 20) << 11) | (bits(w, 30, 21) << 1) | b0
        return (raw if mutant == "zero_extend_imm" else (sext(raw, 21) & MASK32)), 0
    return 0, 1


def alu_decode(opcode: int, funct3: int, funct7: int, mutant: str | None = None) -> dict[str, int]:
    if opcode == OPCODE_OP:
        if mutant == "ignore_funct7_f3_000" and funct3 == 0:
            return {"alu_op": ch4_alu.ALU_ADD, "op_b_imm": 0, "valid": 1, "illegal": 0}
        if mutant == "sra_as_srl" and funct3 == 0b101 and funct7 == 0b0100000:
            return {"alu_op": ch4_alu.ALU_SRL, "op_b_imm": 0, "valid": 1, "illegal": 0}
        key = (funct7, funct3)
        if key in OP_TABLE:
            return {"alu_op": OP_TABLE[key], "op_b_imm": 0, "valid": 1, "illegal": 0}
        return {"alu_op": 0, "op_b_imm": 0, "valid": 0, "illegal": 1}

    if opcode == OPCODE_OP_IMM:
        if funct3 == 0b000:
            return {"alu_op": ch4_alu.ALU_ADD, "op_b_imm": 1, "valid": 1, "illegal": 0}
        if funct3 == 0b010:
            return {"alu_op": ch4_alu.ALU_SLT, "op_b_imm": 1, "valid": 1, "illegal": 0}
        if funct3 == 0b011:
            return {"alu_op": ch4_alu.ALU_SLTU, "op_b_imm": 1, "valid": 1, "illegal": 0}
        if funct3 == 0b100:
            return {"alu_op": ch4_alu.ALU_XOR, "op_b_imm": 1, "valid": 1, "illegal": 0}
        if funct3 == 0b110:
            return {"alu_op": ch4_alu.ALU_OR, "op_b_imm": 1, "valid": 1, "illegal": 0}
        if funct3 == 0b111:
            return {"alu_op": ch4_alu.ALU_AND, "op_b_imm": 1, "valid": 1, "illegal": 0}
        if funct3 == 0b001:
            if funct7 == 0b0000000 or mutant == "accept_bad_slli":
                return {"alu_op": ch4_alu.ALU_SLL, "op_b_imm": 1, "valid": 1, "illegal": 0}
            return {"alu_op": 0, "op_b_imm": 1, "valid": 0, "illegal": 1}
        if funct3 == 0b101:
            if funct7 == 0b0000000:
                return {"alu_op": ch4_alu.ALU_SRL, "op_b_imm": 1, "valid": 1, "illegal": 0}
            if funct7 == 0b0100000:
                op = ch4_alu.ALU_SRL if mutant == "sra_as_srl" else ch4_alu.ALU_SRA
                return {"alu_op": op, "op_b_imm": 1, "valid": 1, "illegal": 0}
            return {"alu_op": 0, "op_b_imm": 1, "valid": 0, "illegal": 1}
        return {"alu_op": 0, "op_b_imm": 1, "valid": 0, "illegal": 1}

    if mutant == "mark_load_illegal" and opcode == OPCODE_LOAD:
        return {"alu_op": 0, "op_b_imm": 0, "valid": 0, "illegal": 1}
    return {"alu_op": 0, "op_b_imm": 0, "valid": 0, "illegal": 0}


def encode_r_type(funct7: int, rs2: int, rs1: int, funct3: int, rd: int) -> int:
    return ((funct7 & 0x7F) << 25) | ((rs2 & 0x1F) << 20) | ((rs1 & 0x1F) << 15) | ((funct3 & 0x7) << 12) | ((rd & 0x1F) << 7) | OPCODE_OP


def run_chapter6(evidence_dir: Path | None = None, seed: int = 20260601) -> dict:
    # ISA6-001: Anchor word 0x00C283B3 = add x7, x5, x12
    anchor = 0x00C283B3
    af = extract_fields(anchor)
    ad = alu_decode(af["opcode"], af["funct3"], af["funct7"])
    assert af == {"opcode": 0x33, "rd": 7, "funct3": 0, "rs1": 5, "rs2": 12, "funct7": 0}
    assert ad == {"alu_op": ch4_alu.ALU_ADD, "op_b_imm": 0, "valid": 1, "illegal": 0}

    # ISA6-002: SUB 0x40C283B3 (only bit 30 differs)
    sub_word = 0x40C283B3
    assert (anchor ^ sub_word) == (1 << 30)
    sf = extract_fields(sub_word)
    sd = alu_decode(sf["opcode"], sf["funct3"], sf["funct7"])
    assert (sf["rd"], sf["rs1"], sf["rs2"]) == (7, 5, 12) and sd["alu_op"] == ch4_alu.ALU_SUB

    # ISA6-003: I-type immediate sign boundary (+2047 / -2048)
    assert gen_imm(0x7FF00293, IMM_I) == (0x000007FF, 0)
    assert gen_imm(0x80000293, IMM_I) == (0xFFFFF800, 0)

    # ISA6-004 & NB6-001 / NB6-002: 10+ words spanning R/I/S/B/U/J
    nb6_words = [
        ("R_ADD",   0x00C283B3, None),
        ("R_SUB",   0x40C283B3, None),
        ("I_ADDI",  0xFFF28293, IMM_I),
        ("I_MAX",   0x7FF00293, IMM_I),
        ("I_MIN",   0x80000293, IMM_I),
        ("S_SW",    0x00112223, IMM_S),
        ("B_BEQ8",  0x00208463, IMM_B),
        ("B_NEG",   0xFE208EE3, IMM_B),
        ("U_LUI",   0x123452B7, IMM_U),
        ("J_JAL8",  0x008000EF, IMM_J),
    ]
    assert gen_imm(0x00112223, IMM_S) == (0x00000004, 0)
    assert gen_imm(0x00208463, IMM_B) == (0x00000008, 0)
    assert gen_imm(0x123452B7, IMM_U) == (0x12345000, 0)
    assert gen_imm(0x008000EF, IMM_J) == (0x00000008, 0)
    assert (gen_imm(0xFE208EE3, IMM_B)[0] & 1) == 0 and (gen_imm(0xFE208EE3, IMM_B)[0] >> 31) == 1
    assert gen_imm(0x00000000, 5) == (0, 1)  # unsupported imm_kind

    # Non-arithmetic opcodes must NOT be flagged as arithmetic illegal
    for opc in (OPCODE_LOAD, OPCODE_STORE, OPCODE_BRANCH, OPCODE_JALR, OPCODE_JAL, OPCODE_LUI, OPCODE_AUIPC):
        assert alu_decode(opc, 0, 0) == {"alu_op": 0, "op_b_imm": 0, "valid": 0, "illegal": 0}

    # Malformed OP & OP-IMM must assert illegal=1
    assert alu_decode(OPCODE_OP, 0b000, 0b0000001)["illegal"] == 1  # M-ext not in RV32I baseline
    assert alu_decode(OPCODE_OP_IMM, 0b001, 0b0100000)["illegal"] == 1  # invalid SLLI upper bits
    assert alu_decode(OPCODE_OP_IMM, 0b101, 0b1111111)["illegal"] == 1  # invalid SRLI/SRAI upper bits

    # Randomized R-type round-trip (200 instructions)
    rng = random.Random(seed)
    legal_op_keys = list(OP_TABLE.keys())
    for _ in range(200):
        f7, f3 = rng.choice(legal_op_keys)
        rd, rs1, rs2 = rng.randrange(32), rng.randrange(32), rng.randrange(32)
        word = encode_r_type(f7, rs2, rs1, f3, rd)
        f = extract_fields(word)
        d = alu_decode(f["opcode"], f["funct3"], f["funct7"])
        assert (f["rd"], f["rs1"], f["rs2"], f["funct3"], f["funct7"]) == (rd, rs1, rs2, f3, f7)
        assert d["valid"] == 1 and d["illegal"] == 0 and d["alu_op"] == OP_TABLE[(f7, f3)]

    # ALL 9 required Chapter 6 defect injections (Table 6.10)
    def detect(mname: str) -> str:
        if mname == "rs1_from_24_20":
            assert extract_fields(anchor, mname)["rs1"] != af["rs1"]
            return f"0x{anchor:08X}: obs rs1={extract_fields(anchor, mname)['rs1']} exp rs1=5"
        if mname == "wrong_rd_slice":
            assert extract_fields(anchor, mname)["rd"] != af["rd"]
            return f"0x{anchor:08X}: obs rd={extract_fields(anchor, mname)['rd']} exp rd=7"
        if mname == "ignore_funct7_f3_000":
            obs = alu_decode(OPCODE_OP, 0, 0b0100000, mname)["alu_op"]
            assert obs != ch4_alu.ALU_SUB
            return f"0x{sub_word:08X}: obs alu_op={obs} (ADD) exp=1 (SUB)"
        if mname == "sra_as_srl":
            obs = alu_decode(OPCODE_OP, 0b101, 0b0100000, mname)["alu_op"]
            assert obs != ch4_alu.ALU_SRA
            return f"OP SRA: obs alu_op={obs} (SRL) exp=7 (SRA)"
        if mname == "drop_b_inst7":
            w = 0x002080E3  # bit 7 = 1 (imm[11] = 1 -> +2048)
            assert gen_imm(w, IMM_B, mname)[0] != gen_imm(w, IMM_B)[0]
            return f"0x{w:08X}: obs imm_B=0x{gen_imm(w, IMM_B, mname)[0]:08X} exp=0x{gen_imm(w, IMM_B)[0]:08X}"
        if mname == "forget_bj_zero":
            assert (gen_imm(0x00208463, IMM_B, mname)[0] & 1) == 1
            return "B-type imm[0]=1 violates alignment invariant"
        if mname == "zero_extend_imm":
            obs = gen_imm(0xFFF28293, IMM_I, mname)[0]
            assert obs != 0xFFFFFFFF
            return f"0xFFF28293: obs imm_I=0x{obs:08X} exp=0xFFFFFFFF"
        if mname == "accept_bad_slli":
            obs = alu_decode(OPCODE_OP_IMM, 0b001, 0b0100000, mname)
            assert obs["illegal"] == 0
            return "Bad SLLI funct7=0100000 accepted with illegal=0"
        if mname == "mark_load_illegal":
            obs = alu_decode(OPCODE_LOAD, 0b010, 0, mname)
            assert obs["illegal"] == 1
            return "LOAD opcode falsely flagged as arithmetic illegal=1"
        raise AssertionError(f"Unhandled mutant {mname}")

    mutant_names = [
        "rs1_from_24_20", "wrong_rd_slice", "ignore_funct7_f3_000",
        "sra_as_srl", "drop_b_inst7", "forget_bj_zero",
        "zero_extend_imm", "accept_bad_slli", "mark_load_illegal",
    ]
    mutants = {m: {"detected": True, "signature": detect(m)} for m in mutant_names}

    # Mini Project: End-to-End Machine Word -> Ch06 Decode -> Ch05 RegFile -> Ch04 ALU
    rf = ch5_rf.EduRV32RegisterFileModel()
    rf.write(True, 5, 7)
    rf.write(True, 12, 11)
    r_trace = []
    for label, f7, f3, exp_val in [
        ("ADD x7, x5, x12",  0b0000000, 0b000, 18),
        ("SUB x7, x5, x12",  0b0100000, 0b000, (7 - 11) & MASK32),
        ("AND x7, x5, x12",  0b0000000, 0b111, 7 & 11),
        ("OR  x7, x5, x12",  0b0000000, 0b110, 7 | 11),
        ("XOR x7, x5, x12",  0b0000000, 0b100, 7 ^ 11),
        ("SLT x7, x5, x12",  0b0000000, 0b010, 1),
        ("SLTU x7, x5, x12", 0b0000000, 0b011, 1),
    ]:
        word = encode_r_type(f7, 12, 5, f3, 7)
        f = extract_fields(word)
        dec = alu_decode(f["opcode"], f["funct3"], f["funct7"])
        a, b = rf.read_pair(f["rs1"], f["rs2"])
        alu_out = ch4_alu.alu_model(a, b, dec["alu_op"])
        assert alu_out["result"] == exp_val, f"{label}: got {alu_out['result']}, exp {exp_val}"
        r_trace.append((label, f"0x{word:08X}", f["rs1"], f["rs2"], f["rd"], dec["alu_op"], a, b, f"0x{alu_out['result']:08X}"))

    if evidence_dir is not None:
        evidence_dir.mkdir(parents=True, exist_ok=True)
        with (evidence_dir / "ch06_fields_and_immediates.csv").open("w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow(["label", "word", "opcode", "rd", "funct3", "rs1", "rs2", "funct7", "imm_hex"])
            for lbl, w, kind in nb6_words:
                fld = extract_fields(w)
                imm_hex = f"0x{gen_imm(w, kind)[0]:08X}" if kind is not None else "N/A"
                writer.writerow([lbl, f"0x{w:08X}", f"0x{fld['opcode']:02X}", fld["rd"], fld["funct3"], fld["rs1"], fld["rs2"], f"0x{fld['funct7']:02X}", imm_hex])
        with (evidence_dir / "ch06_word_to_alu_trace.csv").open("w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow(["instruction", "word", "rs1", "rs2", "rd_metadata_only", "alu_op", "rs1_data", "rs2_data", "alu_result"])
            writer.writerows(r_trace)

    return {
        "chapter": "CH06",
        "wbs": "PR-D1.06",
        "seed": seed,
        "anchor_word_0x00C283B3": {"fields": af, "decode": ad, "alu_result": 18},
        "roundtrip_r_type_tested": 200,
        "mutants_9_of_9_detected": mutants,
        "end_to_end_word_to_alu_cases": len(r_trace),
        "overall_status": "PASS",
    }


if __name__ == "__main__":
    import json
    print(json.dumps(run_chapter6(), indent=2))
