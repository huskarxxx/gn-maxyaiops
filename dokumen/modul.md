# Modul 60 Menit: Mengolah Data Kantor dengan Bantuan AI, Tanpa Coding

**Peserta:** karyawan tanpa latar coding. **Kelompok:** 2 orang per laptop.
**Alat:** spreadsheet (Excel atau Google Sheets), satu asisten AI yang diizinkan kantor, cheat sheet, data latihan di halaman akhir. **Semua data latihan dummy.**

## Tujuan belajar

Setelah sesi, peserta bisa:

1. Menemukan minimal empat jenis masalah data.
2. Menyensor data pribadi sebelum memakai AI.
3. Menulis prompt yang meminta bukti dan membolehkan jawaban "tidak tahu".
4. Mengecek satu angka dari AI secara manual.

## Rundown

| Menit | Kegiatan | Yang dilakukan trainer |
|---|---|---|
| 0-5 | Pembuka | Tanya: "Laporan apa yang kalian buat ulang tiap bulan?" Tulis 3 jawaban. |
| 5-10 | Demo | Tunjukkan AI Ops Assistant: upload, daftar masalah, satu pertanyaan, unduh PDF. |
| 10-18 | Materi 1: data kotor | Tampilkan data latihan. Peserta menunjuk baris yang aneh. |
| 18-25 | Materi 2: data pribadi | Contohkan menghapus kolom Nama, Email, HP pada salinan file. |
| 25-32 | Materi 3: kode menghitung, AI menjelaskan | Hitung satu rata-rata dengan rumus spreadsheet. |
| 32-48 | Latihan praktik | Berkeliling, jangan mengambil alih mouse peserta. |
| 48-53 | Bahas hasil | Dua kelompok membacakan jawaban dan cara mengeceknya. |
| 53-58 | Kuis | Lima soal, jawab sendiri, bahas cepat. |
| 58-60 | Penutup | Tiap orang menulis satu tugas yang akan dicoba minggu ini. |

## Materi inti

**1. Data kotor membuat jawaban salah.** Periksa: baris dobel, sel kosong, angka ditulis huruf, format tidak seragam, email tidak valid. Catat keputusan untuk tiap masalah. Jangan menebak angka yang kosong.

**2. Sensor sebelum dikirim.** Email dan nomor HP tidak diperlukan untuk menghitung nilai, jadi jangan dikirim. Bekerjalah pada **salinan**, file asli tetap utuh. Periksa juga kolom catatan: nomor HP sering terselip di sana.

**3. Angka dari rumus, penjelasan dari AI.** AI bisa salah menghitung dan tetap terdengar yakin. Hitung dengan rumus, lalu minta AI menjelaskan hasilnya.

**4. Manusia yang memutuskan.** "Mencurigakan" artinya perlu diperiksa, bukan terbukti salah.

## Latihan praktik (16 menit)

1. Salin tabel data latihan ke spreadsheet. (2 menit)
2. Tandai masalahnya dan tulis keputusanmu. (4 menit)
3. Hapus duplikat, lalu hapus kolom Nama, Email, HP pada salinan. (2 menit)
4. Buat kolom `Kenaikan` = Post - Pre, hanya jika keduanya angka. Hitung rata-rata per divisi. (4 menit)
5. Tempel tabel bersih ke AI dengan prompt 2 di cheat sheet. (2 menit)
6. Cek satu angka dari jawaban AI dengan rumusmu. (2 menit)

### Data latihan

| ID | Nama | Divisi | Email | HP | Pre | Post | Kehadiran |
|---|---|---|---|---|---|---|---|
| L01 | Ani | Sales | ani@example.com | 081200000001 | 40 | 80 | hadir |
| L02 | Bayu | Sales | bayu@example.com | 081200000002 | 60 | 70 | hadir |
| L03 | Cici | HR | cici@example.com | 081200000003 | 50 | 90 | izin |
| L04 | Dodi | HR | dodi@example.com | 081200000004 | 70 | 75 | hadir |
| L05 | Eka | IT | eka@example.com | 081200000005 | 55 | 65 | hadir |
| L06 | Feri | IT | feri@example.com | 081200000006 | 45 | 85 | absen |
| L07 | Gita | IT | gita@example.com | 081200000007 | 80 |  | hadir |
| L08 | Hadi | Sales | bukan-email | 081200000008 | tujuh puluh | 90 | hadir |
| L03 | Cici | HR | cici@example.com | 081200000003 | 50 | 90 | izin |
| L10 | Ira | HR | ira@example.com | 081200000010 | 60 | 80 | hadir |

### Kunci jawaban (untuk trainer)

- Masalah: L03 dobel; L07 Post kosong; L08 Pre berupa huruf dan email tidak valid; L06 absen tetapi punya nilai.
- Peserta unik 9. Skor lengkap 7 (L07 dan L08 tidak ikut).
- Kenaikan rata-rata: Sales 25,0; HR 21,7; IT 25,0; semua 23,6.
- Hadir 7 dari 9 = 77,8%.
- Jebakan diskusi: tanpa peserta absen, IT turun dari 25,0 menjadi 10,0 dan menjadi yang terendah. Kesimpulan bisa berubah karena satu baris.

## Kuis

1. Skor Post kosong. Apa yang dilakukan? (a) isi rata-rata (b) isi nol (c) tandai dan jangan dihitung
2. Kolom apa yang dihapus sebelum data dikirim ke AI?
3. AI menyebut "naik 40%". Apa langkah pertamamu?
4. Ditanya "kenapa HR paling rendah?" padahal tidak ada data penyebab. Jawaban yang benar?
5. Ada dua transaksi nominal dan tanggalnya sama. Langsung dihapus?

**Kunci:** 1c. 2: nama, email, HP, dan data pribadi lain yang tidak diperlukan. 3: cek dengan rumus dari data asli. 4: "belum bisa diketahui dari data ini", lalu sebutkan data yang dibutuhkan. 5: tidak, tandai lalu periksa buktinya.

**Lulus:** minimal 4 dari 5.

## Jika ada kendala

- **Tidak ada akses AI:** latihan tetap jalan sampai langkah 4; trainer memperagakan langkah 5.
- **Peserta tertinggal:** berikan tabel yang sudah dibersihkan, lanjut dari langkah 4.
- **Ditanya soal data asli kantor:** ikuti kebijakan perusahaan; kalau belum ada, jangan dipakai.
