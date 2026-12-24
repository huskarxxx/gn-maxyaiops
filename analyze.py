"""Semua angka dihitung di sini dengan kode, bukan oleh AI."""
import pandas as pd

THEMES = {  # kata kunci -> tema. Tambah baris di sini untuk tema baru.
    "terlalu cepat": "Tempo materi terlalu cepat",
    "praktik kurang": "Praktik kurang",
    "trainer jelas": "Trainer jelas",
    "ribet": "Tools sulit di awal",
    "template prompt": "Minta template prompt",
    "contoh finance": "Butuh contoh nyata finance",
    "membantu": "Membantu pekerjaan",
    "agent": "Sesi agent menarik",
}
ANOMALY_FACTOR = 2      # nominal > 2x median kategorinya
DUPLICATE_DAYS = 7      # project + kategori + nominal sama dalam 7 hari


def _gain(df):
    d = df.dropna(subset=["pre_score", "post_score"])
    if d.empty:
        return {"n": 0, "pre": None, "post": None, "kenaikan": None, "id": []}
    pre, post = float(d["pre_score"].mean()), float(d["post_score"].mean())
    return {"n": len(d), "pre": round(pre, 1), "post": round(post, 1),
            "kenaikan": round(post - pre, 1), "id": d["participant_id"].tolist()}


def training(p):
    divisions = []
    for name, d in p.groupby("division"):
        g = _gain(d)
        no_absent = _gain(d[d["attendance"] != "absen"])
        count = d["attendance"].value_counts()
        divisions.append({
            "divisi": name, **g,
            "kenaikan_tanpa_absen": no_absent["kenaikan"],
            "peserta": len(d),
            "hadir": int(count.get("hadir", 0)),
            "izin": int(count.get("izin", 0)),
            "absen": int(count.get("absen", 0)),
            "persen_hadir": round(float(100 * count.get("hadir", 0) / len(d)), 1),
            "skor_turun": d.loc[d["post_score"] < d["pre_score"], "participant_id"].tolist(),
        })
    divisions.sort(key=lambda x: (x["kenaikan"] is None, x["kenaikan"] or 0))

    themes = []
    for key, label in THEMES.items():
        hit = p[p["feedback"].str.lower().str.contains(key, regex=False)]
        if len(hit):
            themes.append({"tema": label, "jumlah": len(hit), "id": hit["participant_id"].tolist()})
    themes.sort(key=lambda x: -x["jumlah"])
    matched = {i for t in themes for i in t["id"]}
    other = p[(p["feedback"] != "") & ~p["participant_id"].isin(matched)]

    return {
        "keseluruhan": {**_gain(p), "peserta": len(p),
                        "persen_hadir": round(float(100 * (p["attendance"] == "hadir").mean()), 1)},
        "per_divisi": divisions,
        "tema_feedback": themes,
        "feedback_tanpa_tema": other[["participant_id", "feedback"]].to_dict("records"),
    }


def suspected_duplicates(e):
    groups = []
    for (project, category, amount), d in e.groupby(["project", "category", "amount_idr"]):
        d = d.assign(when=pd.to_datetime(d["date"], errors="coerce")).sort_values("when")
        chain = []
        for row in d.itertuples():
            if chain and (row.when - chain[-1].when).days > DUPLICATE_DAYS:
                chain = []
            chain.append(row)
            if len(chain) == 2:
                groups.append(chain)
    return [{"id": [r.expense_id for r in g], "project": g[0].project, "kategori": g[0].category,
             "nominal": int(g[0].amount_idr), "tanggal": [r.date for r in g]} for g in groups]


def expenses(e):
    valid = e.dropna(subset=["amount_idr"]).astype({"amount_idr": "int64"})
    median = valid.groupby("category")["amount_idr"].median()
    dups = suspected_duplicates(valid)
    dup_ids = {i for g in dups for i in g["id"]}

    def total(column):
        t = valid.groupby(column)["amount_idr"].sum().sort_values(ascending=False)
        return {k: int(v) for k, v in t.items()}

    def listing(mask):
        d = valid[mask]
        return {"jumlah": len(d), "nominal": int(d["amount_idr"].sum()), "id": d["expense_id"].tolist()}

    ranked, anomalies = [], []
    for r in valid.to_dict("records"):
        reasons, points = [], 0
        if r["amount_idr"] > ANOMALY_FACTOR * median[r["category"]]:
            reasons.append(f"nominal > {ANOMALY_FACTOR}x median {r['category']} ({int(median[r['category']])})")
            points += 2
            anomalies.append({"id": r["expense_id"], "kategori": r["category"],
                              "nominal": r["amount_idr"], "median": int(median[r["category"]])})
        if r["receipt"] != "ada":
            reasons.append(f"receipt {r['receipt']}")
            points += 2 if r["receipt"] == "hilang" else 1
        if r["expense_id"] in dup_ids:
            reasons.append("dugaan duplikat")
            points += 2
        if "duplikat" in r["note"].lower():
            reasons.append("catatan menyebut duplikat")
            points += 1
        if r["future_date"]:
            reasons.append("tanggal di masa depan")
            points += 1
        if points:
            ranked.append({"id": r["expense_id"], "tanggal": r["date"], "project": r["project"],
                           "kategori": r["category"], "nominal": r["amount_idr"],
                           "skor": points, "alasan": reasons})
    ranked.sort(key=lambda x: (-x["skor"], -x["nominal"]))

    return {
        "total": int(valid["amount_idr"].sum()),
        "jumlah_transaksi": len(valid),
        "per_project": total("project"),
        "per_kategori": total("category"),
        "receipt_hilang": listing(valid["receipt"] == "hilang"),
        "receipt_blur": listing(valid["receipt"] == "blur"),
        "anomali": anomalies,
        "dugaan_duplikat": dups,
        "paling_mencurigakan": ranked[:10],
    }
