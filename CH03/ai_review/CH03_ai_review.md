# AI Review Record — Bab 3 (`CH03`)

- **Owner**: Muhammad Fahmi (PR-01)
- **Fokus Review**: State ownership, active edge, nonblocking `<=`, reset priority, enable/hold, illegal-state recovery, CDC/RDC limits, Moore output justification.
- **Klaim yang Ditolak Tegas**: simulasi RTL tidak membuktikan metastabilitas aman; two-flop synchronizer tidak aman untuk bus multi-bit atau pulse 1-siklus; aritmatika timing `2160 ps` bukan sign-off STA silikon.
- **Keputusan Manusia**: Disetujui sebagai baseline Bab 3 (simulasi SV `OPEN/NOT RUN`).
