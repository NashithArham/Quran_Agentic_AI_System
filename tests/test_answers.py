"""Ask the whole app questions, with the API answers replaced by recorded formats.

The structure below matches what the live services returned on 23 December 2026.
"""
import sys
from pathlib import Path

import pytest
import requests

sys.path.insert(0, str(Path(__file__).parents[1]))

from core.supervisor import QuranAppSupervisor

SURAH = {"number": 2, "name": "(Arabic name)", "englishName": "Al-Baqara", "revelationType": "Medinan", "numberOfAyahs": 286}


def verse(number, text):
    return {"text": text, "surah": SURAH, "numberInSurah": number, "juz": 2}


MATCHES = {
    "patience": (18, [verse(45, "And seek help through patience and prayer"), verse(153, "seek help through patience")]),
    "moses": (164, [verse(51, "And [recall] when We made an appointment with Moses for forty nights.")]),
}
TIMES = {"Fajr": "06:29", "Sunrise": "08:16", "Dhuhr": "12:06", "Asr": "13:40", "Maghrib": "15:55", "Isha": "17:42"}


class Reply:
    def __init__(self, data, code=200):
        self.data, self.code = data, code

    def raise_for_status(self):
        if self.code != 200:
            raise requests.HTTPError(f"{self.code} error")

    def json(self):
        return {"code": self.code, "data": self.data}


@pytest.fixture
def ask(monkeypatch):
    calls = []

    def fake_get(url, params=None, timeout=None):
        calls.append(url)
        parts = url.split("/v1/")[1].split("/")
        if parts[0] == "search":
            # The service answers 404 unless the address is search/<word>/all/<translation>.
            if len(parts) == 4 and parts[2] == "all" and parts[1].lower() in MATCHES:
                count, matches = MATCHES[parts[1].lower()]
                return Reply({"count": count, "matches": matches})
            return Reply("Nothing matching your search was found..", 404)
        if parts[0] == "ayah":
            number = int(parts[1].split(":")[1])
            return Reply(verse(number, f"English text of {parts[1]}" if len(parts) == 3 else f"Arabic text of {parts[1]}"))
        if parts[0] == "surah":
            count = {"2": 286, "112": 4}[parts[1]]
            ayahs = [{"text": f"text {n}", "numberInSurah": n} for n in range(1, count + 1)]
            return Reply({"number": int(parts[1]), "name": "(Arabic)", "englishName": f"Chapter {parts[1]}",
                          "revelationType": "Meccan", "numberOfAyahs": count, "ayahs": ayahs})
        if parts[0] == "timingsByCity":
            # City searches return these placeholder coordinates for every city.
            meta = {"latitude": 8.8888888, "longitude": 7.7777777, "timezone": "Europe/Berlin", "method": {"name": "ISNA"}}
            return Reply({"timings": TIMES, "date": {"readable": "23 Dec 2026"}, "meta": meta})
        if parts[0] == "qibla":
            return Reply({"latitude": float(parts[1]), "longitude": float(parts[2]), "direction": 136.68})
        raise AssertionError(f"unexpected request: {url}")

    monkeypatch.setattr(requests, "get", fake_get)
    monkeypatch.setenv("GROQ_API_KEY", "")
    app = QuranAppSupervisor()

    def ask(question):
        return app.process_request(question)

    ask.calls, ask.app = calls, app
    return ask


def test_ayat_al_kursi(ask):
    assert "English text of 2:255" in ask("Show me Ayat al-Kursi")


def test_verse_shows_text_and_translation(ask):
    answer = ask("Show me verse 2:153")
    assert "Arabic text of 2:153" in answer and "English text of 2:153" in answer


def test_travel_dua_is_a_real_supplication(ask):
    assert "English text of 43:13" in ask("What dua should I say before traveling?")


def test_missing_dua_is_admitted(ask):
    answer = ask("What dua should I say before eating dinner?")
    assert "don't have a dua" in answer
    assert ask.calls == []


def test_comparing_chapters(ask):
    answer = ask("Compare verse count between Al-Baqarah and Al-Ikhlas")
    assert "286" in answer and "4" in answer


def test_search_finds_verses(ask):
    answer = ask("Find verses about patience")
    assert "Found 18 verses" in answer and "2:45" in answer


def test_counting_uses_the_total_and_the_english_name(ask):
    answer = ask("How many times is Musa mentioned in the Quran?")
    assert "164" in answer and "moses" in answer.lower()


def test_prayer_times(ask):
    answer = ask("When is Fajr in Berlin?")
    assert "Berlin" in answer and "06:29" in answer


def test_qibla_uses_real_coordinates(ask):
    assert "136.68" in ask("What's the Qibla direction in Berlin?")
    assert ask.calls[-1].endswith("/qibla/52.52/13.405")


def test_unknown_city_is_not_answered_with_london(ask):
    answer = ask("When is Fajr in Atlantis?")
    assert "I don't know Atlantis" in answer
    assert ask.calls == []


@pytest.mark.parametrize(
    "question",
    [
        "What are the Five Pillars of Islam?",
        "What dua should I say before traveling?",
        "When is the next prayer time?",
        "Show me today's prayer schedule",
        "What's the Qibla direction?",
        "Show me verse 2:153",
    ],
)
def test_sample_questions_give_an_answer(ask, question):
    answer = ask(question).lower()
    assert not any(problem in answer for problem in ("error", "apologize", "couldn't", "not found"))


@pytest.mark.parametrize(
    "question, fact",
    [
        ("Show me Ayat al-Kursi", "English text of 2:255"),
        ("Find verses about patience", "seek help through patience"),
        ("How many times is Musa mentioned in the Quran?", "164"),
        ("What dua should I say before traveling?", "English text of 43:13"),
        ("When is Fajr in Berlin?", "06:29"),
        ("What's the Qibla direction in Berlin?", "136.68"),
    ],
)
def test_the_language_model_receives_the_facts(ask, question, fact):
    class RecordingModel:
        prompts = []

        def invoke(self, prompt):
            self.prompts.append(prompt)
            return type("Message", (), {"content": "answer from the model"})()

    model = RecordingModel()
    for agent in ask.app.agents.values():
        agent.llm = model
    assert "answer from the model" in ask(question)
    assert fact in model.prompts[-1]
