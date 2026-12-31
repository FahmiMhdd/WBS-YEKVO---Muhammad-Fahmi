# EduRV-32 Processor Progress Baseline — Akhir Hari 01 (Bab 0–6)

## Inventaris Kemampuan EduRV-32
| Elemen Prosesor | Bab | Status | Keterangan |
| --- | --- | --- | --- |
| Engineering method, BIBC, Evidence Ladder, PASS–FAIL–PASS | Ch00 | `[x]` | Baseline repo, Python verified; SV sim OPEN |
| Physical-to-digital threshold & noise margin model | Ch01 | `[x]` | `NML = 0.4 V`, `NMH = 0.4 V` |
| Bit & 32-bit word representation, unsigned/two's complement | Ch01 | `[x]` | NB01-001, NB01-002, Bitfield Inspector |
| Boolean primitives & 32-bit mask unit | Ch01 | `[x]` | Exhaustive truth table & defect PASS–FAIL–PASS |
| Multiplexers, one-hot decoders, priority encoder, comparators | Ch02 | `[x]` | Instruction Field Router + DAG path estimator |
| Clocked-state convention, register, counter, FSM, CDC/RDC | Ch03 | `[x]` | Verified Control Sequencer (`IDLE-LOAD-EXEC-DONE`) |
| 32-bit ALU (frozen interface, 10 ops + status + illegal) | Ch04 | `[x]` | Python oracle & 8 mutants PASS; SV sim OPEN |
| 32×32 Register File (frozen, immutable x0, no reset, collision) | Ch05 | `[x]` | Python oracle, 6 mutants, RF-ALU slice PASS; SV sim OPEN |
| Instruction fields, I/S/B/U/J immediate gen, OP/OP-IMM decode | Ch06 | `[x]` | `0x00C283B3 -> rs1=x5, rs2=x12, rd=x7, ADD -> 18` |
| Program Counter & Control Flow (branch/JAL/JALR) | Ch07 | `[ ]` | Jadwal Hari 02 |
| Single-Cycle Datapath (operand/writeback muxes) | Ch08 | `[ ]` | Jadwal Hari 02 |
| Control Unit & RV32I Execution | Ch09 | `[ ]` | Jadwal Hari 02 |
| Loads, Stores & Memory Interface | Ch10 | `[ ]` | Jadwal Hari 02 |
| Complete Single-Cycle Core (Ch11) – FPGA SoC P1 (Ch18) | Ch11–18 | `[ ]` | Jadwal Hari 03–04 |

## Catatan Jalur Kritis Konseptual Sampai Bab 6
`instruction[31:0]` → Field/Function Decode (Ch06) → Register File Read (Ch05) → 32-bit ALU (Ch04) → `result_o[31:0] + status` (belum ada writeback & belum ada STA fisik).
