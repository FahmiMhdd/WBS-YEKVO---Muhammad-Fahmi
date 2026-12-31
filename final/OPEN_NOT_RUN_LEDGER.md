# OPEN / NOT RUN Ledger — PR-01 Muhammad Fahmi

Sesuai prinsip *No False Readiness* (Bab 0.3.2) dan aturan WBS 4 Hari ("yang belum selesai tercatat OPEN/NOT RUN"):

| ID | Item | Status | Alasan | Aksi Penutupan |
| --- | --- | --- | --- | --- |
| OPEN-01 | Kompilasi & simulasi `iverilog -g2012` + `vvp` untuk CH00–CH06 | `OPEN/NOT RUN` | `iverilog`/`vvp` belum terpasang pada host Windows | Jalankan `run_all_sv_when_toolchain_ready.sh` di WSL/Ubuntu/Colab |
| OPEN-02 | Lint & simulasi `verilator` (termasuk SVA `edurv32_regfile_sva.sv`) | `OPEN/NOT RUN` | `verilator` belum terpasang | Jalankan `verilator --lint-only -Wall --sv` setelah instalasi |
| OPEN-03 | Pemeriksaan sintesis `yosys` (no latch, struktur RTL CH04–CH06) | `OPEN/NOT RUN` | `yosys` belum terpasang | Jalankan bagian Yosys pada skrip SV |
| OPEN-04 | Waveform diagnostik VCD di `gtkwave` | `OPEN/NOT RUN` | `gtkwave` & simulator SV belum terpasang | Dump VCD dan buka kasus FAIL mutan untuk dokumentasi |
| OPEN-05 | Cross-check `riscv-gnu-toolchain` (`as` / `objdump -M no-aliases`) pada `ISA6-001..005` | `OPEN/NOT RUN` | Toolchain RISC-V belum terpasang | Jalankan perakitan & disassembly dengan `-march=rv32i` |
| OPEN-06 | Hari 02 (Bab 7–10): PC, Single-Cycle Datapath, Control Unit, Load/Store | `OPEN` | Di luar cakupan permintaan Hari 01 | Lanjutkan pada sesi Hari 02 |
| OPEN-07 | Hari 03 (Bab 11–14): Complete Single-Cycle Core, BIBC, Multi-Cycle, 5-Stage Pipeline | `OPEN` | Di luar cakupan Hari 01 | Lanjutkan pada sesi Hari 03 |
| OPEN-08 | Hari 04 (Bab 15–18): Hazards, Precise Commit, Gate **P0**, FPGA SoC Gate **P1** | `OPEN` | Di luar cakupan Hari 01; FPGA fisik juga belum tersedia | Lanjutkan Hari 04; P1 tetap `OPEN` jika board tak tersedia |
| OPEN-09 | Clean checkout peer reproduction pada mesin terpisah | `OPEN/NOT RUN` | Perlu reproduksi oleh penguji/rekan di environment bersih | Uji salin `PR-01/` dan jalankan perintah README |
