"""Chapter 5 independent Register File model, NB5-001..004, RF-ALU slice, coverage, and 6 mutants."""
from __future__ import annotations

import csv
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "CH04" / "model"))
import alu_model as ch4_alu  # noqa: E402


class EduRV32RegisterFileModel:
    NUM_REGS = 32
    MASK = 0xFFFF_FFFF

    def __init__(self, mutant: str | None = None):
        self.regs: list[int | None] = [None] * self.NUM_REGS
        self.mutant = mutant

    @staticmethod
    def _check_addr(addr: int) -> None:
        if not isinstance(addr, int):
            raise TypeError(f"Invalid/unknown control address: {addr!r}")
        if not 0 <= addr < 32:
            raise ValueError(f"Register address out of range: {addr}")

    def read_port1(self, addr1: int, pending_we: bool = False, pending_waddr: int = 0, pending_wdata: int = 0) -> int | None:
        self._check_addr(addr1)
        if self.mutant == "wrong_collision" and pending_we and addr1 == pending_waddr and addr1 != 0:
            return pending_wdata & self.MASK  # violates ADR-RF-002 (write-through before edge)
        if addr1 == 0 and self.mutant != "writable_x0":
            return 0
        return self.regs[addr1]

    def read_port2(self, addr1: int, addr2: int, pending_we: bool = False, pending_waddr: int = 0, pending_wdata: int = 0) -> int | None:
        self._check_addr(addr2)
        if self.mutant == "port2_uses_raddr1":
            return self.read_port1(addr1, pending_we, pending_waddr, pending_wdata)
        if self.mutant == "wrong_collision" and pending_we and addr2 == pending_waddr and addr2 != 0:
            return pending_wdata & self.MASK
        if addr2 == 0 and self.mutant != "writable_x0":
            return 0
        return self.regs[addr2]

    def read_pair(self, addr1: int, addr2: int, pending_we: bool = False, pending_waddr: int = 0, pending_wdata: int = 0) -> tuple[int | None, int | None]:
        return (
            self.read_port1(addr1, pending_we, pending_waddr, pending_wdata),
            self.read_port2(addr1, addr2, pending_we, pending_waddr, pending_wdata),
        )

    def write(self, enable: bool | None, addr: int, data: int) -> None:
        if not isinstance(enable, bool):
            if self.mutant == "mask_unknown_as_zero":
                return  # silently hides unknown control!
            raise TypeError(f"Unknown/invalid write enable: {enable!r}")
        self._check_addr(addr)
        eff_en = True if self.mutant == "ignore_we" else enable
        if not eff_en:
            return
        if addr == 0 and self.mutant != "writable_x0":
            return
        target = (addr + 1) & 0x1F if (self.mutant == "waddr_off_by_one" and addr != 0) else addr
        self.regs[target] = data & self.MASK


