# Catatan Demonstrasi Individual (Tanpa AI) — Bab 0–6 (PR-01 Muhammad Fahmi)

Ringkasan cepat untuk menjawab pertanyaan kasus baru saat review tatap muka tanpa bantuan AI:

1. **Bab 0**: Jika testbench selalu `PASS`, bagaimana membuktikan testbench itu bagus? -> *Lakukan defect injection (`PASS → FAIL → PASS`). Tes yang tidak bisa menangkap bug representatif memberi kepercayaan palsu.*
2. **Bab 1**: Mengapa tegangan `1.4 V` saat $V_{IL}=0.8\text{ V}, V_{IH}=2.0\text{ V}$ tidak boleh dipaksa jadi 0 atau 1? -> *Berada di zona terlarang tanpa jaminan interpretasi kontrak listrik.*
   Hitung signed 8-bit `0xF3`: `-(128) + 64 + 32 + 16 + 2 + 1 = -13`.
3. **Bab 2**: Bedakan decoder vs demux; mengapa `always_comb` tetap bisa membuat latch? -> *Decoder mengubah kode ke kontrol one-hot; demux merutekan data. `always_comb` tetap infer latch bila ada cabang yang tidak memberi nilai ke output.*
4. **Bab 3**: Mengapa `edurv32_sync2` tidak aman untuk bus alamat 32-bit? -> *Setiap bit dapat resolve di siklus berbeda sehingga membentuk nilai korup/inkoheren.*
5. **Bab 4**: Berikan contoh di mana `carry=1` tetapi `overflow=0`, dan sebaliknya! -> *`0xFFFFFFFF + 1`: carry=1, overflow=0 (`-1+1=0`); `0x7FFFFFFF + 1`: carry=0, overflow=1 (`+MAX+1`).*
6. **Bab 5**: Mengapa `x0` tidak cukup diinisialisasi ke 0 saat reset? -> *Instruksi/transaksi yang menulis ke `waddr=0` akan mengotorinya kelak; maka write ke `x0` wajib disuppress dan read ke `x0` dipaksa `32'h0`.*
7. **Bab 6**: Ubah `0x00C283B3` (`add x7, x5, x12`) menjadi `sub x7, x5, x12` tanpa melihat tabel. -> *Flip bit 30 (`funct7` dari `0000000` menjadi `0100000`) -> `0x40C283B3`.*
   Mengapa `rd=7` pada Bab 6 belum mengubah isi `x7`? -> *Karena writeback control & mux operand B baru dibangun di Bab 8–9.*
