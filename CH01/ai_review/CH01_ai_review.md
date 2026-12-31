# AI Review Record — Bab 1 (`CH01`)

- **Owner**: Muhammad Fahmi (PR-01)
- **Fokus Review**: Risiko lebar (width), signedness, truncation, sign-extension, dan mask width pada `edurv32_logic_unit.sv`, `edurv32_mask_unit_32.sv`, dan `edurv32_bitfield_mask.sv`.
- **Temuan Utama**:
  1. Mixed signed/unsigned pada ekspresi perbandingan SV (`$signed(a) < b`) mengubah seluruh perbandingan menjadi unsigned — telah diperbaiki dan diuji pada `RTL01-003`.
  2. Pemotongan mask ke 16-bit lolos jika hanya menguji low-7-bit opcode — wajib diuji dengan vektor PRNG 32-bit penuh.
- **Keputusan Manusia**: Disetujui sebagai artefak Bab 1 (simulasi SV tetap `OPEN/NOT RUN`).
