# Bab 1 — Bits Become Hardware (`PR-D1.01`)

**Peserta**: PR-01 — Muhammad Fahmi
**Acuan Buku**: Bab 1, halaman tercetak 31–54 (PDF 63–86)
**Status**: Seluruh model Python, exercise tracks, Bitfield Inspector & PASS–FAIL–PASS siap dieksekusi; simulasi `iverilog`/`gtkwave` tercatat `OPEN/NOT RUN`.

---

## 1.1 Notice & Predict: Tegangan Menjadi Bit & Noise Margin
Ambang penerima: $V_{IL} = 0.8\text{ V}$, $V_{IH} = 2.0\text{ V}$.
| Tegangan Masukan | Klasifikasi Kontrak | Alasan |
| --- | --- | --- |
| 0.1 V | **Guaranteed 0** | $\le 0.8\text{ V}$ |
| 0.7 V | **Guaranteed 0** | $\le 0.8\text{ V}$ |
| **1.4 V** | **Not Guaranteed** | Berada di daerah terlarang $0.8\text{ V} < V < 2.0\text{ V}$ |
| 2.0 V | **Guaranteed 1** | $\ge 2.0\text{ V}$ |
| 3.2 V | **Guaranteed 1** | $\ge 2.0\text{ V}$ |

Static Noise Margin (Tabel 1.1):
- $NML = V_{IL,\max} - V_{OL,\max} = 0.8 - 0.4 = 0.4\text{ V}$
- $NMH = V_{OH,\min} - V_{IH,\min} = 2.4 - 2.0 = 0.4\text{ V}$

## 1.2 Word, Hex, Signed & Unsigned
- Pengelompokan: Bit (1), Nibble (4), Byte (8), Halfword (16), Word (32).
- `10110010_2` = `128 + 32 + 16 + 2 = 178` (`0xB2`, signed 8-bit = `-78`).
- `1101 0010 0000 1111 1010 0101 0110 1001_2 = 0xD20FA569`.
- Rentang $n$-bit: Unsigned $0 \le U \le 2^n - 1$; Two's complement $-2^{n-1} \le S \le 2^{n-1} - 1$.
- Pola `1110_2` = `14` (unsigned) atau `-2` (signed 4-bit). Wraparound `(15+1) mod 16 = 0`.
- **Aturan Review**: selalu sebutkan *width*, *radix*, dan *signedness*.

## 1.3 Boolean Operations & `execute_allowed`
Signature gerbang: **AND** = kualifikasi, **OR** = kombinasi penyebab, **XOR** = deteksi perbedaan, **NOT** = inversi polaritas.

Kebutuhan: `execute_allowed = e & (~r) & (~i)` (`e`=enabled, `r`=reset active, `i`=illegal instruction).
| `e` | `r` | `i` | `execute_allowed` |
| :-: | :-: | :-: | :-: |
| 0 | 0 | 0 | 0 |
| 0 | 0 | 1 | 0 |
| 0 | 1 | 0 | 0 |
| 0 | 1 | 1 | 0 |
| **1** | **0** | **0** | **1** |
| 1 | 0 | 1 | 0 |
| 1 | 1 | 0 | 0 |
| 1 | 1 | 1 | 0 |

## 1.4 Propagation Delay Reasoning
Model jalur 2 level (Gambar 1.6): Inverter `40 ps` + AND `70 ps` -> $t_{\text{path,max}} = 40 + 70 = 110\text{ ps}$.
Kebenaran Boolean dan kebenaran timing adalah dua kewajiban terpisah; ini masih model penjumlahan sederhana (bukan STA fisik dengan slew/load/PVT/parasitik).

## 1.5.1 Notebook Exercise Track
- **NB01-001 (Number Representation Explorer)**:
  - Prediksi 8-bit untuk `-13`: `13 = 00001101_2` -> `~13 = 11110010_2` -> `+1 = 11110011_2` = **`0xF3`** (`243` unsigned).
  - Implementasi lengkap `mask(width)`, `to_bits`, `as_unsigned`, `as_signed`, sweep 4-bit 0..15, wraparound `15+1=0` (unsigned) dan `7+1=-8` (signed 4-bit), serta injeksi defect threshold salah (`1 << width` alih-alih `1 << (width - 1)` -> gagal di semua nilai negatif `8..15`).
- **NB01-002 (Truth-Table Generator)**: fungsi enumerasi untuk AND, OR, XOR, `execute_allowed` dengan validasi lebar input ketat.

