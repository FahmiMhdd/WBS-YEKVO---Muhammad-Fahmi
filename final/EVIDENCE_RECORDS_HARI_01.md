# Engineering Evidence Records Formal — Hari 01 (`PR-01` Muhammad Fahmi)

Format kartu mengikuti standar YEKVO (`Test ID / Req ID`, `Core Revision`, `Input / Seed`, `Simulator & Ver`, `Command Repro`, `Status`, `Expected Signature`, `Observed Signature`, `Injected Defect`, `Reviewer`, **`What is proven`**, **`What is NOT proven`**).

> **Catatan Jujur (*No False Readiness*)**: Seluruh `Status: PASS (Python)` berasal dari eksekusi nyata pada `Python 3.13.0`. Simulasi SystemVerilog (`iverilog`/`vvp`), lint (`verilator`), sintesis (`yosys`), waveform `gtkwave`, dan `riscv64-unknown-elf-objdump` belum terpasang di mesin Windows lokal sehingga berstatus **`OPEN/NOT RUN`**.

---

## EV-D1-00 (`PR-D1.00` / Bab 0) — Baseline Environment & AND-Gate PASS–FAIL–PASS
| Field | Nilai | Field | Nilai |
| --- | --- | --- | --- |
| Test ID / Req ID | `EV-D1-00` (`PR-D1.00` / Bab 0.5–0.6) | Block / Revision | `CH00/rtl/and_gate.sv` (`RESTORED 0-byte diff`) |
| Input / Seed | Exhaustive 4 kombinasi `(00,01,10,11)` | Simulator & Ver | Python `3.13.0` (`and_gate_model.py`); SV `OPEN/NOT RUN` |
| Command Repro | `python run_all_python_verification.py` | Status | **PASS (Python)** / `OPEN/NOT RUN` (SV) |
| Expected Signature | Clean: `0,0,0,1`; Mutant OR: gagal di `a=0,b=1` (`obs=1, exp=0`); Repaired: PASS |
| Observed Signature | Clean PASS -> MUT-00 `FAIL a=0 b=1 y=1 expected=0` -> Repaired PASS (`REPAIR_DIFF_BYTES=0`) |
| Injected Defect | `MUT-00`: `assign y_o = a_i | b_i;` (`evidence/mutations/MUT-00_ch00_and_to_or.diff`) |
| Reviewer | Muhammad Fahmi / Cross-Review: ________________________ |
| **What is proven** | Rantai reproduksi Python lokal, pencatatan versi tool, manifest SHA-256, dan sensitivitas tes AND-gate terhadap mutan OR. |
| **What is NOT proven** | Kompilasi `iverilog -g2012`, simulasi `vvp`, waveform `gtkwave`, maupun reproduksi bersih di mesin terpisah. |

## EV-D1-01 (`PR-D1.01` / Bab 1) — Bits, Representation, Logic Unit & Bitfield Inspector
| Field | Nilai | Field | Nilai |
| --- | --- | --- | --- |
| Test ID / Req ID | `EV-D1-01` (`PR-D1.01` / NB01, RTL01, ISA01) | Block / Revision | `edurv32_logic_unit.sv`, `mask_unit_32.sv`, `bitfield_mask.sv` |
| Input / Seed | Seed `20260101` (120 pasang PRNG 32-bit + 3 word ISA01) | Simulator & Ver | Python `3.13.0` (`ch01_models.py`); SV `OPEN/NOT RUN` |
| Command Repro | `python CH01/model/ch01_models.py` | Status | **PASS (Python)** / `OPEN/NOT RUN` (SV) |
| Expected Signature | `NML=NMH=0.4V`, `-13 = 0xF3`, `sext(12'hFFD)=0xFFFFFFFD`, 120/120 Bitfield cocok |
| Observed Signature | 120/120 clean PASS; mutan mask 16-bit gagal di **117/120** vektor; mutan `xor=a|b` gagal di `1,1` |
| Injected Defect | Wrong signed threshold (`[8..15]`), `xor->or`, mask op error, 16-bit mask truncation |
| Reviewer | Muhammad Fahmi / Cross-Review: ________________________ |
| **What is proven** | Konversi eksak biner/hex/signed/unsigned, wraparound, tabel kebenaran, ekstraksi field 32-bit & sensitivitas defect. |
| **What is NOT proven** | Timing delay fisik transistor, noise margin analog riil, kompilasi/simulasi RTL di EDA. |

