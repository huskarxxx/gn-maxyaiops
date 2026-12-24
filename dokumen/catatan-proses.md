# Catatan Proses: AI Ops Assistant

## Keputusan terpenting: kode menghitung, AI menjelaskan

Semua angka (skor, kehadiran, total, anomali) dihitung dengan Python. AI hanya menerima hasil hitungan dan tabel tanpa nama, email, atau nomor HP. Jawabannya diperiksa lagi: data pribadi diblokir, sedangkan ID atau angka yang tidak ada di data diberi peringatan. Alasannya, angka bisa ditelusuri dan sistem tetap berguna kalau AI mati.

Keputusan turunan:

- Skor kosong atau berupa huruf tidak ditebak.
- Dugaan orang yang sama (nomor HP identik) dikeluarkan dari hitungan dan ditandai.
- Peserta "absen" yang punya skor akhir tetap dihitung, tetapi hasil tanpa mereka ikut ditampilkan. Ini penting: Operations naik 8,7 poin, namun menjadi turun 8,5 poin tanpa peserta absen.

## Satu kegagalan

Versi pertama mengirim hampir seluruh hasil analisis dan baris data sebagai JSON, sekitar 23.500 karakter per pertanyaan. Ini boros dan berisiko cepat menghabiskan jatah gratis penyedia AI. Perbaikan: baris data ditulis ringkas seperti CSV dan daftar masalah dikelompokkan, menjadi sekitar 12.400 karakter.

**Pelajaran:** ukur apa yang dikirim ke AI sejak awal, bukan setelah kena batas.

## Kalau punya satu minggu lagi

1. Uji 30 pertanyaan dengan kunci jawaban, lalu ukur berapa yang benar dan berapa yang mengarang.
2. Deteksi nama orang di feedback dan catatan bebas.
3. Tema feedback berbasis makna, bukan hanya kata kunci.
4. Aturan anomali per project dan per satuan, karena aturan 2x median menandai 14 dari 41 transaksi.
5. Domain dengan HTTPS, login per pengguna, dan pembatas percobaan password.
6. Uji modul ke 3 sampai 5 peserta non-teknis, lalu perbaiki rundown.

## Bantuan AI

Sistem dan draf dokumen dibuat dengan bantuan AI coding assistant (Claude Code). Keputusan akhir dan penjelasannya tanggung jawab saya.
