"""Tampilan. Jalankan: streamlit run app.py"""
import io
import os
from pathlib import Path

import pandas as pd
import streamlit as st

import analyze
import ask
import auth
import flow
import settings
import style
from clean import load_all
from report import build_pdf, rp

ROOT = Path(__file__).parent
LABELS = {
    "file": "File", "id": "ID", "masalah": "Masalah", "keputusan": "Keputusan",
    "participant_id": "ID", "name": "Nama", "division": "Divisi", "phone": "HP", "pre_score": "Skor awal",
    "post_score": "Skor akhir", "attendance": "Kehadiran", "feedback": "Feedback",
    "expense_id": "ID", "date": "Tanggal", "project": "Project", "category": "Kategori",
    "amount_idr": "Nominal (Rp)", "paid_by": "Pembayar", "receipt": "Receipt", "note": "Catatan",
    "future_date": "Tanggal masa depan", "divisi": "Divisi", "n": "Skor lengkap", "pre": "Skor awal",
    "post": "Skor akhir", "kenaikan": "Kenaikan", "kenaikan_tanpa_absen": "Kenaikan tanpa absen",
    "peserta": "Peserta", "hadir": "Hadir", "izin": "Izin", "absen": "Absen", "persen_hadir": "% hadir",
    "skor_turun": "Skor turun", "tema": "Tema", "jumlah": "Jumlah", "tanggal": "Tanggal",
    "kategori": "Kategori", "nominal": "Nominal (Rp)", "skor": "Skor periksa", "alasan": "Alasan",
}


def table(data):
    st.dataframe(pd.DataFrame(data).rename(columns=LABELS), hide_index=True, width="stretch")


def load_env():
    env = ROOT / ".env"
    if env.exists():
        for line in env.read_text().splitlines():
            if "=" in line and not line.lstrip().startswith("#"):
                key, value = line.split("=", 1)
                os.environ.setdefault(key.strip(), value.strip().strip('"'))


load_env()
st.set_page_config(page_title="AI Ops Assistant", page_icon=str(style.MARK), layout="wide")
style.apply()

user_password, admin_password = os.getenv("APP_PASSWORD"), os.getenv("ADMIN_PASSWORD")
protected = bool(user_password or admin_password)
if protected and not st.session_state.get("role"):
    typed = st.text_input("Password", type="password")
    role = auth.role_for(typed, user_password, admin_password)
    if not role:
        if typed:
            st.error("Password salah.")
        st.stop()
    st.session_state.role = role
    st.rerun()
role = st.session_state.get("role", "user")
settings.apply()

with st.sidebar:
    if protected:
        st.caption(f"Masuk sebagai **{role}**")
        if st.button("Keluar"):
            st.session_state.clear()
            st.rerun()
    st.header("Data")
    up_p = st.file_uploader("participants_feedback.csv", type="csv")
    up_e = st.file_uploader("expenses.csv", type="csv")
    st.caption("Kosong = memakai data contoh (dummy).")
    if role == "admin":
        st.header("API key")
        with st.form("keys", clear_on_submit=True):
            values = {name: st.text_input(f"{label}: {ask.hint(name)}", type="password")
                      for name, label in zip(ask.KEY_NAMES, ("Groq", "Gemini"))}
            if st.form_submit_button("Simpan key"):
                for name, value in values.items():
                    if value.strip():
                        ask.save_key(name, value)
                st.rerun()
        if ask.saved_keys() and st.button("Hapus key tersimpan"):
            for name in ask.KEY_NAMES:
                ask.save_key(name, "")
            st.rerun()

        st.header("Pengaturan")
        current = settings.load()
        with st.form("settings"):
            chosen = {name: st.number_input(label, low, high, current[name])
                      for name, (label, _, low, high) in settings.FIELDS.items()}
            if st.form_submit_button("Simpan pengaturan"):
                settings.save(chosen)
                st.rerun()

try:
    p_src = io.BytesIO(up_p.getvalue()) if up_p else ROOT / "data" / "participants_feedback.csv"
    e_src = io.BytesIO(up_e.getvalue()) if up_e else ROOT / "data" / "expenses.csv"
    participants, expenses, issues = load_all(p_src, e_src)
    facts = ask.build_facts(participants, expenses, issues)
except Exception as exc:  # file salah format: tampilkan pesan, jangan crash
    st.error(f"File tidak bisa dibaca: {exc}")
    st.stop()

train, spend = facts["analisis_training"], facts["analisis_pengeluaran"]


def ai_explain(section, label):
    """Tombol penjelasan AI per halaman. Hasil disimpan selama datanya sama."""
    key = f"ai_{section}_{hash(str(ask.section_facts(section, facts)))}"
    if st.button(label, key=f"btn_{section}"):
        with st.spinner("AI sedang menulis (bisa sampai 1 menit kalau antre)..."):
            try:
                st.session_state[key] = ask.explain(section, facts)
            except ValueError as exc:
                st.error(str(exc))
    result = st.session_state.get(key)
    if result:
        with st.container(border=True):
            st.markdown(result["text"].replace("$", "\\$"))
            st.caption(f"Sumber: {result['source']}. Cek angkanya sebelum dipakai.")
            for warning in result["warnings"]:
                st.warning(warning)
        with st.expander("Bukti: persis inilah yang dikirim ke AI"):
            st.json(result["sent"], expanded=False)


