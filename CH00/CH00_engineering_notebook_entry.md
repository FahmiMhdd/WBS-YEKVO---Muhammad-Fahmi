# Engineering Notebook Entry — Bab 0 (1 Halaman)

- **Tanggal**: 2026-12-30
- **Peserta**: PR-01 — Muhammad Fahmi
- **Topik**: Baseline Rekayasa EduRV-32 & Eksperimen Gate Pertama (`PASS–FAIL–PASS`)

## Prediksi Sebelum Eksekusi
- `and_gate` bersih: keempat vektor `(0,0)->0, (0,1)->0, (1,0)->0, (1,1)->1` akan **PASS**.
- Mutan `y = a | b`: divergensi pertama akan muncul pada `(a=0, b=1)` dengan `observed=1` vs `expected=0` -> **FAIL**.
- Setelah perbaikan kembali ke `y = a & b`: regresi akan kembali **PASS**.

## Observasi & Keterbatasan Environment
- Python `3.13.0` dan Git `2.56.1.windows.2` aktif secara lokal.
- EDA open-source (`iverilog`, `vvp`, `verilator`, `yosys`, `gtkwave`, `riscv-gnu-toolchain`) **belum terpasang** di mesin Windows ini.
- Sesuai prinsip *No False Readiness* (Bab 0.3.2), bukti Python dinyatakan **PASS** berdasarkan eksekusi nyata, sedangkan kompilasi/simulasi/waveform SystemVerilog dinyatakan **OPEN/NOT RUN**.

## Prosedur Reproduksi Bersih (Clean Checkout)
1. Salin folder `PR-01/` ke direktori sementara baru.
2. Buka terminal di folder `PR-01/` (tanpa bergantung pada shell history).
3. Jalankan `python run_all_python_verification.py`.
4. Untuk simulasi SV di Linux/WSL/Colab, install baseline Ubuntu sesuai `README.md` lalu jalankan `bash run_all_sv_when_toolchain_ready.sh`.
