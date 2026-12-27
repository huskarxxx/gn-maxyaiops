# AI Ops Assistant

Membersihkan data training dan pengeluaran, menganalisisnya, menjawab pertanyaan manajemen, dan membuat laporan PDF satu halaman. Semua data di `data/` adalah dummy.

## Jalankan dari nol

Butuh Python 3.12.

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env      # isi GROQ_API_KEY (dari console.groq.com)
streamlit run app.py
```

Buka http://localhost:8501. Tanpa API key aplikasi tetap jalan; tanya-jawab hanya memakai aturan lokal yang terbatas.

Ada dua peran: `APP_PASSWORD` (user: melihat data, bertanya, mengunduh laporan) dan `ADMIN_PASSWORD` (admin: ditambah mengisi API key dan mengubah ambang anomali serta duplikat). Kalau `ADMIN_PASSWORD` kosong, `APP_PASSWORD` berlaku sebagai admin. API key diisi admin dari sidebar. Key disimpan di `state/keys.json` pada server, tidak ikut Git, dan yang tampil hanya 4 karakter terakhir.

Docker: `cp .env.example .env`, lalu `docker compose up -d --build`. Untuk dibuka dari internet, isi `APP_PASSWORD` dan jalankan `BIND=80 docker compose up -d --build` (tanpa HTTPS; pakai domain dan reverse proxy untuk HTTPS).

Tes: `pip install pytest && pytest`

## Alur

```mermaid
flowchart TD
  A[2 file CSV] --> B[clean.py + mask.py: validasi, sensor, catat masalah]
  B --> C[analyze.py: semua hitungan]
  C --> D[app.py: dashboard]
  C --> E[report.py: PDF 1 halaman]
  Q[Pertanyaan] --> M[ask.py: sensor pertanyaan]
  C --> M
  M --> L[Groq, cadangan Gemini]
  L --> V[Periksa jawaban: data pribadi, ID, angka]
  L -. gagal .-> R[Aturan lokal atau tidak tahu]
```

| File | Tugas |
|---|---|
| `mask.py` | Sensor email dan nomor HP |
| `clean.py` | Bersihkan data, catat masalah dan keputusan |
| `analyze.py` | Semua angka |
| `ask.py` | Aturan AI, cadangan Groq ke Gemini, pemeriksaan jawaban |
| `report.py` | PDF satu halaman |
| `app.py` | Tampilan Streamlit |

## Pembagian tugas: kode menghitung, AI menjelaskan

| Pekerjaan | Dikerjakan oleh |
|---|---|
| Membersihkan data, menyensor email dan HP | Kode |
| Rata-rata, kehadiran, total, anomali, dugaan duplikat | Kode |
| Menjawab pertanyaan bebas, menjelaskan hasil, draf ringkasan | AI |
| Memeriksa jawaban AI (data pribadi, ID, angka) | Kode |
| Keputusan akhir | Manusia |

Alasannya: AI bisa salah berhitung dan tetap terdengar yakin, sedangkan hitungan kode selalu sama dan bisa ditelusuri ke barisnya. Tanpa AI, tabel, grafik, dan laporan PDF tetap jalan.

## Keputusan data

- Baris dobel persis dibuang satu.
- Nomor HP sama dengan peserta lain: dugaan orang yang sama, dikeluarkan dari hitungan (P998, P999).
- Skor kosong atau bukan angka tidak ditebak.
- Peserta `absen` yang punya skor akhir tetap dihitung; hasil tanpa mereka juga ditampilkan.
- Persentase hadir hanya menghitung `hadir`; `izin` dan `absen` ditampilkan terpisah.
- Receipt `hilang` dan `blur` dipisah. Nominal `Rp 1.500.000` diubah menjadi angka.
- Tanggal di masa depan (relatif terhadap hari aplikasi dijalankan) ditandai, tetap dihitung.
- Anomali: nominal lebih dari 2x median kategori. Dugaan duplikat: project, kategori, nominal sama dalam 7 hari.

## Keamanan data

- Email dan nomor HP disensor saat data dibaca, sebelum tampil atau dikirim ke AI.
- Nama peserta tidak dikirim ke AI; nama pembayar diganti kode.
- Pertanyaan pengguna juga disensor. Kalau masih ada email atau HP, pengiriman dibatalkan.
- Jawaban AI yang memuat email atau HP diblokir. Tab "Tanya" menampilkan persis apa yang dikirim.

- Pada paket gratis, penyedia AI (misalnya Gemini) dapat memakai isi kiriman untuk meningkatkan produknya. Pakai hanya data dummy sampai ketentuan paketnya diperiksa.

## Keterbatasan

- AI tetap bisa salah menafsirkan. Pemeriksaan hanya menandai ID dan angka yang tidak ada di data; angka yang benar tetapi dipakai keliru tidak terdeteksi.
- Nama orang yang tertulis di feedback atau catatan bebas tidak terdeteksi otomatis.
- Tema feedback memakai kata kunci, bukan pemahaman kalimat.
- Aturan 2x median menandai banyak transaksi (14 dari 41), jadi perlu dipilah manusia.
- Sampel per divisi kecil (2 sampai 9 orang).
- Data ini tidak menunjukkan sebab-akibat.
- Setelah file diunggah prosesnya otomatis, tetapi mengunggah file dan mengirim laporan masih manual. Rencana lanjutannya jadwal mingguan (cron atau n8n) dengan persetujuan manusia sebelum laporan dikirim.
- Keputusan akhir (klaim, penghapusan data, penilaian orang) tetap di manusia.

## Perkiraan biaya per bulan

Asumsi 500 pertanyaan, sekitar 5.000 token masuk dan 600 token keluar per pertanyaan, model `openai/gpt-oss-120b` (USD 0,33 / 0,71 per 1 juta token, dicek 24 Des 2026), kurs Rp16.500.

| Komponen | Sekarang (Groq paket gratis) | Kalau naik ke paket berbayar |
|---|---|---|
| AI | Rp0, dibatasi kuota | sekitar USD 1,04 (Rp17.000) |
| VPS kecil (2 vCPU, 2 GB), harga langganan saya (Sumopod) | Rp60.000 | Rp60.000 |
| Total | Rp60.000 | sekitar Rp77.000 |

Paket gratis Groq membatasi 8.000 token per menit (dicek 24 Des 2026), padahal satu pertanyaan memakai sekitar 5.000. Jadi praktis satu pertanyaan per menit: aplikasi menunggu lalu mencoba ulang sekali, dan kalau masih ditolak memakai cadangan Gemini atau aturan lokal.
