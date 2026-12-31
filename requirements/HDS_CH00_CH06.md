# Hardware Design Specifications (HDS) — Bab 0–6 (PR-01 Muhammad Fahmi)

## HDS-COMB (Template & Ringkasan Bab 2)
| Field | Nilai |
| --- | --- |
| Purpose | Seleksi data, one-hot decode, arbitrasi prioritas, perbandingan, dan routing field instruksi |
| Boundary | Murni kombinasional; lebar/signedness eksplisit; tanpa state |
| Illegal Behavior | Deterministic safe zero + flag `illegal_*_o` jika interface menyediakan |
| Timing Assumption | Acyclic DAG; depth dicatat sebagai kandidat critical path (bukan STA sign-off) |
| Verification | Exhaustive untuk ruang kecil, boundary signed/unsigned, invariant, defect injection PASS–FAIL–PASS |

## HDS-SEQ (Template & Ringkasan Bab 3)
| Field | Nilai |
| --- | --- |
| Purpose | Menyimpan state arsitektural/kontrol dan mengelola urutan transaksi |
| Update Event | `posedge clk_i` tunggal; nonblocking `<=` |
| Reset Contract | Synchronous active-high (`reset_i`) untuk kontrol state; `x1..x31` regfile tanpa reset |
| Recovery | Illegal FSM state wajib pulih ke `IDLE` |
| CDC/RDC | `edurv32_sync2` hanya untuk slow persistent single-bit level; bukan untuk pulse/multi-bit bus |

## HDS-ALU (Bab 4 — Ringkasan Tabel 4.9)
- Purpose: Eksekusi 10 operasi primitif RV32I 32-bit (ADD, SUB, AND, OR, XOR, SLL, SRL, SRA, SLT, SLTU).
- Shift contract: `b_i[4:0]` (0..31).
- Arithmetic width: 33-bit internal untuk mempertahankan carry-out bit 32.
- Signedness: Eksplisit hanya pada SRA, SLT, dan perhitungan signed overflow.
- Illegal control (`4'hA..4'hF`): `result_o=0, carry_o=0, overflow_o=0, illegal_o=1, zero_o=1, negative_o=0`.
- Non-goals: instruction decode, branch decision, regfile addressing, multiply/divide, FP, pipelining, ASIC timing closure.

## HDS-RF-001 s.d. HDS-RF-012 (Bab 5 — Tabel 5.4)
| ID | Requirement |
| --- | --- |
| HDS-RF-001 | 32 alamat arsitektural bernomor 0..31 |
| HDS-RF-002 | Setiap register selebar 32 bit |
| HDS-RF-003 | Baca `x0` SHALL mengembalikan `32'h0000_0000` |
| HDS-RF-004 | Tulis ke `x0` SHALL NOT mengubah nilai baca arsitektural `x0` |
| HDS-RF-005 | Dua port baca kombinasional beralamat independen |
| HDS-RF-006 | Kedua port baca dapat memilih alamat yang sama dan mengembalikan nilai yang sama |
| HDS-RF-007 | Satu port tulis synchronous rising-edge |
| HDS-RF-008 | Register nonzero hanya berubah jika `we_i == 1` pada active edge |
| HDS-RF-009 | Same-address R/W menampilkan OLD sebelum edge dan NEW sesudah edge |
| HDS-RF-010 | Tidak memiliki port functional reset |
| HDS-RF-011 | Tidak menginstansiasi vendor/foundry SRAM/RAM primitive |
| HDS-RF-012 | Alamat/kontrol unknown X/Z adalah transaksi simulasi tidak valid dan wajib dideteksi |

## HDS-DEC-001 s.d. HDS-DEC-015 (Bab 6 — Tabel 6.4)
| ID | Requirement |
| --- | --- |
| HDS-DEC-001 | Lebar instruksi masukan = 32 bit (RV32I baseline) |
| HDS-DEC-002 | `opcode = instruction[6:0]` |
| HDS-DEC-003 | `rd = instruction[11:7]` |
| HDS-DEC-004 | `funct3 = instruction[14:12]` |
| HDS-DEC-005 | `rs1 = instruction[19:15]` |
| HDS-DEC-006 | `rs2 = instruction[24:20]` |
| HDS-DEC-007 | `funct7 = instruction[31:25]` |
| HDS-DEC-008 | Rekonstruksi immediate I/S/B/U/J mengikuti peta bit normatif RV32I |
| HDS-DEC-009 | Sign extension I/S/B/J berasal dari `instruction[31]` |
| HDS-DEC-010 | Immediate B dan J selalu memiliki bit `[0] == 0` |
| HDS-DEC-011 | Decode OP (`0110011`) legal memetakan ke kode ALU frozen Bab 4 |
| HDS-DEC-012 | Decode OP-IMM (`0010011`) legal memetakan ke kode ALU frozen Bab 4 (tanpa SUBI) |
| HDS-DEC-013 | Opcode non-OP/non-OP-IMM tidak ditandai sebagai arithmetic illegal |
| HDS-DEC-014 | Kombinasi fungsi OP/OP-IMM tak didukung mengaktifkan `illegal_o = 1` |
| HDS-DEC-015 | Antarmuka frozen ALU Bab 4 dan Register File Bab 5 SHALL NOT berubah |
