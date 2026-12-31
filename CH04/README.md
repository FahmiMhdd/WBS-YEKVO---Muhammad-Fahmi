# Bab 4 — Arithmetic Logic Unit: Where Instructions Become Computation (`PR-D1.04`)

**Peserta**: PR-01 — Muhammad Fahmi
**Acuan Buku**: Bab 4, halaman tercetak 117–151 (PDF 149–183)
**Status**: **FROZEN** interface; model Python independen, NB4-001..004, ISA4-001..004, seluruh **8 defect injection wajib** & PRNG regression siap; simulasi `iverilog`/`yosys` tercatat `OPEN/NOT RUN`.

---

## 4.1 – 4.5 Arsitektur & Peta Operasi ALU Frozen (Tabel 4.8)
- **Half Adder**: $s = a \oplus b$, $c_{\text{out}} = a \wedge b$.
- **Full Adder** (`RTL4-001`): $s_i = a_i \oplus b_i \oplus c_i$, $c_{i+1} = a_i b_i + a_i c_i + b_i c_i$.
- **Shared Add/Sub**: $b_{\text{eff}} = b \oplus \{32\{sub\}\}$, $c_0 = sub$. Melupakan `+1` pada `SUB` menghasilkan error sistematis off-by-one ($a - b - 1$).
- **Carry vs Borrow vs Overflow**:
  - `carry_o`: bit ke-32 dari penjumlahan 33-bit. Pada `SUB`: `1` = tidak borrow, `0` = terjadi unsigned borrow.
  - `overflow_o`: `ADD`: $\neg(a_{31} \oplus b_{31}) \wedge (a_{31} \oplus r_{31})$; `SUB`: $(a_{31} \oplus b_{31}) \wedge (a_{31} \oplus r_{31})$.
  - `0xFFFFFFFF + 1 = 0x00000000` -> **`carry=1, overflow=0`**.
  - `0x7FFFFFFF + 1 = 0x80000000` -> **`carry=0, overflow=1`**.
- **Peta Operasi Frozen**: `0=ADD`, `1=SUB`, `2=AND`, `3=OR`, `4=XOR`, `5=SLL`, `6=SRL`, `7=SRA`, `8=SLT`, `9=SLTU`, `A..F=illegal (result=0, carry=0, overflow=0, illegal=1, zero=1, negative=0)`.
- **Shift rule**: hanya `b_i[4:0]` (0..31).

## 4.8 Notebook Exercise Track (`NB4-001` – `NB4-004`)
- **NB4-001**: Enumerasi width-bounded arithmetic lebar 2..8 + deteksi wraparound.
- **NB4-002**: Independent Python ALU oracle (`model/alu_model.py`) seluruh 10 operasi legal + kode ilegal `A..F`.
- **NB4-003**: Ripple-carry 4-bit lengkap (256 pasangan) vs carry chain rusak -> melaporkan total mismatch, divergensi pertama, distribusi.
- **NB4-004**: Klasifikasi 4 kombinasi `(carry, overflow)` -> membuktikan tak ada satu flag yang dapat menggantikan flag lainnya.

## 4.8.1 RTL Exercise Track (`RTL4-001` – `RTL4-005`)
- `RTL4-001`: `rtl/edurv32_full_adder.sv`
- `RTL4-002`: `rtl/edurv32_ripple_adder.sv`
- `RTL4-003`: `rtl/edurv32_addsub32.sv`
- `RTL4-004`: `rtl/edurv32_shift_compare32.sv`
- `RTL4-005`: `rtl/edurv32_alu.sv` (**FROZEN** sesuai buku halaman 130–131!)
- Testbench: `tb/tb_edurv32_alu.sv`

## 4.8.2 ISA Exercise Track (`ISA4-001` – `ISA4-004`)
- **ISA4-001**: Pemetaan `ADD/ADDI -> ADD`, `SUB -> SUB`, `AND/ANDI -> AND`, `OR/ORI -> OR`, `XOR/XORI -> XOR`, `SLL/SLLI -> SLL`, `SRL/SRLI -> SRL`, `SRA/SRAI -> SRA`, `SLT/SLTI -> SLT`, `SLTU/SLTIU -> SLTU` (signedness penting di SLT/SRA).
- **ISA4-002 (`0xFFFFFFFF` vs `0x00000001`)**: `SLT = 1` (`-1 < 1`), `SLTU = 0` (`4294967295 > 1`).
- **ISA4-003 (`b = 0x12345621`)**: `b[4:0] = 0x21 & 0x1F = 1`! Untuk `a = 0x80000000`: `SLL = 0x00000000`, `SRL = 0x40000000`, `SRA = 0xC0000000`.
- **ISA4-004 (Manual ALU Trace)**:
  1. `ADD  0x00000005, 0x00000007` -> `0x0000000C` (`z=0, n=0, c=0, v=0, ill=0`)
  2. `SUB  0x0000000C, 0x00000002` -> `0x0000000A` (`z=0, n=0, c=1 [no borrow], v=0, ill=0`)
  3. `XOR  0x0000000A, 0xFFFFFFFF` -> `0xFFFFFFF5` (`z=0, n=1, c=0, v=0, ill=0`)
  4. `SLTU 0xFFFFFFF5, 0x00000010` -> `0x00000000` (`z=1, n=0, c=0, v=0, ill=0`)

## 4.9 Integrated Mini Project: Verified ALU Release Candidate
Seluruh 8 mutan wajib (Tabel 4.11) diuji PASS–FAIL–PASS oleh `model/alu_model.py`:
1. Broken carry dependency
2. Forgot subtraction `+1`
3. Use carry as overflow
4. Implement SLT as unsigned
5. Implement SRA as SRL
6. Use more than low 5 shift bits
7. Map two control codes to same operation
8. Remove illegal safe default (`4'hA..4'hF`)
