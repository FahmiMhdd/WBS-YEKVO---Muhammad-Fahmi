# Bab 5 — Register File: Giving the Processor Named Places to Remember (`PR-D1.05`)

**Peserta**: PR-01 — Muhammad Fahmi
**Acuan Buku**: Bab 5, halaman tercetak 152–183 (PDF 184–215)
**Status**: **FROZEN** interface (`edurv32_regfile`); HDS-RF-001..012, ADR-RF-001 & ADR-RF-002 tercatat; model independen, NB5-001..004, ISA5-001..004, 6 mutan wajib, coverage & Verified Register-ALU Slice siap; simulasi `iverilog`/`verilator` tercatat `OPEN/NOT RUN`.

---

## 5.1 – 5.4 Kontrak Arsitektural & Keputusan Desain
- **Notice & Predict**: 2 read port (operand `rs1` & `rs2` simultan), 1 write port (maks 1 tujuan integer), 5 bit alamat ($2^5 = 32$), `x0` invariant nol (bukan sekadar inisialisasi).
- **ADR-RF-001 (No Reset pada `x1..x31`)**: `x0` selalu mengembalikan `0` secara struktural; `x1..x31` sengaja **tanpa port reset**. Model Python mempertahankan `None` untuk register belum diinisialisasi.
- **ADR-RF-002 (Same-Address R/W Collision)**: **OLD** sebelum rising edge, **NEW** sesudah rising edge (tanpa bypass write-through).
- **HDS-RF-001 s.d. HDS-RF-012**: lengkap di `../requirements/HDS_CH00_CH06.md`.

## 5.7 Defect Injection & Root-Cause Record (`x0` Mutant)
- **Observed signature**: `x0` mengembalikan `32'hDEAD_BEEF` setelah tulis ke alamat 0.
- **Expected signature**: `x0` selalu mengembalikan `32'h0000_0000`.
- **Trigger**: `we_i=1, waddr_i=0, wdata_i=32'hDEAD_BEEF`, lalu baca `raddr1_i=0`.
- **Requirement violated**: `HDS-RF-003` & `HDS-RF-004`.
- **Root cause**: `x0` diperlakukan sebagai storage biasa.
- **Repair**: blok tulis `if (we_i && waddr_i != 5'd0)` dan paksa baca alamat 0 ke `32'h0000_0000`.

Seluruh 6 mutan wajib (Tabel 5.7) diuji otomatis pada `model/regfile_model.py`:
1. Writable `x0`
2. Port 2 mengindeks `raddr1_i`
3. Mengabaikan `we_i`
4. Write index off-by-one
5. Collision semantics salah (write-through saat sebelum edge)
6. Mask kontrol unknown menjadi transaksi nol biasa (deteksi via assertion/exception).

## 5.8.1 Notebook Exercise Track (`NB5-001` – `NB5-004`)
- `NB5-001`: Model Python independen `EduRV32RegisterFileModel` seluruh 32 indeks.
- `NB5-002`: Tabel timeline collision same-address (OLD sebelum edge -> NEW sesudah edge).
- `NB5-003`: Random state scoreboard deterministik (inisialisasi seluruh `x1..x31` terlebih dahulu, 1000 siklus).
- `NB5-004`: Mutation explorer dengan urutan minimal pembeda untuk writable-`x0` dan wrong-port-address.

## 5.8.2 RTL Exercise Track (`RTL5-001` – `RTL5-005`)
- `RTL5-001`: `rtl/edurv32_regfile_1w1r.sv`
- `RTL5-002`: `rtl/edurv32_regfile_2r.sv`
- `RTL5-003`: `rtl/edurv32_regfile_x0_guard.sv`
- `RTL5-004`: `rtl/edurv32_regfile.sv` (**FROZEN**, sesuai buku halaman 161–162!) + `rtl/edurv32_regfile_sva.sv`
- `RTL5-005`: `rtl/edurv32_rf_alu_slice.sv` (menginstansiasi **frozen Ch04 ALU** tanpa perubahan!)
- Testbenches: `tb/tb_edurv32_regfile.sv`, `tb/tb_edurv32_rf_alu_slice.sv`

## 5.9 ISA Exercise Track (`ISA5-001` – `ISA5-004`)
- **ISA5-001**: Contoh pasangan 5-bit: `(x5, x12) = (00101, 01100)`, `(x0, x31) = (00000, 11111)`, `(x1, x2) = (00001, 00010)`.
- **ISA5-002**: `x0` tidak butuh logika khusus di ALU karena batas `edurv32_regfile` menjamin nilai baca `0` dan mengabaikan tulis ke `rd=x0`.
- **ISA5-003**: Manual pre-decode trace pada inisialisasi mini-project (`x1=5, x2=3, x3=0xFFFFFFFF, x4=0x80000000, x10=0x20, x11=4`).
- **ISA5-004**: Dari word 32-bit opaque, 4 informasi yang dibutuhkan Bab 5 dari decoder Bab 6: `rs1`, `rs2`, `rd`, dan `operation intent` (+ sumber immediate di Bab 8).

## 5.9.1 Integrated Mini Project: Verified Register-ALU Slice
Inisialisasi eksak sesuai buku halaman 174:
`x1 = 0x00000005`, `x2 = 0x00000003`, `x3 = 0xFFFFFFFF`, `x4 = 0x80000000`, `x10 = 0x00000020`, `x11 = 0x00000004`.
Menguji: `ADD`, `SUB`, `AND`, `OR`, `XOR`, `SLL`, `SRL`, `SRA`, `SLT`, `SLTU`, `x0` sebagai operand pada kedua port, dan kontrol ilegal `4'hF`.