## EV-D1-02 (`PR-D1.02` / Bab 2) — Combinational Library & Instruction Field Router
| Field | Nilai | Field | Nilai |
| --- | --- | --- | --- |
| Test ID / Req ID | `EV-D1-02` (`PR-D1.02` / NB02, RTL02, ISA02) | Block / Revision | `edurv32_instruction_field_router.sv` + lib Ch02 |
| Input / Seed | Exhaustive 256 pola PrioEnc8; 32 idx Decoder; 128 baris Router | Simulator & Ver | Python `3.13.0` (`ch02_models.py`); SV `OPEN/NOT RUN` |
| Command Repro | `python CH02/model/ch02_models.py` | Status | **PASS (Python)** / `OPEN/NOT RUN` (SV) |
| Expected Signature | One-hot saat `en=1`, DAG serial `300ps` vs balanced `200ps`, illegal `sel=11 -> zero + flag` |
| Observed Signature | 256/256 PrioEnc8, 12 pasangan beda signed/unsigned, 128 baris CSV Router, SOP counterexample `(0,0,1)` |
| Injected Defect | Decoder off-by-one, alias `31->30`, reversed priority (`00000011`), swapped `rs1/rs2` |
| Reviewer | Muhammad Fahmi / Cross-Review: ________________________ |
| **What is proven** | Kontrak deterministik input-sekarang, kebijakan illegal selector (`ADR-CH02-001`), estimasi kedalaman logika konseptual. |
| **What is NOT proven** | Eliminasi glitch fisik, STA/timing sintesis Yosys, simulasi SystemVerilog. |

## EV-D1-03 (`PR-D1.03` / Bab 3) — Sequential State & Control Sequencer
| Field | Nilai | Field | Nilai |
| --- | --- | --- | --- |
| Test ID / Req ID | `EV-D1-03` (`PR-D1.03` / NB3, RTL3, ISA3) | Block / Revision | `edurv32_control_sequencer.sv` + lib Ch03 |
| Input / Seed | 9 skenario transisi + illegal `99` + sweep counter width 2–8 | Simulator & Ver | Python `3.13.0` (`ch03_models.py`); SV `OPEN/NOT RUN` |
| Command Repro | `python CH03/model/ch03_models.py` | Status | **PASS (Python)** / `OPEN/NOT RUN` (SV) |
| Expected Signature | `IDLE->LOAD->EXEC->DONE->IDLE` (Moore); reset/illegal -> `IDLE`; timing edukasi `2160 ps` |
| Observed Signature | 9/9 skenario PASS (lihat Gambar 4 Panel A); 3/3 mutan terdeteksi; `f_max_ideal = 462.96 MHz` |
| Injected Defect | `missing_transition`, `reversed_output`, `wrong_edge_model` |
| Reviewer | Muhammad Fahmi / Cross-Review: ________________________ |
| **What is proven** | Semantik transisi state diskret, pemulihan illegal state, prioritas reset, aritmatika timing edukasi. |
| **What is NOT proven** | Perilaku analog metastabilitas, nilai MTBF silikon riil, STA, lint/simulasi SV & GTKWave VCD. |

## EV-D1-04 (`PR-D1.04` / Bab 4) — Frozen 32-Bit ALU Release Candidate
| Field | Nilai | Field | Nilai |
| --- | --- | --- | --- |
| Test ID / Req ID | `EV-D1-04` (`PR-D1.04` / HDS-ALU) | Block / Revision | `CH04/rtl/edurv32_alu.sv` (**FROZEN**, `0-byte diff`) |
| Input / Seed | Seed `20260401` — **1.316 vektor** (boundary + illegal + 500 PRNG) | Simulator & Ver | Python `3.13.0` (`alu_model.py`); SV `OPEN/NOT RUN` |
| Command Repro | `python CH04/model/alu_model.py` | Status | **PASS (Python)** / `OPEN/NOT RUN` (SV) |
| Expected Signature | 10 operasi cocok Tabel 4.8; `A..F -> r=0, ill=1`; 4 kelas `(carry, overflow)` terpisah |
| Observed Signature | 1.316/1.316 PASS; **8/8 mutan wajib terdeteksi**; `MUT-04` diff & fail log terlampir (`REPAIR_DIFF_BYTES=0`) |
| Injected Defect | `broken_carry`, `forgot_sub_plus1` (`MUT-04`), `carry_as_overflow`, `slt_as_unsigned`, `sra_as_srl`, `unbounded_shift`, `alias_sub_to_add`, `remove_illegal_default` |
| Reviewer | Muhammad Fahmi / Cross-Review: ________________________ |
| **What is proven** | Ketepatan aritmatika 32-bit, pemisahan carry/overflow/borrow, shift `b[4:0]`, signedness SLT/SRA, safe default illegal. |
| **What is NOT proven** | Kompilasi `iverilog`, sintesis bebas latch Yosys, STA/Fmax fisik ALU. |

