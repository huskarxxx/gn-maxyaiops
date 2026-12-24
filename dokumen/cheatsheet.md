# Cheat Sheet: Data Kantor + AI

## 5 langkah

1. **Salin** file. Jangan bekerja di file asli.
2. **Bersihkan:** dobel, kosong, huruf di kolom angka, format tanggal dan uang. Catat keputusanmu.
3. **Sensor:** hapus nama, email, HP, nomor identitas, rekening. Cek juga kolom catatan.
4. **Hitung** dengan rumus (`=AVERAGE`, `=SUMIF`, `=COUNTIF`).
5. **Tanya AI**, lalu **cek** minimal satu angka sebelum dikirim ke atasan.

## Template prompt (salin, isi bagian [ ])

**1. Cari masalah data**

> Periksa tabel berikut. Daftar semua baris yang dobel, kosong, atau formatnya aneh. Sebut ID barisnya dan sarankan tindakan. Jangan mengubah atau menebak nilai.
> [tempel tabel tanpa data pribadi]

**2. Analisis dengan bukti**

> Ini data yang sudah dibersihkan: [tabel]. Jawab: [pertanyaan]. Aturan: pakai hanya data ini; sebut ID baris sebagai bukti; kalau data tidak cukup, jawab "tidak tahu" dan sebut data apa yang kurang; jangan menebak penyebab.

**3. Ringkasan untuk atasan**

> Dari angka berikut: [hasil hitunganmu], tulis ringkasan maksimal 150 kata: 3 temuan, 2 risiko, 1 saran. Jangan menambah angka yang tidak ada di atas. Pisahkan fakta dan perkiraan.

**4. Minta AI mengecek dirinya**

> Untuk tiap angka di jawabanmu, tunjukkan baris sumbernya. Tandai mana yang tidak bisa kamu buktikan.

## Sebelum menekan kirim

- ☐ Tidak ada email, HP, atau nama yang ikut ke AI
- ☐ Angka penting sudah dicek manual
- ☐ Perkiraan diberi kata "perkiraan"
- ☐ Keputusan tetap dibuat manusia

**Ingat:** AI bisa salah dengan sangat meyakinkan. "Tidak tahu" lebih berharga daripada jawaban karangan.
