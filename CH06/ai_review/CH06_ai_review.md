# AI Review Record — Bab 6 (`CH06`)

- **Owner**: Muhammad Fahmi (PR-01)
- **Fokus Review**: Posisi field tetap (`opcode, rd, funct3, rs1, rs2, funct7`), rekonstruksi immediate I/S/B/U/J, sign extension dari bit 31, bit 0 struktural B/J = 0, legalitas shift-immediate, pemisahan scope non-arithmetic opcode, preservasi kode ALU frozen Bab 4, tanpa writeback di Bab 6.
- **Keputusan Manusia**: Disetujui sebagai baseline Bab 6 (`ADR-CH06-001`). Simulasi SV & cross-check GNU `objdump` tetap `OPEN/NOT RUN`.
