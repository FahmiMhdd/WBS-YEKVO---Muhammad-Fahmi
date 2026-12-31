# Bab 2 — Combinational Logic: Building Paths Without Memory (`PR-D1.02`)

**Peserta**: PR-01 — Muhammad Fahmi
**Acuan Buku**: Bab 2, halaman tercetak 55–84 (PDF 87–116)
**Status**: Model Python, exhaustive tests, DAG critical-path estimator, Instruction Field Router & defect tests siap; simulasi `iverilog`/`verilator` tercatat `OPEN/NOT RUN`.

---

## 2.1 – 2.2 Notice & Predict, MUX, Decoder, Priority Encoder, Comparator
- **Notice & Predict MUX**: `(reg=0, imm=1, sel=0) -> 0`; `(0, 1, sel=1) -> 1`; bila keduanya sama, output bernilai sama tanpa bergantung sel; bila `sel` berubah, output segera beralih (setelah propagation delay).
- **Decoder vs Demultiplexer**: Decoder mengubah kode biner menjadi kontrol **one-hot** (`enable=1 => $onehot(onehot_o)`); Demux merutekan **data** ke satu tujuan.
- **Priority Encoder 8-input** (`RTL02-003`): MSB `request_i[7]` prioritas tertinggi, `request_i[0]` terendah; `request_i == 8'b0 -> valid_o = 0, index_o = 3'b000`.
- **Signed vs Unsigned Comparator** (`RTL02-004`):
  - `0xFFFFFFFF` vs `0x00000000`: unsigned `>`, signed `<`.
  - `0x80000000` vs `0x7FFFFFFF`: unsigned `>`, signed `<`.

## 2.3 – 2.4 Boolean Equation, 3 RTL Styles, Latch Trap, Loops & Glitches
- 3 gaya RTL: continuous assignment (`assign`), conditional operator (`?:`), `always_comb` default-first.
- **Incomplete-assignment trap**: `if (enable_i) y_o = a_i;` di dalam `always_comb` tanpa nilai default menginferensi **latch tak disengaja**.
- **Combinational loop**: contoh `a = ~b; b = ~a;` — tidak bisa dirunut mundur ke input primer/state tanpa melewati node yang sama dua kali.
- **Illegal control policy (`ADR-CH02-001`)**: `Force safe output (0) + explicit error flag (illegal_sel_o)`.
- **Logic depth**: 4-input serial chain = **3 level** ($3t_g$); balanced tree = **2 level** ($2t_g$).

## 2.6 Notebook Exercise Track
- **NB02-001**: Model MUX & $N$-to-$2^N$ decoder + one-hot/disabled invariants + injeksi off-by-one shift defect + ekspor vektor CSV.
- **NB02-002**: Boolean Simplification Checker (canonical SOP vs simplified vs salah) dengan pembuktian exhaustive & counterexample otomatis.
- **NB02-003**: Critical-Path Estimator (DAG topological longest path) membandingkan reduksi serial 4-input (`3` level) vs balanced tree (`2` level).

## 2.6.1 RTL Exercise Track
- **RTL02-001**: `rtl/edurv32_mux_param.sv` (parameter `WIDTH`, `NUM_INPUTS`, safe zero + `illegal_sel_o`).
- **RTL02-002**: `rtl/edurv32_decoder.sv` (5-to-32 decoder dengan enable + mutan alias indeks 31 ke 30).
- **RTL02-003**: `rtl/edurv32_priority_enc8.sv` (uji exhaustive 256 pola + mutan prioritas terbalik).
- **RTL02-004**: `rtl/edurv32_compare32.sv` (equality, unsigned `<`, signed `<` pada 5 nilai batas wajib).

## 2.6.2 ISA Exercise Track
### ISA02-001 — Opcode Pattern Preview (`bits [6:0]`)
| Word | `opcode[6:0]` (bin) | `opcode` (hex) | Kelompok |
| --- | --- | --- | --- |
| `0x003100B3` | `0110011` | `0x33` | Unik A (OP) |
| `0x00012083` | `0000011` | `0x03` | Unik B (LOAD) |
| `0x00112223` | `0100011` | `0x23` | Unik C (STORE) |
| `0x00000013` | `0010011` | `0x13` | Unik D (OP-IMM) |
Keempat pola berbeda seluruhnya -> one-hot 4 kategori (`0001, 0010, 0100, 1000`).

### ISA02-002 — Register-Field Routing
Ekstraksi `[19:15]` (`rs1`), `[24:20]` (`rs2`), `[11:7]` (`rd`) -> dirutekan oleh 3-input MUX sementara word 32-bit asli tetap tak berubah.

### ISA02-003 — Immediate Source Selection Preview
Satu pola 12-bit (`0xFFD` = `1111_1111_1101_2`) menghasilkan dua kandidat: zero-extended (`0x00000FFD`) vs sign-extended (`0xFFFFFFFD`); MUX memilih berdasarkan kebutuhan instruksi (keputusan kontrol, bukan bit tambahan di memori).

## 2.7 Integrated Mini Project: Instruction Field Router
```text
rs1_i[4:0] ----+
rs2_i[4:0] ----+--> [ 3:1 MUX ] --selected_idx_o[4:0]--> [ 5-to-32 Decoder ] --> onehot_o[31:0]
rd_i[4:0]  ----+         ^                                        ^
sel_i[1:0] --------------+--- (sel=11 -> illegal_sel_o=1, en=0) --+
```
- RTL: `rtl/edurv32_instruction_field_router.sv`
- Oracle & defect campaign (swapped field + decoder alias + illegal selector): `model/ch02_models.py`
- ADR: `ADR-CH02-001` di `../requirements/ADR_LOG.md`.
