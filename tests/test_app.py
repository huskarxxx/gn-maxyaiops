import json
import re
from datetime import date
from pathlib import Path

import analyze
import ask
import auth
import settings
from clean import load_all, parse_amount
from mask import has_pii
from report import build_pdf

DATA = Path(__file__).parent.parent / "data"
P, E, I = load_all(DATA / "participants_feedback.csv", DATA / "expenses.csv", today=date(2026, 12, 24))
FACTS = ask.build_facts(P, E, I)


def test_jumlah_baris():
    assert len(P) == 30 and len(E) == 41


def test_total_sama_dengan_hitungan_manual():
    assert analyze.expenses(E)["total"] == int(E["amount_idr"].sum()) == 94_350_000


def test_format_rupiah():
    assert parse_amount("Rp 1.500.000") == 1_500_000
    assert parse_amount("satu juta") is None


def test_skor_tidak_ditebak():
    assert set(P["participant_id"]).isdisjoint({"P998", "P999"})


def test_tidak_ada_data_pribadi_yang_keluar():
    sent = json.dumps(ask.payload("hubungi andi1@example.com / 0812-2121-3982", [], FACTS))
    assert not has_pii(sent)
    for name in P["name"]:
        assert not re.search(rf"\b{name}\b", sent), name
    assert not has_pii(P.to_csv() + E.to_csv() + I.to_csv())


def test_jawaban_bocor_diblokir():
    text, _ = ask.guard("emailnya andi1@example.com", FACTS)
    assert "diblokir" in text


def test_jawaban_ngarang_diberi_peringatan():
    _, warnings = ask.guard("E777 menghabiskan Rp123.456.789", FACTS)
    assert len(warnings) == 2


def test_tanpa_ai_berani_bilang_tidak_tahu():
    assert "tidak tahu" in ask.offline_answer("Siapa presiden?", FACTS)


def test_laporan_satu_halaman():
    assert len(re.findall(rb"/Type /Page\b", build_pdf(P, E, I))) == 1


def test_key_dari_dashboard(tmp_path, monkeypatch):
    monkeypatch.setenv("STATE_DIR", str(tmp_path))
    monkeypatch.delenv("GROQ_API_KEY", raising=False)
    ask.save_key("GROQ_API_KEY", " contoh-key-1234 ")
    assert ask.get_key("GROQ_API_KEY") == "contoh-key-1234"
    assert "contoh" not in ask.hint("GROQ_API_KEY")
    assert (tmp_path / "keys.json").stat().st_mode & 0o077 == 0
    ask.save_key("GROQ_API_KEY", "")
    assert ask.get_key("GROQ_API_KEY") is None


def test_rate_limit_waits_then_retries(monkeypatch):
    class Reply:
        def __init__(self, status):
            self.status_code, self.headers = status, {"retry-after": "2"}

    replies, waits = [Reply(429), Reply(200)], []
    monkeypatch.setattr(ask.requests, "post", lambda *a, **k: replies.pop(0))
    monkeypatch.setattr(ask.time, "sleep", waits.append)
    assert ask._post("u", "k", {}).status_code == 200 and waits == [3.0]


def test_section_explanations_send_no_pii_and_fall_back(monkeypatch):
    root = Path(__file__).parent.parent / "data"
    facts = ask.build_facts(*load_all(root / "participants_feedback.csv", root / "expenses.csv"))
    monkeypatch.setattr(ask, "providers", lambda: [])
    for section in ask.TASKS:
        result = ask.explain(section, facts)
        assert result["source"] == "Tanpa AI"
        assert not any(has_pii(m["content"]) for m in result["sent"])


def test_rupiah_in_answer_is_not_flagged():
    assert ask.guard("Total Rp94.350.000 (IDR 7.500.000)", {"a": 94350000, "b": 7500000})[1] == []


def test_roles_and_admin_settings(tmp_path, monkeypatch):
    assert auth.role_for("a", "u", "a") == "admin"
    assert auth.role_for("u", "u", "a") == "user"
    assert auth.role_for("u", "u", None) == "admin"
    assert auth.role_for("x", "u", "a") is None and auth.role_for("", None, None) is None
    monkeypatch.setenv("STATE_DIR", str(tmp_path))
    assert settings.load() == {"ANOMALY_FACTOR": 2, "DUPLICATE_DAYS": 7}
    settings.save({"ANOMALY_FACTOR": 99, "DUPLICATE_DAYS": 3})
    assert settings.load() == {"ANOMALY_FACTOR": 10, "DUPLICATE_DAYS": 3}


def test_receipt_summary_keeps_missing_and_blurry_apart():
    root = Path(__file__).parent.parent / "data"
    facts = ask.build_facts(*load_all(root / "participants_feedback.csv", root / "expenses.csv"))
    text = ask.section_facts("pengeluaran", facts)["ringkasan_receipt"]
    assert "Receipt hilang: 9 transaksi, Rp14.925.000" in text
    assert "Receipt blur: 11 transaksi, Rp34.400.000" in text
