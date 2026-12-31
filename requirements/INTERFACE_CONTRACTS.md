# Interface Contracts — EduRV-32 (Bab 0–6, PR-01 Muhammad Fahmi)

Dokumen ini membekukan kontrak antarmuka seluruh blok Hari 01. Perubahan pada antarmuka yang telah berstatus **FROZEN** wajib mengikuti prosedur `CHANGE_CONTROL.md`.

---

## 1. Bab 0 — `and_gate` (`CH00/rtl/and_gate.sv`)
- Status: **BASELINE** (smoke-test toolchain & PASS–FAIL–PASS)

| Sinyal | Lebar | Arah | Makna |
| --- | ---: | --- | --- |
| `a_i` | 1 | input | Operand Boolean A |
| `b_i` | 1 | input | Operand Boolean B |
| `y_o` | 1 | output | `a_i & b_i` |

---

## 2. Bab 1 — Logic & Bitfield Blocks
### 2.1 `edurv32_logic_unit` (`CH01/rtl/edurv32_logic_unit.sv`) — RTL01-001
| Sinyal | Lebar | Arah | Makna |
| --- | ---: | --- | --- |
| `a_i`, `b_i` | 1 | input | Operand 1-bit |
| `and_o` | 1 | output | `a_i & b_i` |
| `or_o` | 1 | output | `a_i \| b_i` |
| `xor_o` | 1 | output | `a_i ^ b_i` |
| `not_a_o` | 1 | output | `~a_i` |
| `nand_o` | 1 | output | `~(a_i & b_i)` |
| `nor_o` | 1 | output | `~(a_i \| b_i)` |
| `xnor_o` | 1 | output | `~(a_i ^ b_i)` |

### 2.2 `edurv32_mask_unit_32` (`CH01/rtl/edurv32_mask_unit_32.sv`) — RTL01-002
| Sinyal | Lebar | Arah | Makna |
| --- | ---: | --- | --- |
| `a_i`, `b_i` | 32 | input | Operand 32-bit |
| `op_i` | 2 | input | `00`: AND, `01`: OR, `10`: XOR, `11`: `~a_i` |
| `result_o` | 32 | output | Hasil bitwise |

### 2.3 `edurv32_bitfield_mask` (`CH01/rtl/edurv32_bitfield_mask.sv`) — Mini Project Ch01
- Parameter: `WIDTH = 32`
| Sinyal | Lebar | Arah | Makna |
| --- | ---: | --- | --- |
| `word_i` | `WIDTH` | input | Word masukan |
| `mask_i` | `WIDTH` | input | Bitmask seleksi |
| `masked_o` | `WIDTH` | output | `word_i & mask_i` |
| `nonzero_o` | 1 | output | `\|masked_o` |

---

## 3. Bab 2 — Combinational Library & Instruction Field Router
- `edurv32_mux2_32`: `d0_i[31:0], d1_i[31:0], sel_i -> y_o[31:0]`
- `edurv32_mux_param #(WIDTH, NUM_INPUTS)`: `data_i[NUM_INPUTS*WIDTH-1:0], sel_i[$clog2(NUM_INPUTS)-1:0] -> y_o[WIDTH-1:0], illegal_sel_o` (policy: safe zero + error flag)
- `edurv32_decoder #(N=5, M=32)`: `index_i[N-1:0], enable_i -> onehot_o[M-1:0]`
- `edurv32_priority_enc8`: `request_i[7:0] -> index_o[2:0], valid_o` (MSB `request_i[7]` prioritas tertinggi)
- `edurv32_compare32`: `a_i[31:0], b_i[31:0] -> eq_o, ult_o, ugt_o, slt_o, sgt_o`
- `edurv32_instruction_field_router`: `rs1_i[4:0], rs2_i[4:0], rd_i[4:0], sel_i[1:0] -> selected_idx_o[4:0], onehot_o[31:0], illegal_sel_o` (`00`: rs1, `01`: rs2, `10`: rd, `11`: illegal)

---

