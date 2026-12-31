# Bab 6 — Instruction Encoding and Decode (`PR-D1.06`)

**Peserta**: PR-01 — Muhammad Fahmi
**Acuan Buku**: Bab 6, halaman tercetak 184–222 (PDF 216–254)
**Status**: **FROZEN** interfaces; model Python independen, round-trip encode/decode, seluruh **9 mutan wajib** & Machine Word to ALU (`0x00C283B3 -> 18`) siap; simulasi `iverilog`/`verilator` & `riscv-gnu-toolchain` tercatat `OPEN/NOT RUN`.

---

## 6.1 – 6.4 Anchor Word, Format Dasar & Peta Decode
- **Anchor Word (`0x00C283B3`)**: `add x7, x5, x12` -> `opcode=0110011 (0x33)`, `rd=7`, `funct3=000`, `rs1=5`, `rs2=12`, `funct7=0000000` -> `alu_operation=ADD (4'h0)`.
- **Posisi Register Stabil**: `rd=[11:7]`, `rs1=[19:15]`, `rs2=[24:20]`.
- **Sign bit immediate**: selalu dari `inst[31]` untuk I/S/B/J; bit `[0]` selalu `0` untuk B dan J.
- **Tiga Modul Terpisah**:
  1. `rtl/edurv32_instruction_fields.sv` (RTL6-001)
  2. `rtl/edurv32_imm_gen.sv` (RTL6-002: `0=I, 1=S, 2=B, 3=U, 4=J, 5..7=unsupported`)
  3. `rtl/edurv32_alu_decode.sv` (RTL6-003 OP & RTL6-004 OP-IMM; menjaga kode ALU frozen Bab 4, tanpa `SUBI`, non-OP/OP-IMM -> `valid=0, illegal=0`).

## 6.7 Representative Root-Cause Record (`0x40C283B3` — `sub x7, x5, x12`)
- **Observed signature**: `opcode/rd/rs1/rs2` benar, namun `alu_operation` keluar `ADD (4'h0)`.
- **Expected signature**: `alu_operation = SUB (4'h1)`.
- **Activation condition**: `opcode=0110011`, `funct3=000`, `funct7=0100000`.
- **Root cause**: decoder mengabaikan `funct7` saat `funct3=000`.
- **Requirement violated**: `HDS-DEC-011`.
- **Repair**: decode pasangan `{funct7_i, funct3_i}` secara eksplisit.

## 6.8.2 Notebook Exercise Track (`NB6-001` – `NB6-004`)
| ID | Concept | Tool | Input | Expected Signature | Evidence |
| --- | --- | --- | --- | --- | --- |
| `NB6-001` | Stable bit positions | T1, T4 | 10+ word lintas R/I/S/B/U/J | Mengubah 1 field hanya mengubah nilai field itu | `model/decode_model.py`, CSV di `evidence/ch06/` |
| `NB6-002` | Immediate reconstruction | T1, T4 | Batas min/max/0/neg/pos I/S/B/U/J | Bit 31 sign ext & B/J bit[0]=0 cocok manual | `model/decode_model.py`, CSV di `evidence/ch06/` |
| `NB6-003` | Arithmetic oracle | T1, T4 | Semua OP & OP-IMM legal + malformed | Kode cocok frozen ALU; malformed -> `illegal=1` | `model/decode_model.py`, CSV di `evidence/ch06/` |
| `NB6-004` | Mutation signatures | T4 | 9 mutan wajib (Tabel 6.10) | Setiap mutan gagal deterministik & pulih PASS | `evidence/ch06/` JSON/log |

## 6.8.3 RTL Exercise Track (`RTL6-001` – `RTL6-005`)
- `RTL6-001`: `rtl/edurv32_instruction_fields.sv`
- `RTL6-002`: `rtl/edurv32_imm_gen.sv`
- `RTL6-003`: `rtl/edurv32_alu_decode.sv` (OP)
- `RTL6-004`: `rtl/edurv32_alu_decode.sv` (OP-IMM + ilegal shift upper bits)
- `RTL6-005`: `rtl/edurv32_decode_rf_alu_slice.sv` (`0x00C283B3` -> `rs1=x5(7)`, `rs2=x12(11)`, `alu_result=18`, **`rd=x7` metadata only — belum ada writeback!**)

## 6.9 ISA Exercise Track (`ISA6-001` – `ISA6-005`)
- **ISA6-001 (`0x00C283B3`)**: `add x7, x5, x12` -> `opcode=0x33, rd=7, f3=0, rs1=5, rs2=12, f7=0`. Disassembly `riscv64-unknown-elf-objdump`: **`OPEN/NOT RUN`** (toolchain belum terpasang).
- **ISA6-002 (`0x00C283B3` -> `0x40C283B3`)**: hanya **bit 30** berubah (`0 -> 1`, sehingga `funct7: 0000000 -> 0100000`); `rd=x7, rs1=x5, rs2=x12` tetap!
- **ISA6-003 (I-type Immediate Sign Boundary)**:
  - `+2047` (`0x7FF`): `addi x5, x0, 2047` -> `0x7FF00293` -> `imm_I = 0x000007FF` (`+2047`)
  - `-2048` (`0x800`): `addi x5, x0, -2048` -> `0x80000293` -> `imm_I = 0xFFFFF800` (`-2048`)
- **ISA6-004 (Enam Contoh Format Dasar RV32I)**:
  - **R**: `0x00C283B3` (`add x7, x5, x12`)
  - **I**: `0xFFF28293` (`addi x5, x5, -1`)
  - **S**: `0x00112223` (`sw x1, 4(x2)`) -> `imm_S = 4`
  - **B**: `0x00208463` (`beq x1, x2, 8`) -> `imm_B = 8`
  - **U**: `0x123452B7` (`lui x5, 0x12345`) -> `imm_U = 0x12345000`
  - **J**: `0x008000EF` (`jal x1, 8`) -> `imm_J = 8`
- **ISA6-005 (Assembler Cross-Check)**: prediksi manual & oracle Python **PASS**; cross-check `as`/`objdump -M no-aliases -march=rv32i` dicatat **`OPEN/NOT RUN`**.

## 6.9.1 Integrated Mini Project: Machine Word to ALU Evidence
```text
0x00C283B3 -> [Ch06 Field + ALU Decode] -> rs1=5, rs2=12, rd=7 (metadata), alu_op=ADD
                                            |      |
                                            v      v
                                       [Ch05 RegFile (x5=7, x12=11)] -> 7, 11
                                                                          |
                                                                          v
                                                                   [Ch04 Frozen ALU] -> result = 18
```
Keterbatasan eksplisit: `OP-IMM` sudah mengeluarkan `operand_b_is_imm_o=1` dan `imm_o`, namun MUX pemilih `rs2` vs `imm` dan jalur writeback `rd` **belum dibangun** (dijadwalkan Bab 8–9).
