# Requirements Traceability Matrix (RTM) — Bab 0–6 (PR-01 Muhammad Fahmi)

| WBS | Requirement / HDS | Independent Model | RTL Artifact | Self-Check & Defect Test (Python) | SV Sim / Lint / Synth | Status |
| --- | --- | --- | --- | --- | --- | --- |
| PR-D1.00 | Toolchain, Repo, PASS–FAIL–PASS gate | `CH00/model/and_gate_model.py` | `CH00/rtl/and_gate.sv` | AND->OR mutant PASS–FAIL–PASS | `OPEN/NOT RUN` (no iverilog) | PARTIAL (Python PASS, SV OPEN) |
| PR-D1.01 | Bits, signed/unsigned, noise margin, logic, Bitfield Inspector | `CH01/model/ch01_models.py` | `edurv32_logic_unit.sv`, `edurv32_mask_unit_32.sv`, `edurv32_bitfield_mask.sv` | Exhaustive + 100+ rand + mutants | `OPEN/NOT RUN` | PARTIAL (Python PASS, SV OPEN) |
| PR-D1.02 | MUX, decoder, priority enc, comparator, Field Router | `CH02/model/ch02_models.py` | `edurv32_mux2_32.sv`, `mux_param`, `decoder`, `priority_enc8`, `compare32`, `instruction_field_router` | Exhaustive 256/32 + DAG + mutants | `OPEN/NOT RUN` | PARTIAL (Python PASS, SV OPEN) |
| PR-D1.03 | DFF, reg, counter, up/down, FSM3, sync2, Control Sequencer | `CH03/model/ch03_models.py` | `dff`, `reg_param`, `counter`, `updown_counter`, `fsm3`, `sync2`, `control_sequencer` | Temporal sweep + illegal recovery + mutants | `OPEN/NOT RUN` | PARTIAL (Python PASS, SV OPEN) |
| PR-D1.04 | HDS-ALU (10 ops, flags, illegal A–F, add/sub, shift, cmp) | `CH04/model/alu_model.py` | `full_adder`, `ripple_adder`, `addsub32`, `shift_compare32`, `edurv32_alu.sv` | Directed + boundary + rand + 8 mutants | `OPEN/NOT RUN` | PARTIAL (Python PASS, SV OPEN) |
| PR-D1.05 | HDS-RF-001..012 (32x32, x0, no reset, collision, RF-ALU slice) | `CH05/model/regfile_model.py` | `regfile_1w1r`, `2r`, `x0_guard`, `edurv32_regfile.sv`, `sva`, `rf_alu_slice` | Directed + collision + rand + 6 mutants + cov | `OPEN/NOT RUN` | PARTIAL (Python PASS, SV OPEN) |
| PR-D1.06 | HDS-DEC-001..015 (fields, I/S/B/U/J imm, OP/OP-IMM, word->ALU) | `CH06/model/decode_model.py` | `instruction_fields`, `imm_gen`, `alu_decode`, `decode_rf_alu_slice` | Directed + round-trip + 9 mutants + `0x00C283B3` | `OPEN/NOT RUN` | PARTIAL (Python PASS, SV OPEN) |
