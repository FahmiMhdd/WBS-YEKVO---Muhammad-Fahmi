# Architecture Decision Records (ADR) — Bab 0–6 (PR-01 Muhammad Fahmi)

## ADR-CH01-001: Representasi Internal Bitfield Inspector
- **Decision**: Gunakan Python `int` yang dimasking eksplisit `(1 << width) - 1`, dilengkapi helper format `str` biner/hex hanya untuk tampilan.
- **Requirement**: Presisi lebar 32-bit, pemetaan unsigned/signed bebas ambiguitas, ekstraksi slice & rekonstruksi word deterministik.
- **Alternatives**: (1) `int` + explicit mask, (2) string biner 32 karakter, (3) list 32 integer 0/1.
- **Evidence**: Operasi bitwise `&`, `|`, `^`, `>>`, `<<` native cepat, bebas off-by-one indeks string, mudah diuji dan diekspor ke CSV/JSON.
- **Trade-off**: Python `int` memiliki presisi tak terbatas sehingga masking wajib dilakukan disiplin di setiap batas fungsi.
- **Revisit condition**: Jika diperlukan pemodelan bit 4-state (`0, 1, X, Z`) secara native pada model Python.

## ADR-CH02-001: Kebijakan Illegal Selector pada Blok Kombinasional
- **Decision**: **Force safe zero + explicit error flag (`illegal_sel_o`)** bila antarmuka menyediakan ruang flag.
- **Requirement**: Mencegah aktivasi jalur/enable liar sekaligus menampakkan defect upstream.
- **Alternatives**: (1) Force zero diam-diam, (2) Pilih sumber default aman, (3) Force zero + error flag.
- **Evidence**: Menjaga determinisme seperti opsi (1) namun mempertahankan visibilitas debug saat uji integrasi.
- **Trade-off**: Menambah 1 port keluaran dan logika/verifikasi ekstra.
- **Revisit condition**: Jika blok wajib minimal pin/area atau berada pada subsistem berstandar bus eksternal tertentu.

## ADR-CH03-001: Baseline Desain Sekuensial EduRV-32
- **Decision**: Positive-edge `posedge clk_i`, nonblocking `<=` untuk state, synchronous active-high `reset_i` untuk kontrol state, clock enable (bukan generated clock), Moore output untuk FSM kontrol, recovery deterministik ke `IDLE` dari illegal state, two-flop `edurv32_sync2` khusus slow persistent single-bit level.
- **Requirement**: Portabilitas RTL lintas simulator/FPGA dan konsistensi semantik temporal.
- **Alternatives**: Async active-low reset, Mealy output, one-hot encoding manual.
- **Evidence**: Selaras Tabel 3.11 buku acuan.
- **Trade-off**: Synchronous reset memerlukan clock aktif untuk mereset; Moore output bisa menambah 1 siklus latensi dibanding Mealy.
- **Revisit condition**: Jika integrasi target FPGA/ASIC atau kebutuhan latensi/safety/DFT menetapkan kebijakan reset atau FSM lain.

## ADR-CH04-001: Baseline Adder & Kontrak ALU
- **Decision**: Pertahankan `edurv32_alu` 32-bit kombinasional dengan inferred 33-bit add/sub operator (model ajar ripple-carry di RTL4-002 terpisah), shift amount `b_i[4:0]`, carry & overflow independen, SLT/SLTU terpisah, illegal control `4'hA..4'hF -> result=0, illegal=1`.
- **Requirement**: Fungsionalitas lengkap RV32I integer dengan status verifikasi transparan.
- **Alternatives**: Explicit ripple-carry untuk top ALU; fast adder (CLA/Kogge-Stone).
- **Evidence**: Selaras Tabel 4.12 & 4.17; kompleksitas CLA tidak perlu sebelum ada bukti STA/PPA.
- **Trade-off**: Jalur timing fisik bergantung pada optimasi sintesis.
- **Revisit condition**: Saat hasil sintesis/STA/PPA menunjukkan baseline tidak memenuhi target periode clock.

## ADR-RF-001: Strategi Reset Register File
- **Decision**: Biarkan `x1..x31` **tanpa functional reset**; implementasikan `x0 == 0` secara struktural pada batas read/write.
- **Requirement**: RV32I hanya mewajibkan `x0` bernilai 0; tidak ada syarat reset `x1..x31` pada Bab 5.
- **Alternatives**: Reset semua 32 register menjadi 0 vs tanpa reset untuk `x1..x31`.
- **Evidence**: Menghindari asumsi startup tak berdasar dan menghemat routing reset / mendukung inferensi memori kelak.
- **Trade-off**: Testbench wajib menginisialisasi register nonzero sebelum dibaca; nilai uninitialized pada simulasi muncul sebagai `X`/`None`.
- **Revisit condition**: Jika arsitektur safety/security/boot kemudian mewajibkan inisialisasi deterministik.

## ADR-RF-002: Semantik Collision Read/Write Same-Address
- **Decision**: **OLD value sebelum active edge, NEW value sesudah active edge** tanpa jalur write-through bypass tambahan.
- **Requirement**: Semantik eksplisit saat `we_i=1` dan `waddr_i == raddr*_i` (nonzero).
- **Alternatives**: Write-through bypass, hold old satu siklus penuh, atau current-state observation di sekitar rising edge.
- **Evidence**: Alami mengikuti combinational read + synchronous rising-edge write; sederhana dan cocok untuk baseline single-cycle.
- **Trade-off**: Target macro SRAM/FPGA di masa depan wajib diverifikasi kesetaraannya.
- **Revisit condition**: Jika pipeline, FPGA BRAM, atau ASIC macro tidak dapat mempertahankan perilaku ini.

## ADR-CH06-001: Baseline Instruction Decode
- **Decision**: Pisahkan menjadi 3 modul (`edurv32_instruction_fields`, `edurv32_imm_gen`, `edurv32_alu_decode`), pertahankan kode ALU frozen Bab 4, cakupan decoder terbatas pada `OP` & `OP-IMM` (non-arithmetic opcode menghasilkan `valid=0, illegal=0`), tanpa writeback/operand-mux pada Bab 6.
- **Requirement**: Modularitas verifikasi, keterlacakan HDS-DEC-001..015, tidak mengubah antarmuka Bab 4 & 5.
- **Alternatives**: Satu decoder monolitik untuk seluruh RV32I.
- **Evidence**: Memudahkan isolasi bug (field vs immediate vs funct7 decode) dan mencegah premature readiness.
- **Trade-off**: Beberapa sinyal metadata (`rd`, `operand_b_is_imm`, `imm`) belum terhubung ke datapath penuh hingga Bab 8–9.
- **Revisit condition**: Pada Bab 8–9 saat Control Unit & Single-Cycle Datapath mengintegrasikan seluruh instruksi.
