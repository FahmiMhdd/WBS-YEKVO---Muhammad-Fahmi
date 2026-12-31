# Bab 0 — Before We Build a Processor (`PR-D1.00`)

**Peserta**: PR-01 — Muhammad Fahmi
**Acuan Buku**: *AI-Assisted RISC-V Processor Engineering, Part I* (2026), Bab 0, halaman tercetak 1–30 (PDF 33–62)
**Status**: Model & PASS–FAIL–PASS Python **PASS**; Simulasi `iverilog`/`vvp` **OPEN/NOT RUN** (toolchain belum terpasang di host lokal).

---

## Ringkasan Sub-bab (0.1 – 0.11)

### 0.1 Why This Book Is Built, Not Read
Rantai rekayasa utama buku (governing thread):
`Requirement → Architecture → HDS → Executable Model → RTL → Verification → Implementation → Release Evidence`
Kriteria diterima bukan sekadar membaca, melainkan: **reproduksi perilaku → jelaskan kontrak → aktifkan kegagalan representatif → temukan akar masalah → perbaiki → tampilkan bukti**.

#### 0.1.1 The End Goal: Engineering a Release, Not Drawing a CPU
EduRV-32 tumbuh bertahap dari kebutuhan produk → requirement → arsitektur sistem/IC/subsistem → HDS → model independen → RTL + verifikasi → assertion/formal/coverage → firmware/SoC → FPGA → sintesis/STA/DFT/physical → release package. *Architecture is not RTL*: jangan langsung melompat ke kode atau memulai dari blok ALU tanpa requirement hulu.

#### 0.1.2 Build Intuition Before Concept (BIBC) — 10 Langkah
1. **Notice** — amati pola/waveform/kegagalan
2. **Predict** — nyatakan prediksi sebelum jawaban/eksekusi
3. **Observe** — jalankan eksperimen dan bandingkan
4. **Signature** — identifikasi bukti pembeda mekanisme
5. **Intuition** — jelaskan mengapa signature muncul
6. **Formalize** — nyatakan sebagai persamaan/tabel/transisi/aturan
7. **Implement** — terjemahkan ke RTL/software/skrip
8. **Verify** — bandingkan terhadap oracle independen & properti
9. **Decision** — pilih opsi berbasis bukti & trade-off
10. **Reflection** — catat miskonsepsi, keterbatasan, dan revisit condition

### 0.2 Engineering Learning Performance Standard (ELPS)
Setiap bab diakhiri *Engineering Confidence Check* berisi pernyataan teramati *"I can..."* yang dapat diuji dalam review langsung.

#### 0.2.1 Four Kinds of Truth
| Jenis Kebenaran | Contoh | Batas Otoritas |
| --- | --- | --- |
| **Normative truth** | RISC-V ISA Spec v20260120, IEEE Std 1800-2023 | Otoritas tertinggi untuk perilaku standar |
| **Project truth** | Arsitektur EduRV-32, HDS, address map, reset policy | Keputusan internal; tak boleh menyalahi normative truth |
| **Executable truth** | Reference model Python independen | Tidak boleh menyalin algoritma RTL |
| **Implementation evidence** | Log simulasi, lint, formal, sintesis, FPGA, STA | Hanya berlaku untuk konfigurasi & asumsi yang diuji |

#### 0.2.2 AI Is an Assistant, Not the Design Authority
AI membantu menjelaskan, drafting, membuat sketsa, mencari sudut uji, dan merangkum bukti — tetapi **bukan** pemilik requirement, interface freeze, expected behavior, waiver, atau sign-off. Terapkan **10-step Bounded AI Loop**; jangan pernah meminta AI yang sama menulis RTL sekaligus satu-satunya oracle "independen".

### 0.3 From AI Assistance to an Engineering Knowledge Base
Metadata objek rekayasa untuk RAG: `product, subsystem, block, document_type, requirement_id, interface, design_stage, status, version, owner, source_class, evidence_status`.

#### 0.3.1 The Evidence Ladder (V0–V8)
- **V0**: Requirement & interface review
- **V1**: Independent reference model
- **V2**: Compile & lint clean
- **V3**: Directed self-checking tests
- **V4**: Random/model comparison
- **V5**: Assertions/formal checks
- **V6**: Coverage review
- **V7**: Synthesis/timing review
- **V8**: FPGA/integration validation

#### 0.3.2 No False Readiness
Gunakan bahasa kesiapan presisi: *Compiles ≠ Simulation pass ≠ Formally proven ≠ Synthesizable ≠ FPGA validated ≠ ASIC timing clean ≠ Tape-out ready*. Kesimpulan **tidak boleh lebih luas** daripada bukti pendukungnya.

