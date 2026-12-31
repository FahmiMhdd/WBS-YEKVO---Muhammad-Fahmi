# Gate Hari 1 Summary & Limited Claims — PR-01 Muhammad Fahmi

## Kriteria Gate Hari 1 (WBS Halaman 2)
> "Dapat menurunkan komponen dari spesifikasi dan menunjukkan machine word mengaktifkan operasi ALU yang benar. Semua block memiliki oracle dan tes yang dapat mendeteksi defect."

| Komponen Gate Hari 1 | Bukti Python (Lokal) | Bukti SV Sim/Lint/Synth | Status |
| --- | --- | --- | --- |
| Semua blok diturunkan dari kontrak/HDS | `requirements/INTERFACE_CONTRACTS.md`, `HDS_CH00_CH06.md` | — | **PASS** |
| Setiap blok punya oracle independen | `CH00..CH06/model/*.py` | — | **PASS** |
| Defect injection / PASS–FAIL–PASS | AND->OR (Ch0), Logic/Mask/BF (Ch1), Dec/Prio/Router (Ch2), Seq (Ch3), 8/8 ALU (Ch4), 6/6 RF (Ch5), 9/9 Decode (Ch06) | `OPEN/NOT RUN` | **PASS (Python)** |
| Machine word mengaktifkan operasi ALU benar | `0x00C283B3` -> `rs1=x5(7), rs2=x12(11), op=ADD -> 18`; `0x40C283B3 -> SUB -> 0xFFFFFFFC` | `OPEN/NOT RUN` | **PASS (Python)** |

## Evaluasi Rubrik Mandiri (100 Poin — *Self-Assessment*)
| Kriteria Rubrik WBS | Bobot | Status Bukti PR-01 | Catatan Jujur |
| --- | ---: | --- | --- |
| Pemahaman konsep / BIBC | 20 | Lengkap (`CH00..CH06/README.md`) | Siap untuk tinjauan langsung |
| Architecture dan RTL | 20 | Lengkap (seluruh `.sv` & frozen interfaces) | Menunggu compile/lint/synth EDA lokal |
| Independent models | 15 | Lengkap (semua model Python independen) | Dieksekusi & terverifikasi nyata |
| Diagnosis dan repair | 20 | Lengkap (root-cause record & 25+ mutan terdeteksi) | Semua PASS–FAIL–PASS |
| Verification dan evidence | 15 | Parsial | Manifest SHA-256 & CSV Python **PASS**; log SV/waveform `OPEN/NOT RUN` |
| Demonstrasi individual (tanpa AI) | 10 | Disiapkan di `DEMONSTRATION_NOTES.md` | Dievaluasi saat review tatap muka |

## Pernyataan Klaim Terbatas (No False Readiness)
Portofolio ini **belum** mengklaim simulasi RTL SystemVerilog lulus pada `iverilog`/`verilator`, **belum** mengklaim sintesis/STA/timing closure, **belum** mengklaim validasi FPGA (`P1`), dan **tidak** mengklaim RV32IMAC, privileged mode, ASIC, DFT, atau GDSII.
