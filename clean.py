"""Membersihkan dan memvalidasi data. Setiap masalah dicatat bersama keputusannya."""
import re
from datetime import date

import pandas as pd

from mask import mask_email, mask_phone, mask_text

PARTICIPANT_COLS = ["participant_id", "name", "division", "email", "phone",
                    "pre_score", "post_score", "attendance", "feedback"]
EXPENSE_COLS = ["expense_id", "date", "project", "category", "amount_idr",
                "paid_by", "receipt", "note"]
CATEGORIES = {"venue", "catering", "trainer", "transport", "tools", "printing"}


def read_csv(source, columns):
    df = pd.read_csv(source, dtype=str, keep_default_na=False)
    missing = [c for c in columns if c not in df.columns]
    if missing:
        raise ValueError(f"Kolom tidak ditemukan: {', '.join(missing)}")
    return df[columns].apply(lambda col: col.str.strip())


def _issue(issues, file, row_id, problem, decision):
    issues.append({"file": file, "id": row_id, "masalah": problem, "keputusan": decision})


def _score(value):
    """Angka 0-100, selain itu None. Tidak pernah ditebak."""
    if re.fullmatch(r"\d+(\.\d+)?", value) and 0 <= float(value) <= 100:
        return float(value)
    return None


def clean_participants(source, issues):
    df = read_csv(source, PARTICIPANT_COLS)
    f = "participants"
    for row_id in df.loc[df.duplicated(), "participant_id"]:
        _issue(issues, f, row_id, "Baris dobel persis", "Salinan kedua dibuang")
    df = df.drop_duplicates().copy()

    seen_phone, keep, rows = {}, [], []
    for r in df.to_dict("records"):
        pid = r["participant_id"]
        phone = re.sub(r"\D", "", r["phone"])
        if phone and phone in seen_phone:
            _issue(issues, f, pid, f"Nomor HP sama dengan {seen_phone[phone]} (dugaan orang yang sama)",
                   "Dikeluarkan dari hitungan, perlu dicek manusia")
            keep.append(False)
        else:
            seen_phone[phone] = pid
            keep.append(True)
        if mask_email(r["email"]).startswith("("):
            _issue(issues, f, pid, "Email tidak valid atau kosong", "Ditandai, email tidak dipakai analisis")
        for col in ("pre_score", "post_score"):
            if _score(r[col]) is None:
                what = "kosong" if not r[col] else f"bukan angka 0-100 ('{mask_text(r[col])}')"
                _issue(issues, f, pid, f"{col} {what}", "Tidak ditebak; tidak ikut hitungan kenaikan skor")
        r["attendance"] = r["attendance"].lower()
        if r["attendance"] not in {"hadir", "izin", "absen"}:
            _issue(issues, f, pid, "Status kehadiran tidak dikenal", "Ditandai 'tidak diketahui'")
            r["attendance"] = "tidak diketahui"
        if r["attendance"] == "absen" and _score(r["post_score"]) is not None:
            _issue(issues, f, pid, "Absen tetapi punya post_score",
                   "Tetap dihitung; hasil tanpa peserta absen juga ditampilkan")
        if not r["feedback"]:
            _issue(issues, f, pid, "Feedback kosong", "Tidak ikut hitungan tema")
        rows.append(r)

    df = pd.DataFrame(rows, columns=PARTICIPANT_COLS)[keep].copy()
    df["pre_score"] = df["pre_score"].map(_score).astype(float)
    df["post_score"] = df["post_score"].map(_score).astype(float)
    df["feedback"] = df["feedback"].map(mask_text)
    # Data pribadi disensor di sini, jadi tidak ada bagian lain yang memegang data mentah.
    df["email"] = df["email"].map(mask_email)
    df["phone"] = df["phone"].map(mask_phone)
    return df.reset_index(drop=True)


def parse_amount(value):
    """'1250000', 'Rp 1.500.000' -> int. Format lain -> None."""
    text = re.sub(r"(?i)^rp\.?\s*", "", value.strip())
    if re.fullmatch(r"\d+", text) or re.fullmatch(r"\d{1,3}([.,]\d{3})+", text):
        return int(re.sub(r"[.,]", "", text))
    return None


def clean_expenses(source, issues, today=None):
    today = today or date.today()
    df = read_csv(source, EXPENSE_COLS)
    f = "expenses"
    for row_id in df.loc[df.duplicated(), "expense_id"]:
        _issue(issues, f, row_id, "Baris dobel persis", "Salinan kedua dibuang")
    df = df.drop_duplicates().copy()

    payers, rows = {}, []
    for r in df.to_dict("records"):
        eid = r["expense_id"]
        amount = parse_amount(r["amount_idr"])
        if amount is None:
            _issue(issues, f, eid, "Nominal tidak terbaca", "Tidak ikut total")
        elif not r["amount_idr"].isdigit():
            _issue(issues, f, eid, f"Format nominal tidak baku ('{mask_text(r['amount_idr'])}')",
                   f"Diubah menjadi {amount}")
        r["amount_idr"] = amount
        when = pd.to_datetime(r["date"], format="%Y-%m-%d", errors="coerce")
        r["future_date"] = bool(pd.notna(when) and when.date() > today)
        if pd.isna(when):
            _issue(issues, f, eid, "Tanggal tidak valid", "Ditandai")
        elif r["future_date"]:
            _issue(issues, f, eid, f"Tanggal di masa depan ({r['date']})", "Tetap dihitung, ditandai")
        r["category"] = r["category"].lower()
        if r["category"] not in CATEGORIES:
            _issue(issues, f, eid, "Kategori di luar daftar", "Ditandai")
        r["receipt"] = r["receipt"].lower()
        if r["receipt"] == "hilang":
            _issue(issues, f, eid, "Receipt hilang", "Tetap dihitung, masuk daftar tanpa receipt")
        elif r["receipt"] == "blur":
            _issue(issues, f, eid, "Receipt blur", "Tetap dihitung, masuk daftar perlu dicek")
        elif r["receipt"] != "ada":
            _issue(issues, f, eid, "Status receipt tidak dikenal", "Dianggap perlu dicek")
        # Nama pembayar diganti kode supaya tidak ikut ke AI.
        r["paid_by"] = payers.setdefault(r["paid_by"], f"Pembayar-{len(payers) + 1:02d}")
        r["note"] = mask_text(r["note"])
        rows.append(r)
    return pd.DataFrame(rows, columns=EXPENSE_COLS + ["future_date"])


def load_all(participants_src, expenses_src, today=None):
    issues = []
    participants = clean_participants(participants_src, issues)
    expenses = clean_expenses(expenses_src, issues, today)
    return participants, expenses, pd.DataFrame(issues, columns=["file", "id", "masalah", "keputusan"])