### 0.4 The EduRV-32 Growth Model
Selalu lacak tiga hal: (1) kemampuan terwarisi yang terverifikasi, (2) kemampuan baru bab saat ini, (3) keterbatasan yang masih menunggu bab berikut.
- **0.4.1 Toolchain**: Git, Python 3, pytest, Icarus Verilog, GTKWave, Yosys (awal); SymbiYosys, Verilator, OpenROAD, RISC-V toolchain (tahap lanjut). Versi alat aktual dicatat di `../evidence/tool_versions.txt`.
- **0.4.2 Repository Structure**: Terapkan struktur portofolio WBS `PR-01/CH00..CH06`, `requirements/`, `evidence/`, `final/` dengan identitas artefak lengkap.

### 0.5 Document Hierarchy & Requirement Traceability
Hierarki Level 1 (Product) → Level 2 (System) → Level 3 (IC/Subsystem) → Level 4 (Block HDS) → Level 5 (Verification) → Level 6 (ASIC Implementation).
RTM menghubungkan klaim → HDS → model → RTL → verifikasi → bukti (lihat `../requirements/RTM_CH00_CH06.md`).

#### 0.5.2 First Experiment: One Gate, End to End
Artefak: `rtl/and_gate.sv`, `tb/and_gate_tb.sv`, `model/and_gate_model.py`.

### 0.6 PASS–FAIL–PASS: Prove That the Test Can Detect a Defect
Urutan wajib:
1. **PASS** — `y = a & b` lulus seluruh 4 kombinasi input (`00, 01, 10, 11`)
2. **Intentional FAIL** — mutan `y = a | b` **gagal** pada kombinasi pertama yang menyimpang (`a=0, b=1: actual=1, expected=0`)
3. **PASS** — perbaikan kembali ke `y = a & b` kembali lulus

- **0.6.1 Waveforms**: digunakan untuk diagnosis *setelah* self-check gagal (`self-checking failure → waveform diagnosis → root cause → repair → clean regression`).
- **0.6.2 Notebook Exercises**: pola 7 langkah (`predict → run → observe → explain → modify → rerun → record`).

### 0.7 Exercises Without a Single Correct Output & Interface Freeze
Gunakan struktur **ADR** (Requirement, Alternatives, Evidence, Selected Option, Trade-off, Revisit Condition). Patuhi 6 syarat **Interface Freeze & Change Control** (`../requirements/CHANGE_CONTROL.md`).

### 0.8 Reusable IP, FPGA vs ASIC & Ethics
IP yang reusable mencakup requirements, architecture, HDS, RTL, TB, model, assertions, coverage, synthesis, fpga, evidence, decisions, release — bukan hanya 1 file `.sv`. Validasi FPGA ≠ sign-off ASIC (tidak membuktikan Fmax ASIC, power, standard-cell timing, ESD, IR-drop, DFT/scan, DRC/LVS, yield).

### 0.9 Chapter-by-Chapter Roadmap & Mini-Project (0.9.1)
Lingkup WBS 4 Hari berhenti di **Bab 18** (bukan Bab 35).
**Checklist Mini-Project 0.9.1**:
1. Baseline environment & versi alat -> `../evidence/tool_versions.txt` (Git 2.56.1, Python 3.13.0; EDA tools dicatat sebagai `OPEN/NOT RUN`).
2. Eksperimen AND-gate PASS–FAIL–PASS -> `model/and_gate_model.py` (dieksekusi lokal) + `rtl/and_gate.sv` & `tb/and_gate_tb.sv` (siap dijalankan di `iverilog`).
3. Dokumentasi: `../README.md`, `../evidence/ch00/`, `CH00_engineering_notebook_entry.md`, `ai_review/CH00_ai_review.md`, daftar keterbatasan environment.
4. Simulasi reproduksi bersih: dijelaskan di `CH00_engineering_notebook_entry.md`.

### 0.10 Engineering Decision: What Counts as Done? & Misconceptions (Tabel 6)
Seluruh 8 miskonsepsi Bab 0 telah dipahami dan diinternalisasi (kompilasi ≠ benar; waveform bagus ≠ verifikasi; output AI ≠ otoritas; arsitektur ≠ sekadar blok diagram; oracle ≠ salinan RTL; FPGA ≠ tape-out ready; dokumentasi tidak ditulis di akhir; lebih banyak dokumen ≠ lebih baik).

### 0.11 Bridge to Chapter 1
Menuju pertanyaan teknis pertama: *bagaimana sinyal listrik/tegangan direpresentasikan secara andal menjadi bit 0, 1, dan word 32-bit?*
