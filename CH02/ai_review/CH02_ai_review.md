# AI Review Record — Bab 2 (`CH02`)

- **Owner**: Muhammad Fahmi (PR-01)
- **Fokus Review**: Kelengkapan assignment `always_comb`, tidak ada combinational loop, kebijakan illegal selector (`ADR-CH02-001`), urutan prioritas eksplisit, dan signedness pada komparator.
- **Temuan**: Semua modul memakai default-first assignment (`y_o = '0; illegal_sel_o = 1'b1;` / `onehot_o = '0;`). Tidak ditemukan feedback kombinasional.
- **Keputusan Manusia**: Disetujui sebagai baseline Bab 2 (simulasi SV `OPEN/NOT RUN`).
