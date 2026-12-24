"""Laporan eksekutif satu halaman (PDF). Angka diambil dari analyze.py."""
from datetime import date

from fpdf import FPDF

import analyze

# ASUMSI, bukan data. Ubah sesuai kondisi nyata.
RATE_PER_HOUR = 50_000   # biaya staf per jam


def rp(n):
    return "Rp" + f"{int(n):,}".replace(",", ".")


def use_cases(n_missing):
    """(judul, jam dihemat per bulan, biaya jalan per bulan, alasan)"""
    return [
        ("Laporan training dan pengeluaran otomatis (sistem ini)", 12, 60_000,
         "Laporan tidak dibuat ulang dari nol."),
        ("Pengecekan receipt saat diunggah", 6, 150_000,
         f"{n_missing} transaksi receipt-nya hilang atau blur."),
        ("Asisten latihan prompt setelah training", 4, 100_000,
         "Feedback meminta praktik dan template prompt."),
    ]


def build_pdf(p, e, issues):
    t, x = analyze.training(p), analyze.expenses(e)
    o, low, high = t["keseluruhan"], t["per_divisi"][0], t["per_divisi"][-1]
    h, b = x["receipt_hilang"], x["receipt_blur"]
    top = ", ".join(f"{r['id']} ({rp(r['nominal'])})" for r in x["paling_mencurigakan"][:3])

    pdf = FPDF(format="A4")
    pdf.set_auto_page_break(False)
    pdf.set_margins(14, 12, 14)
    pdf.add_page()

    def line(text, size=9.5, bold=False, gap=4.6):
        pdf.set_font("Helvetica", "B" if bold else "", size)
        pdf.multi_cell(0, gap, text.encode("latin-1", "replace").decode("latin-1"),
                       new_x="LMARGIN", new_y="NEXT")

    def head(text):
        pdf.ln(2)
        line(text, 11.5, True, 6)

    line("Laporan Eksekutif - AI Ops", 16, True, 8)
    line(f"Dibuat {date.today().isoformat()}. Data dummy. {len(p)} peserta, {len(e)} transaksi, "
         f"{len(issues)} catatan masalah data.")

    head("Temuan utama")
    line(f"- Skor rata-rata naik {o['kenaikan']} poin ({o['pre']} ke {o['post']}), dari {o['n']} peserta "
         f"dengan skor lengkap. Tingkat hadir {o['persen_hadir']}% dari {o['peserta']} peserta.")
    line(f"- Kenaikan terendah: {low['divisi']} {low['kenaikan']} poin (n={low['n']}; tanpa peserta absen "
         f"{low['kenaikan_tanpa_absen']}). Tertinggi: {high['divisi']} {high['kenaikan']} poin (n={high['n']}).")
    line("- Feedback terbanyak: " + ", ".join(f"{a['tema']} ({a['jumlah']})" for a in t["tema_feedback"][:3]) + ".")
    line(f"- Total pengeluaran {rp(x['total'])}. Per project: "
         + ", ".join(f"{k} {rp(v)}" for k, v in x["per_project"].items()) + ".")
    line("- Per kategori: " + ", ".join(f"{k} {rp(v)}" for k, v in x["per_kategori"].items()) + ".")

    head("Risiko")
    line(f"- Receipt hilang {h['jumlah']} transaksi ({rp(h['nominal'])}), blur {b['jumlah']} ({rp(b['nominal'])}).")
    line(f"- {len(x['anomali'])} transaksi di atas {analyze.ANOMALY_FACTOR}x median kategori, "
         f"{len(x['dugaan_duplikat'])} pasang dugaan duplikat. Periksa dulu: {top}.")
    line(f"- Sampel per divisi kecil (n={min(d['n'] for d in t['per_divisi'])} sampai "
         f"{max(d['n'] for d in t['per_divisi'])}), jangan dipakai menilai kinerja orang.")
    line("- Peserta berstatus absen tetapi punya skor akhir: cara pencatatan kehadiran perlu dicek.")

    head("Rekomendasi use case AI berikutnya (estimasi, berdasarkan asumsi)")
    for i, (name, hours, cost, why) in enumerate(use_cases(h["jumlah"] + b["jumlah"]), 1):
        line(f"{i}. {name}", bold=True)
        line(f"   {why} Dampak: hemat sekitar {hours} jam/bulan (nilai {rp(hours * RATE_PER_HOUR)}). "
             f"Biaya jalan: sekitar {rp(cost)}/bulan.")
    line(f"Asumsi: biaya staf {rp(RATE_PER_HOUR)}/jam; jam hemat dan biaya jalan adalah perkiraan awal, "
         "belum diukur. Sistem ini memakai paket AI gratis (ada kuota); paket berbayar menambah sekitar Rp17.000/bulan. "
         "Biaya pembuatan tidak dihitung.", 8, gap=4)

    head("Keputusan tetap di manusia")
    line("Sistem hanya menandai. Penghapusan data, penolakan klaim, dan penilaian peserta diputuskan orang.")
    return bytes(pdf.output())
