"""Tab alur dan aturan. Angka ambang diambil dari kode supaya tidak beda dengan yang dipakai."""
import streamlit as st

import analyze
import ask

DIAGRAM = """
digraph {
  rankdir=TB; bgcolor="transparent"; nodesep=0.35; ranksep=0.35;
  node [shape=box, style="rounded,filled", fillcolor="#F1F4F8", color="#C9D3E3",
        fontname="Helvetica", fontsize=12, fontcolor="#141A33", margin="0.18,0.1"];
  edge [color="#0057DB", arrowsize=0.7];
  csv [label="1. Upload 2 file CSV"];
  clean [label="2. Bersihkan, sensor email dan HP,\\ncatat masalah"];
  calc [label="3. Kode menghitung semua angka"];
  ai [label="4. AI menjelaskan\\n(Groq, cadangan Gemini)", fillcolor="#E3EEFF"];
  check [label="5. Jawaban diperiksa\\n(data pribadi, ID, angka)"];
  human [label="6. Manusia memutuskan", fillcolor="#0A1230", color="#0A1230", fontcolor="#FFFFFF"];
  out [label="Dashboard dan PDF"];
  csv -> clean -> calc -> ai -> check -> human;
  calc -> out -> human;
}
"""


def show():
    st.subheader("Alur kerja")
    st.graphviz_chart(DIAGRAM, width="content")

    st.subheader("Aturan data")
    st.table([
        {"Kalau": "Baris sama persis", "Maka": "Dihitung sekali"},
        {"Kalau": "Nomor HP sama dengan peserta lain", "Maka": "Dikeluarkan dan ditandai untuk dicek"},
        {"Kalau": "Skor kosong atau berupa huruf", "Maka": "Tidak ditebak, tidak ikut hitungan skor"},
        {"Kalau": "Peserta absen tetapi punya skor akhir", "Maka": "Dihitung, hasil tanpa absen ikut ditampilkan"},
        {"Kalau": "Ada email atau nomor HP", "Maka": "Disensor sebelum apa pun dikirim ke AI"},
    ])

    st.subheader("Penanda pengeluaran untuk diperiksa")
    st.table([
        {"Tanda": f"Nominal di atas {analyze.ANOMALY_FACTOR}x median kategori", "Skor": "+2"},
        {"Tanda": "Receipt hilang", "Skor": "+2"},
        {"Tanda": f"Dugaan duplikat (jarak paling lama {analyze.DUPLICATE_DAYS} hari)", "Skor": "+2"},
        {"Tanda": "Receipt blur", "Skor": "+1"},
        {"Tanda": "Catatan menyebut duplikat", "Skor": "+1"},
        {"Tanda": "Tanggal di masa depan", "Skor": "+1"},
    ])
    st.caption("Skor tinggi berarti perlu diperiksa lebih dulu, bukan bukti kecurangan.")

    st.subheader("Aturan untuk AI")
    st.text(ask.SYSTEM.split("Aturan wajib:")[1].strip())
    st.caption(f"Kalau kena batas pemakaian, aplikasi menunggu paling lama {ask.MAX_WAIT} detik lalu mencoba "
               "sekali lagi. Aturan ini mengurangi kesalahan, tetapi tidak menjamin AI selalu benar.")