## 1.6 RTL Exercise Track
- **RTL01-001**: `rtl/edurv32_logic_unit.sv` diperluas dengan `nand_o`, `nor_o`, `xnor_o` + `tb/tb_edurv32_logic_unit.sv` (exhaustive 4 kombinasi + mutan `xor_o = a_i | b_i`).
- **RTL01-002**: `rtl/edurv32_mask_unit_32.sv` (`op_i`: `00` AND, `01` OR, `10` XOR, `11` `~a_i`) + `tb/tb_edurv32_mask_unit_32.sv` (all-zero, all-one, alternating, one-hot, PRNG deterministik).
- **RTL01-003 (Width & Signedness Review)** — lihat juga `rtl/rtl01_003_width_signedness_examples.sv`:

| Kasus | Niat | Kontrak Lebar/Signedness Aktual | Risiko | Perbaikan RTL | Uji Batas |
| --- | --- | --- | --- | --- | --- |
| 1. Implicit truncation | `logic [7:0] y = a_16;` | Hanya `a_16[7:0]` yang disimpan | Bit atas hilang diam-diam | `y = a_16[7:0];` (eksplisit) atau lebarkan `y` ke 16-bit | `a_16 = 16'h0105` |
| 2. Unintended extension | `logic [31:0] w = b_8;` (b_8 negatif) | Zero-extension karena `b_8` unsigned | `-1` (`0xFF`) jadi `+255` bukan `0xFFFFFFFF` | `w = {{24{b_8[7]}}, b_8};` | `b_8 = 8'hFF` |
| 3. Mixed signed/unsigned | `($signed(a) < b)` | Dalam SV, satu operand unsigned membuat seluruh ekspresi **unsigned**! | `(-1 < 1)` bernilai **0 (false)** | `($signed(a) < $signed(b))` | `a=32'hFFFF_FFFF, b=32'd1` |
| 4. Unsized constant | `y = a + 1;` | Literal `1` bertipe integer 32-bit signed | Lebar antara membengkak ke 32-bit & warning lint | `y = a + 8'd1;` | `a = 8'hFF` |
| 5. Narrow destination | `logic [7:0] y; y = a8 + b8;` | Carry bit ke-8 terbuang | Wraparound tak terdeteksi bila carry dibutuhkan | `logic [8:0] sum9 = {1'b0, a8} + {1'b0, b8};` | `a8=8'hFF, b8=8'h01` |

## 1.6.1 ISA Exercise Track
### ISA01-001 — Ekspansi 32-bit Machine Words
- `0x003100B3` = `0000 0000 0011 0001 0000 0000 1011 0011_2`
- `0xFFF28293` = `1111 1111 1111 0010 1000 0010 1001 0011_2`
- `0x00000013` = `0000 0000 0000 0000 0000 0000 0001 0011_2`

### ISA01-002 — Masks & Fields (Verifikasi Rekonstruksi Eksak)
| Word | `[31:25]` | `[24:20]` | `[19:15]` | `[14:12]` | `[11:7]` | `[6:0]` | Rekonstruksi |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `0x003100B3` | `0x00` | `0x03` | `0x02` | `0x0` | `0x01` | `0x33` | `0x003100B3` ✓ |
| `0xFFF28293` | `0x7F` | `0x1F` | `0x05` | `0x0` | `0x05` | `0x13` | `0xFFF28293` ✓ |
| `0x00000013` | `0x00` | `0x00` | `0x00` | `0x0` | `0x00` | `0x13` | `0x00000013` ✓ |

### ISA01-003 — Sign Extension Preview (`1111 1111 1101_2`)
- Unsigned 12-bit: **`4093`** (`0xFFD`)
- Signed 12-bit two's complement: **`-3`**
- Sign-extended ke 32-bit: **`0xFFFFFFFD`** (`-3` signed, `4294967293` unsigned).
- Alasan matematis: $-2^{31} + \sum_{k=11}^{30} 2^k = -2^{11}$, sehingga menyalin sign bit ke seluruh bit baru melestarikan nilai numerik two's complement.

## 1.7 Integrated Mini Project: Bitfield Inspector
- Notebook/Python: `model/ch01_models.py` (normalisasi hex, biner 32-bit, unsigned, signed, slice dinamis, rekonstruksi, 100+ pasangan PRNG seed `20260101`, mutan mask-width 16-bit vs 32-bit PASS–FAIL–PASS).
- RTL: `rtl/edurv32_bitfield_mask.sv` + `tb/tb_edurv32_bitfield_mask.sv`.
- ADR: `ADR-CH01-001` di `../requirements/ADR_LOG.md`.
- ISA: ekstraksi low 7 bits `[6:0]` (mask `0x0000007F`).

## Batas Bukti Bab 1
Bukti Python Bab 1 **tidak** membuktikan STA/timing closure, daya, ketahanan listrik transistor, behavior FPGA, maupun integrasi core.