## 4. Bab 3 — Sequential Library & Control Sequencer
Konvensi global: **positive-edge clock (`posedge clk_i`)**, **synchronous active-high reset (`reset_i`)**, nonblocking `<=` untuk semua state.
- `edurv32_dff`: `clk_i, d_i -> q_o`
- `edurv32_reg_param #(WIDTH=32)`: `clk_i, reset_i, enable_i, d_i[WIDTH-1:0] -> q_o[WIDTH-1:0]`
- `edurv32_counter #(WIDTH=32)`: `clk_i, reset_i, enable_i -> count_o[WIDTH-1:0]`
- `edurv32_updown_counter #(WIDTH=8)`: `clk_i, reset_i, enable_i, dir_up_i -> count_o[WIDTH-1:0]` (prioritas: `reset_i > enable_i > dir_up_i`)
- `edurv32_fsm3`: `clk_i, reset_i, start_i, complete_i, ack_i -> busy_o, done_o, state_o[1:0]` (`IDLE/WORK/DONE`, Moore outputs, recovery ke `IDLE`)
- `edurv32_sync2`: `clk_i, reset_i, async_i -> sync_o` (hanya untuk slow persistent single-bit level)
- `edurv32_control_sequencer`: `clk_i, reset_i, start_i, load_complete_i, execute_complete_i -> load_enable_o, execute_enable_o, done_o, state_o[1:0]` (`IDLE=0, LOAD=1, EXECUTE=2, DONE=3`, Moore outputs)

---

## 5. Bab 4 — `edurv32_alu` (`CH04/rtl/edurv32_alu.sv`) — **FROZEN**
| Sinyal | Lebar | Arah | Makna |
| --- | ---: | --- | --- |
| `a_i` | 32 | input | Operand A |
| `b_i` | 32 | input | Operand B (`b_i[4:0]` = shift amount) |
| `operation_i` | 4 | input | `0..9` legal, `A..F` unsupported |
| `result_o` | 32 | output | Hasil operasi terpilih (atau `0` jika illegal) |
| `zero_o` | 1 | output | `result_o == 32'b0` |
| `negative_o` | 1 | output | `result_o[31]` |
| `carry_o` | 1 | output | Carry-out bit 32 untuk ADD/SUB (`1`=no borrow pada SUB); `0` lainnya |
| `overflow_o` | 1 | output | Signed two's-complement overflow untuk ADD/SUB; `0` lainnya |
| `illegal_o` | 1 | output | `1` jika `operation_i` di `4'hA..4'hF` |

Peta kode operasi frozen: `0=ADD`, `1=SUB`, `2=AND`, `3=OR`, `4=XOR`, `5=SLL`, `6=SRL`, `7=SRA`, `8=SLT`, `9=SLTU`.

---

## 6. Bab 5 — `edurv32_regfile` (`CH05/rtl/edurv32_regfile.sv`) — **FROZEN**
| Sinyal | Lebar | Arah | Makna |
| --- | ---: | --- | --- |
| `clk_i` | 1 | input | Rising-edge write clock |
| `raddr1_i` | 5 | input | Alamat baca port 1 (`0..31`) |
| `raddr2_i` | 5 | input | Alamat baca port 2 (`0..31`) |
| `rdata1_o` | 32 | output | Nilai kombinasional port 1 (`x0 -> 0`) |
| `rdata2_o` | 32 | output | Nilai kombinasional port 2 (`x0 -> 0`) |
| `we_i` | 1 | input | Write enable synchronous |
| `waddr_i` | 5 | input | Alamat tulis (`0..31`, tulis ke `x0` diabaikan) |
| `wdata_i` | 32 | input | Data tulis synchronous |

Catatan: **Sengaja tidak memiliki port reset** (`ADR-RF-001`). Collision semantics: **OLD sebelum edge, NEW sesudah edge** (`ADR-RF-002`).

---

## 7. Bab 6 — Instruction Decode Modules — **FROZEN**
### 7.1 `edurv32_instruction_fields`
- `instruction_i[31:0]` -> `opcode_o[6:0]`, `rd_o[4:0]`, `funct3_o[2:0]`, `rs1_o[4:0]`, `rs2_o[4:0]`, `funct7_o[6:0]`
### 7.2 `edurv32_imm_gen`
- `instruction_i[31:0]`, `imm_kind_i[2:0]` (`0=I, 1=S, 2=B, 3=U, 4=J, 5..7=unsupported`) -> `imm_o[31:0]`, `illegal_kind_o`
### 7.3 `edurv32_alu_decode`
- `opcode_i[6:0]`, `funct3_i[2:0]`, `funct7_i[6:0]` -> `alu_operation_o[3:0]` (frozen Bab 4), `operand_b_is_imm_o`, `valid_o`, `illegal_o`
- Cakupan hanya `OP` (`0110011`) dan `OP-IMM` (`0010011`). Opcode non-aritmatika -> `valid_o=0, illegal_o=0`.
