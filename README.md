# PR-01 — Muhammad Fahmi | EduRV-32 Processor Design Portfolio (Hari 01: Bab 0–6)

Portofolio mandiri **Muhammad Fahmi (PR-01)** berdasarkan:
- **Penugasan**: `YEKVO_WBS_Processor_Design_CH00_CH18_4_Hari.pdf` (WBS 4 Hari, R1)
- **Buku Acuan**: Kuntjoro Pinardi, Ferdi Surya Prayoga, Azita Nadiya Noorazlina, *AI-Assisted RISC-V Processor Engineering, Part I* (2026) — **Bab 0–6 (halaman tercetak 1–222 / PDF 33–254)**

## Lingkup & Batas Klaim (No False Readiness)
- **Dikerjakan saat ini**: **Hari 01 (Bab 0–6)** — `PR-D1.00` hingga `PR-D1.06`.
- **Belum dikerjakan**: **Hari 02–04 (Bab 7–18)** — tercatat `OPEN/NOT RUN`.
- **Baseline ISA**: EduRV-32, 37 instruksi RV32I executable pada cakupan Bab 0–18 (`FENCE`, `ECALL`, `EBREAK` deferred). Tidak mengklaim RV32IMAC, privileged architecture, RF, ASIC, DFT, GDSII, atau silicon readiness.
- **Status Toolchain Lokal** (diverifikasi langsung):
  - `Git`: `2.56.1.windows.2` ✅
  - `Python`: `3.13.0` (`C:\Users\acer\AppData\Local\Programs\Python\Python313\python.exe`) ✅
  - `iverilog` / `vvp`: **Belum terpasang** -> simulasi SystemVerilog `OPEN/NOT RUN`
  - `verilator`: **Belum terpasang** -> lint/simulasi Verilator `OPEN/NOT RUN`
  - `yosys`: **Belum terpasang** -> sintesis RTL `OPEN/NOT RUN`
  - `gtkwave`: **Belum terpasang** -> waveform visual `OPEN/NOT RUN`
  - `riscv-gnu-toolchain`: **Belum terpasang** -> cross-check assembler/disassembler `OPEN/NOT RUN`
  - `pytest` / `jupyter`: **Belum terpasang** -> seluruh model & verifikasi Python dijalankan dengan Python stdlib `unittest` + file `.ipynb` valid siap dibuka di Jupyter/Colab.

## Struktur Direktori (Sesuai Aturan Pengumpulan WBS Hal. 7)
```text
PR-01/
├── README.md                                  # Panduan setup & reproduksi
├── LAPORAN_HARI_01_PR-01_MUHAMMAD_FAHMI.md    # Laporan lengkap Hari 01 (Bab 0–6)
├── run_all_python_verification.py             # Runner otomatis seluruh model, uji & PASS-FAIL-PASS + manifest
├── run_all_sv_when_toolchain_ready.sh         # Skrip Linux/WSL untuk menjalankan iverilog/vvp/verilator/yosys
├── CH00/ ... CH06/                            # Artefak per bab (README, rtl, tb, model, notebooks, ai_review, confidence check)
├── requirements/                              # Kontrak interface, HDS, ADR, change control, RTM, progress baseline
├── evidence/                                  # Versi tool, log PASS/FAIL/PASS, CSV vektor, manifest SHA-256
└── final/                                     # Gate Hari 1, OPEN/NOT RUN ledger, catatan demonstrasi, release evidence
```

## Perintah Reproduksi

### 1. Verifikasi Python (Dapat Dijalankan Sekarang di Windows)
```powershell
cd e:\MAGANGHUB\PR-01
& "C:\Users\acer\AppData\Local\Programs\Python\Python313\python.exe" run_all_python_verification.py
```

### 2. Simulasi SystemVerilog & Sintesis (Setelah Toolchain Terpasang di WSL/Ubuntu/Colab)
Instalasi baseline Ubuntu/Debian (Bab 0.4.1):
```bash
sudo apt update
sudo apt install -y git make python3 python3-pip iverilog gtkwave yosys verilator
python3 -m pip install --user pytest
```
Jalankan skrip:
```bash
cd PR-01
bash run_all_sv_when_toolchain_ready.sh
```