tab_data, tab_train, tab_spend, tab_chat, tab_report, tab_flow = st.tabs(
    ["1. Data", "2. Training", "3. Pengeluaran", "4. Tanya", "5. Laporan", "6. Alur & aturan"])

with tab_data:
    a, b, c = st.columns(3)
    a.metric("Peserta dipakai", len(participants))
    b.metric("Transaksi dipakai", len(expenses))
    c.metric("Catatan masalah", len(issues))
    ai_explain("data", "Jelaskan masalah data dengan AI")
    st.subheader("Masalah data dan keputusannya")
    table(issues)
    st.subheader("Peserta setelah dibersihkan (email dan HP disensor)")
    table(participants)
    st.subheader("Pengeluaran setelah dibersihkan")
    table(expenses)

with tab_train:
    o = train["keseluruhan"]
    a, b, c = st.columns(3)
    a.metric("Skor rata-rata", o["post"], f"+{o['kenaikan']} dari {o['pre']}")
    b.metric("Tingkat hadir", f"{o['persen_hadir']}%")
    c.metric("Peserta dengan skor lengkap", o["n"])
    ai_explain("training", "Jelaskan hasil training dengan AI")
    divisions = pd.DataFrame(train["per_divisi"])
    st.subheader("Kenaikan skor per divisi (poin)")
    st.bar_chart(divisions.rename(columns=LABELS).set_index("Divisi")[["Kenaikan", "Kenaikan tanpa absen"]],
                 stack=False, color=["#0057DB", "#B87D00"])
    table(divisions)
    st.caption("Jumlah peserta per divisi kecil, jadi bacalah sebagai indikasi.")
    st.subheader("Tema feedback (dicocokkan dengan kata kunci)")
    table(pd.DataFrame(train["tema_feedback"]))
    if train["feedback_tanpa_tema"]:
        st.write("Feedback yang belum masuk tema:")
        table(pd.DataFrame(train["feedback_tanpa_tema"]))

with tab_spend:
    h, bl = spend["receipt_hilang"], spend["receipt_blur"]
    a, b, c = st.columns(3)
    a.metric("Total", rp(spend["total"]))
    b.metric(f"Receipt hilang ({h['jumlah']})", rp(h["nominal"]))
    c.metric(f"Receipt blur ({bl['jumlah']})", rp(bl["nominal"]))
    ai_explain("pengeluaran", "Jelaskan pengeluaran dengan AI")
    left, right = st.columns(2)
    left.subheader("Per project")
    left.bar_chart(pd.Series(spend["per_project"], name="Rp"))
    right.subheader("Per kategori")
    right.bar_chart(pd.Series(spend["per_kategori"], name="Rp"))
    st.subheader("Paling perlu diperiksa")
    table(pd.DataFrame(spend["paling_mencurigakan"]))
    st.caption("Skor: di atas 2x median +2, receipt hilang +2, blur +1, dugaan duplikat +2, "
               "catatan menyebut duplikat +1, tanggal di masa depan +1. Ini penanda, bukan bukti kecurangan.")
    st.subheader("Dugaan duplikat")
    table(pd.DataFrame(spend["dugaan_duplikat"]))

with tab_chat:
    names = [p[0] for p in ask.providers()]
    st.caption("AI aktif: " + (", lalu ".join(names) if names else
                               "belum ada API key, jawaban memakai aturan lokal yang terbatas"))
    history = st.session_state.setdefault("history", [])
    examples = ["Divisi mana yang peningkatannya paling rendah dan kenapa?",
                "Pengeluaran apa yang paling mencurigakan?", "Berapa gaji trainer per bulan?"]
    picked = st.pills("Contoh pertanyaan", examples)
    with st.form("ask", clear_on_submit=True):
        typed = st.text_input("Pertanyaanmu")
        sent = st.form_submit_button("Tanya", type="primary")
    question = typed if sent and typed else (picked if picked != st.session_state.get("last_pick") else None)
    st.session_state.last_pick = picked
    if question:
        with st.spinner("Mencari jawaban..."):
            try:
                result = ask.answer(question, history, facts)
                history += [{"role": "user", "content": ask.mask_text(question)},
                            {"role": "assistant", "content": result["text"], "meta": result}]
            except ValueError as exc:
                st.error(str(exc))
    for message in history:
        with st.chat_message(message["role"]):
            st.text(message["content"])
            meta = message.get("meta")
            if meta:
                st.caption(f"Sumber: {meta['source']}")
                for warning in meta["warnings"]:
                    st.warning(warning)
    if history:
        with st.expander("Bukti: persis inilah yang dikirim ke AI"):
            st.json(history[-1]["meta"]["sent"])

with tab_report:
    st.write("Laporan satu halaman dari data yang sedang dimuat.")
    st.download_button("Unduh PDF", build_pdf(participants, expenses, issues),
                       "laporan-eksekutif.pdf", "application/pdf",
                       type="primary")
    st.caption("PDF berisi angka dan teks tetap dari kode. Draf AI di bawah hanya tampil di layar.")
    ai_explain("laporan", "Buat draf ringkasan dengan AI")

with tab_flow:
    flow.show()