def run_chapter5(evidence_dir: Path | None = None, seed: int = 20260501) -> dict:
    # NB5-001: Architectural model & uninitialized None check
    rf = EduRV32RegisterFileModel()
    assert rf.read_port1(0) == 0
    assert rf.read_port1(5) is None  # no reset granted by HDS-RF-010
    rf.write(True, 5, 0x12345678)
    rf.write(True, 12, 0xCAFEBABE)
    assert rf.read_pair(5, 12) == (0x12345678, 0xCAFEBABE)
    assert rf.read_pair(12, 12) == (0xCAFEBABE, 0xCAFEBABE)
    rf.write(True, 0, 0xDEADBEEF)
    assert rf.read_port1(0) == 0 and rf.read_port2(0, 0) == 0

    # NB5-002: Collision timeline (ADR-RF-002)
    rf.write(True, 7, 0x11111111)
    before = rf.read_pair(7, 7, pending_we=True, pending_waddr=7, pending_wdata=0xA5A55A5A)
    rf.write(True, 7, 0xA5A55A5A)
    after = rf.read_pair(7, 7)
    assert before == (0x11111111, 0x11111111) and after == (0xA5A55A5A, 0xA5A55A5A)

    # Disabled write preserves state
    rf.write(True, 9, 0x11111111)
    rf.write(False, 9, 0x22222222)
    assert rf.read_port1(9) == 0x11111111

    # NB5-003: Initialize x1..x31 + 1000-cycle seeded scoreboard & coverage tracker
    oracle = EduRV32RegisterFileModel()
    dut = EduRV32RegisterFileModel()
    for i in range(1, 32):
        val = 0x1000_0000 + i
        oracle.write(True, i, val)
        dut.write(True, i, val)

    rng = random.Random(seed)
    cov = {
        "r1_seen": set(), "r2_seen": set(), "w_seen": set(),
        "we_0": 0, "we_1": 0, "same_read": 0, "diff_read": 0,
        "coll_r1": 0, "coll_r2": 0, "coll_both": 0, "attempt_write_x0": 0,
    }
    for _ in range(1000):
        r1 = rng.randrange(32)
        r2 = rng.randrange(32)
        we = bool(rng.randrange(2))
        wa = rng.randrange(32)
        wd = rng.getrandbits(32)

        cov["r1_seen"].add(r1)
        cov["r2_seen"].add(r2)
        cov["w_seen"].add(wa)
        cov["we_1" if we else "we_0"] += 1
        cov["same_read" if r1 == r2 else "diff_read"] += 1
        if we and wa == r1:
            cov["coll_r1"] += 1
        if we and wa == r2:
            cov["coll_r2"] += 1
        if we and wa == r1 and wa == r2:
            cov["coll_both"] += 1
        if we and wa == 0:
            cov["attempt_write_x0"] += 1

        assert dut.read_pair(r1, r2, we, wa, wd) == oracle.read_pair(r1, r2, we, wa, wd)
        oracle.write(we, wa, wd)
        dut.write(we, wa, wd)
        assert dut.read_pair(r1, r2) == oracle.read_pair(r1, r2)

    assert len(cov["r1_seen"]) == 32 and len(cov["r2_seen"]) == 32 and len(cov["w_seen"]) == 32

    # NB5-004 + Table 5.7: All 6 required register-file mutants detected
    def test_mutant(mname: str) -> str:
        m = EduRV32RegisterFileModel(mutant=mname)
        g = EduRV32RegisterFileModel()
        if mname == "writable_x0":
            m.write(True, 0, 0xDEADBEEF); g.write(True, 0, 0xDEADBEEF)
            assert m.read_port1(0) != g.read_port1(0)
            return f"x0 read after write: obs=0x{m.read_port1(0):08X} exp=0x00000000"
        if mname == "port2_uses_raddr1":
            m.write(True, 5, 0x11); m.write(True, 12, 0x22)
            g.write(True, 5, 0x11); g.write(True, 12, 0x22)
            assert m.read_pair(5, 12) != g.read_pair(5, 12)
            return f"dual read (5,12): obs={m.read_pair(5, 12)} exp={g.read_pair(5, 12)}"
        if mname == "ignore_we":
            m.write(True, 9, 0x11111111); g.write(True, 9, 0x11111111)
            m.write(False, 9, 0x22222222); g.write(False, 9, 0x22222222)
            assert m.read_port1(9) != g.read_port1(9)
            return f"we=0 write x9: obs=0x{m.read_port1(9):08X} exp=0x11111111"
        if mname == "waddr_off_by_one":
            m.write(True, 5, 0xABCD); g.write(True, 5, 0xABCD)
            assert m.read_port1(5) != g.read_port1(5)
            return f"write x5 read x5: obs={m.read_port1(5)} exp=0xABCD"
        if mname == "wrong_collision":
            m.write(True, 7, 0x11111111); g.write(True, 7, 0x11111111)
            obs = m.read_pair(7, 7, True, 7, 0xA5A55A5A)
            exp = g.read_pair(7, 7, True, 7, 0xA5A55A5A)
            assert obs != exp
            return f"collision before edge: obs={obs} exp={exp}"
        if mname == "mask_unknown_as_zero":
            # Clean model raises TypeError on unknown enable; mutant silently ignores
            clean_raised = False
            try:
                g.write(None, 5, 0x1234)
            except TypeError:
                clean_raised = True
            m.write(None, 5, 0x1234)  # silently masked!
            assert clean_raised
            return "unknown we=None: clean raises TypeError, mutant silently masks"
        raise AssertionError(f"Unhandled mutant {mname}")

    mutants = {k: {"detected": True, "signature": test_mutant(k)} for k in [
        "writable_x0", "port2_uses_raddr1", "ignore_we",
        "waddr_off_by_one", "wrong_collision", "mask_unknown_as_zero",
    ]}

    # Mini Project: Verified Register-ALU Slice (exact Chapter 5 initialization set)
    slice_rf = EduRV32RegisterFileModel()
    init_vals = {1: 0x00000005, 2: 0x00000003, 3: 0xFFFFFFFF, 4: 0x80000000, 10: 0x00000020, 11: 0x00000004}
    for r, v in init_vals.items():
        slice_rf.write(True, r, v)

    slice_tests = [
        ("ADD x1, x2",  1, 2, ch4_alu.ALU_ADD,  0x00000008),
        ("SUB x1, x2",  1, 2, ch4_alu.ALU_SUB,  0x00000002),
        ("AND x1, x2",  1, 2, ch4_alu.ALU_AND,  0x00000001),
        ("OR  x1, x2",  1, 2, ch4_alu.ALU_OR,   0x00000007),
        ("XOR x1, x2",  1, 2, ch4_alu.ALU_XOR,  0x00000006),
        ("SLL x10, x11",10, 11, ch4_alu.ALU_SLL, 0x00000200),
        ("SRL x4, x11", 4, 11, ch4_alu.ALU_SRL, 0x08000000),
        ("SRA x4, x11", 4, 11, ch4_alu.ALU_SRA, 0xF8000000),
        ("SLT x3, x1",  3, 1, ch4_alu.ALU_SLT,  0x00000001),
        ("SLTU x3, x1", 3, 1, ch4_alu.ALU_SLTU, 0x00000000),
        ("ADD x0, x1",  0, 1, ch4_alu.ALU_ADD,  0x00000005),
        ("SUB x1, x0",  1, 0, ch4_alu.ALU_SUB,  0x00000005),
        ("ILLEGAL F",   1, 2, 0xF,              0x00000000),
    ]
    slice_rows = []
    for label, rs1, rs2, op, exp_res in slice_tests:
        a, b = slice_rf.read_pair(rs1, rs2)
        out = ch4_alu.alu_model(a, b, op)
        assert out["result"] == exp_res, f"{label}: got {out['result']:#x}, exp {exp_res:#x}"
        if op >= 0xA:
            assert out["illegal"] == 1
        slice_rows.append((label, rs1, rs2, f"0x{a:08X}", f"0x{b:08X}", op, f"0x{out['result']:08X}", out["illegal"]))

    if evidence_dir is not None:
        evidence_dir.mkdir(parents=True, exist_ok=True)
        with (evidence_dir / "ch05_rf_alu_slice_trace.csv").open("w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow(["case", "rs1", "rs2", "rs1_data", "rs2_data", "alu_op", "result", "illegal"])
            writer.writerows(slice_rows)

    return {
        "chapter": "CH05",
        "wbs": "PR-D1.05",
        "seed": seed,
        "collision_before_after": {"before": [f"0x{x:08X}" for x in before], "after": [f"0x{x:08X}" for x in after]},
        "coverage_1000_cycles": {
            "unique_r1": len(cov["r1_seen"]), "unique_r2": len(cov["r2_seen"]), "unique_w": len(cov["w_seen"]),
            "we_0": cov["we_0"], "we_1": cov["we_1"],
            "same_read": cov["same_read"], "diff_read": cov["diff_read"],
            "coll_r1": cov["coll_r1"], "coll_r2": cov["coll_r2"], "coll_both": cov["coll_both"],
            "attempt_write_x0": cov["attempt_write_x0"],
        },
        "mutants_6_of_6_detected": mutants,
        "mini_project_rf_alu_slice_cases": len(slice_rows),
        "overall_status": "PASS",
    }


if __name__ == "__main__":
    import json
    print(json.dumps(run_chapter5(), indent=2))