## EV-D1-05 (`PR-D1.05` / Bab 5) — Frozen 32×32 Register File & RF–ALU Slice
| Field | Nilai | Field | Nilai |
| --- | --- | --- | --- |
| Test ID / Req ID | `EV-D1-05` (`PR-D1.05` / HDS-RF-001..012) | Block / Revision | `CH05/rtl/edurv32_regfile.sv` (**FROZEN**, `0-byte diff`) |
| Input / Seed | Seed `20260501` — 1.000 siklus random + 13 kasus RF–ALU | Simulator & Ver | Python `3.13.0` (`regfile_model.py`); SV `OPEN/NOT RUN` |
| Command Repro | `python CH05/model/regfile_model.py` | Status | **PASS (Python)** / `OPEN/NOT RUN` (SV) |
| Expected Signature | `x0==0` kebal tulis; no reset `x1..x31`; collision OLD->NEW; 32/32 indeks tercakup |
| Observed Signature | 1.000/1.000 PASS (32/32 idx, `coll_r1=17, coll_r2=17, coll_both=1, attempt_write_x0=15`); **6/6 mutan** |
| Injected Defect | `writable_x0` (`MUT-05`), `port2_uses_raddr1`, `ignore_we`, `waddr_off_by_one`, `wrong_collision`, `mask_unknown_as_zero` |
| Reviewer | Muhammad Fahmi / Cross-Review: ________________________ |
| **What is proven** | Invarian `x0`, independensi 2 port baca, semantik collision (`ADR-RF-002`), integrasi bersih dengan ALU frozen Bab 4. |
| **What is NOT proven** | Eksekusi SVA `edurv32_regfile_sva.sv` di simulator SV, inferensi SRAM/BRAM fisik. |

## EV-D1-06 (`PR-D1.06` / Bab 6) — Frozen Instruction Decode & Word-to-ALU (`0x00C283B3`)
| Field | Nilai | Field | Nilai |
| --- | --- | --- | --- |
| Test ID / Req ID | `EV-D1-06` (`PR-D1.06` / HDS-DEC-001..015) | Block / Revision | `fields`, `imm_gen`, `alu_decode` (**FROZEN**, `0-byte diff`) |
| Input / Seed | Seed `20260601` — 200 round-trip R-type + 10 word R/I/S/B/U/J + 7 word->ALU | Simulator & Ver | Python `3.13.0` (`decode_model.py`); SV/GNU `OPEN/NOT RUN` |
| Command Repro | `python CH06/model/decode_model.py` | Status | **PASS (Python)** / `OPEN/NOT RUN` (SV/objdump) |
| Expected Signature | `0x00C283B3` (`x5=7, x12=11`) -> `alu_result=18`; `0x40C283B3 -> SUB (-4)`; B/J `imm[0]=0` |
| Observed Signature | 200/200 round-trip PASS; 7/7 end-to-end word->ALU PASS; **9/9 mutan wajib terdeteksi** (`MUT-06` diff terlampir) |
| Injected Defect | `rs1_from_24_20`, `wrong_rd_slice`, `ignore_funct7_f3_000` (`MUT-06`), `sra_as_srl`, `drop_b_inst7`, `forget_bj_zero`, `zero_extend_imm`, `accept_bad_slli`, `mark_load_illegal` |
| Reviewer | Muhammad Fahmi / Cross-Review: ________________________ |
| **What is proven** | Ekstraksi field stabil, rekonstruksi immediate I/S/B/U/J, legalitas OP/OP-IMM tanpa `SUBI`, pemetaan ke ALU frozen Bab 4. |
| **What is NOT proven** | Writeback `rd`, operand MUX `OP-IMM` (Bab 8–9), cross-check `riscv64-unknown-elf-objdump`, simulasi SV. |

---

## Lembar Sign-Off Gate Hari 1 & Kesiapan Defense

| Item Sign-Off | Catatan & Status |
| --- | --- |
| Status Gate H1 (Model Python & Oracle) | **[ X ] PASS (Python 7/7 Bab)** — seluruh kontrak, oracle independen, 25+ mutan, & `0x00C283B3 -> 18` terverifikasi nyata |
| Status Gate H1 (Simulasi SV / EDA / Waveform) | **[ X ] `OPEN/NOT RUN`** — `iverilog`, `vvp`, `verilator`, `yosys`, `gtkwave`, `riscv-gnu-toolchain` belum terpasang di mesin Windows lokal |
| Peserta / Implementer | **PR-01 — Muhammad Fahmi** &nbsp;|&nbsp; Tanggal: 30 Desember 2026 |
| Instructor / Independent Reviewer | Nama: ______________________________ &nbsp;|&nbsp; Paraf / Tanggal: ______________________ |
