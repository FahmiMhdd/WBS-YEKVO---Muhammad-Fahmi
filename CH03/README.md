# Bab 3 — Sequential Logic: Giving Hardware a Memory (`PR-D1.03`)

**Peserta**: PR-01 — Muhammad Fahmi
**Acuan Buku**: Bab 3, halaman tercetak 85–115 (PDF 117–147)
**Status**: Seluruh model temporal Python, NB3-001..006, ISA3-001..004, Control Sequencer & defect injections siap; simulasi `iverilog`/`gtkwave` tercatat `OPEN/NOT RUN`.

---

## 3.1 – 3.5 Konsep Inti Sekuensial
- **Notice & Predict**: Positive-edge D-FF mengabaikan perubahan `d_i` di antara rising edge; output `q_o` hanya berubah setelah rising edge (*piecewise constancy with controlled replacement*).
- **Latch vs Flip-Flop**: Latch = level-sensitive (transparan saat enable aktif); FF = edge-triggered (default EduRV-32).
- **Nonblocking `<=`**: Wajib dipakai pada `always_ff` untuk mencegah race/ketergantungan urutan antar register paralel.
- **Reset Policy (`ADR-CH03-001`)**: Kontrol state menggunakan *synchronous active-high reset*; datapath besar yang dijamin overwrite-before-use tidak wajib reset.
- **Timing Contract**:
  - Setup: $T_{\text{clk}} \ge t_{cq,\max} + t_{\text{comb},\max} + t_{\text{setup}} + t_{\text{uncertainty}}$
  - Hold: $t_{cq,\min} + t_{\text{comb},\min} \ge t_{\text{hold}} + t_{\text{skew,hold}}$
  - **Zero-delay simulation TIDAK memiliki otoritas STA.**
- **Metastability & CDC/RDC**: `edurv32_sync2` (two-flop synchronizer) **hanya sah untuk slow persistent single-bit level** — bukan untuk single-cycle pulse, multi-bit bus, atau stream data. Simulasi RTL tidak mereproduksi trajektori analog metastabilitas.

## 3.6.2 Notebook Exercise Track (`NB3-001` – `NB3-006`)
- **NB3-001**: Model edge sampling ideal + refleksi asumsi setup/hold & metastabilitas.
- **NB3-002**: Model register enable (capture vs hold) diverifikasi terhadap urutan input deterministik.
- **NB3-003**: Sweep counter width **2 sampai 8** (reset, periode modulo penuh, wrap max→0, disable di sekitar batas, reset di dekat batas).
- **NB3-004**: Trace FSM 3-state (`IDLE/WORK/DONE`) termasuk delayed events, repeated inputs, dan illegal-state recovery.
- **NB3-005 (Timing Budget — *Educational Arithmetic, bukan silicon STA*)**:
  - $t_{cq,\max} = 120\text{ ps}$, $t_{\text{comb},\max} = 1800\text{ ps}$, $t_{\text{setup}} = 90\text{ ps}$, $t_{\text{uncertainty}} = 150\text{ ps}$
  - $T_{\text{clk},\min} = 120 + 1800 + 90 + 150 = \mathbf{2160\text{ ps}}$ (`2.16 ns`)
  - $f_{\max,\text{ideal}} \approx \mathbf{462.96\text{ MHz}}$ (murni aritmatika edukasi!).
- **NB3-006**: Eksplorasi kualitatif $MTBF \propto \exp(T_{\text{resolve}}/\tau)/(f_{\text{clk}} f_{\text{data}})$ memakai konstanta ternormalisasi (tanpa mengarang parameter teknologi silikon).

## 3.7 RTL Exercise Track (`RTL3-001` – `RTL3-006`)
- `RTL3-001`: `rtl/edurv32_dff.sv`
- `RTL3-002`: `rtl/edurv32_reg_param.sv`
- `RTL3-003`: `rtl/edurv32_counter.sv`
- `RTL3-004`: `rtl/edurv32_updown_counter.sv` (prioritas: **`reset_i > enable_i > dir_up_i`**)
- `RTL3-005`: `rtl/edurv32_fsm3.sv` (3-process Moore FSM + recovery ke `IDLE` dari illegal encoding `2'b11`)
- `RTL3-006`: `rtl/edurv32_sync2.sv` (two-flop synchronizer + catatan batas fisik)
- Testbench + temporal assertions: `tb/tb_edurv32_sequential.sv`

## 3.7.1 ISA Exercise Track (`ISA3-001` – `ISA3-004`)
### ISA3-001 — Program Counter State Trace
| Cycle | PC before edge | Event | PC after edge |
| --- | --- | --- | --- |
| 0 | `0x00000000` | reset active | `0x00000000` |
| 1 | `0x00000000` | normal advance | `0x00000004` |
| 2 | `0x00000004` | normal advance | `0x00000008` |
| 3 | `0x00000008` | branch selected | `0x00000020` |

### ISA3-002 — Register Persistence
Satu register konseptual (`x5`) diuji melintasi: (a) no write -> tetap `OLD`, (b) tulis ke register lain (`x12`) -> `x5` tetap `OLD`, (c) tulis ke `x5=NEW` -> berubah setelah active edge, (d) baca berikutnya -> `NEW`. Rangkaian kombinasional murni tidak bisa melakukan ini karena tidak menyimpan histori lintas siklus.

### ISA3-003 — Retirement Counter
Increment hanya saat instruksi valid benar-benar *retire/commit* (bukan saat stall/flush/reset); hold saat tidak ada retirement; wraparound modulo $2^W$ (pada RV32I `minstret` adalah 64-bit arsitektural, sehingga lebar counter wajib ditentukan oleh spesifikasi, bukan kebetulan kode).

### ISA3-004 — State Inventory Classification
| Struktur | Klasifikasi | Pemilik / Catatan |
| --- | --- | --- |
| PC | **Architectural state** | Terlihat software; menentukan alamat instruksi |
| General-purpose register file (`x1..x31`) | **Architectural state** | `x0` invariant bernilai 0 |
| CSR | **Architectural state** | Terkait trap/status/counter (deferred ke Bab lanjutan) |
| Pipeline register | **Microarchitectural state** | Tidak terlihat langsung oleh ISA |
| Memory request FSM | **Interface / microarchitectural state** | Mengatur urutan handshake memori |
| Interrupt pending bit | **Architectural / interface state** | Menyimpan event tertunda hingga ditangani |
| Decoder combinational output | **Bukan state** (combinational) | Dihitung ulang dari instruksi saat ini |

## 3.7.2 Integrated Mini Project: Verified Control Sequencer
```text
        start_i=1              load_complete_i=1         execute_complete_i=1
[IDLE] -----------> [LOAD] ---------------------> [EXECUTE] ------------------> [DONE]
  ^   \                                                                            |
  |    +-- start_i=0 (hold)      (hold if 0)              (hold if 0)              | (auto)
  +--------------------------------------------------------------------------------+
  (illegal state -> recovery to IDLE; synchronous reset_i from any state -> IDLE)
```
- **Output Style**: **Moore** (`load_enable_o = (state==LOAD)`, `execute_enable_o = (state==EXECUTE)`, `done_o = (state==DONE)`).
- **Alasan**: Bebas glitch kombinasional langsung dari input ke output enable & lebih mudah di-time; biaya 1 siklus transisi dapat diterima untuk kontrol sekuensial baseline.
- RTL: `rtl/edurv32_control_sequencer.sv`
- Oracle, 10 skenario cakupan wajib & 3 mutan (missing transition, reversed output, wrong active edge): `model/ch03_models.py`.
