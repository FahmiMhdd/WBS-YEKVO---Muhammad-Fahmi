# AI Review Record — Bab 4 (`CH04`)

- **Owner**: Muhammad Fahmi (PR-01)
- **Fokus Review**: Lebar 33-bit add/sub, carry vs borrow pada SUB, signed overflow, SLT vs SLTU, SRA vs SRL, shift amount `b_i[4:0]`, default assignment lengkap, safe default untuk `4'hA..4'hF`, status turunan hasil (`zero_o`, `negative_o`).
- **Hasil Audit**: Seluruh 10 kode operasi cocok dengan Tabel 4.8; seluruh 8 mutan wajib terdeteksi oleh oracle Python independen.
- **Keputusan Manusia**: Antarmuka `edurv32_alu` dinyatakan **FROZEN** (`CHANGE_CONTROL.md`). Simulasi SV/sintesis Yosys tetap `OPEN/NOT RUN`.
