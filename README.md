# Quran assistant

A chat app that sends each question to one of four agents: Quran verses, prayer times, supplications or
general knowledge. Verses and prayer times come from public APIs, and a language model on Groq phrases the
answer.

This was an assessment project, built in August 2025 with AI coding tools.

## How it works

```mermaid
flowchart LR
    Q[Question] --> S[Supervisor<br>keyword scoring]
    S --> V[Verse finder] --> A1[Al-Quran Cloud API]
    S --> P[Prayer assistant] --> A2[Aladhan API]
    S --> D[Dua helper] --> A1
    S --> I[Islamic scholar]
    V & P & D & I --> L[Language model on Groq] --> R[Answer]
```

1. The [supervisor](core/supervisor.py) scores the question against weighted keyword patterns and picks an
   agent. No language model is needed for this step, so it's fast and easy to test.
2. The agent fetches its data: a verse with translation, prayer times for a city, or the Qibla direction.
3. The language model gets that data in its prompt and writes the answer. Without a Groq key, the app shows
   the data directly.

| Agent | Source |
|---|---|
| Verse finder | [Al-Quran Cloud](https://alquran.cloud/api) |
| Prayer assistant | [Aladhan](https://aladhan.com/prayer-times-api) |
| Dua helper | A list of supplications in the Quran, with text from Al-Quran Cloud |
| Islamic scholar | The language model's own knowledge |

## Limits

- **No hadith.** The app isn't connected to a hadith collection yet. It says so when asked, and the model is
  told not to quote any, because a made-up hadith would be worse than none.
- **General answers have no source.** The scholar agent relies on the language model and can be wrong.
  Please check religious questions with a qualified person.
- **The dua helper knows 12 verses.** Supplications from hadith, such as those for eating or sleeping, are
  missing.
- **Counting covers the English translation.** "How often is Musa mentioned?" gives the number of verses that
  contain "Moses", which isn't the same as counting the Arabic text.
- **Keyword routing is simple.** Unusual wording can send a question to the wrong agent.
- **Prayer times and Qibla work for a fixed list of cities.** Without a city, the app uses London. If it doesn't
  know the city, it says so.

Next steps: connect a hadith API, and compare the keyword routing with a language model on a set of labelled
questions.

## Run it yourself

You need Python 3.11 or newer and a [Groq API key](https://console.groq.com/keys).

```bash
pip install -r requirements.txt
cp .env.example .env          # then add your key
streamlit run app.py          # web app
python main.py                # or in the terminal
pytest                        # tests, no key needed
```

Set `GROQ_MODEL` in `.env` to use a different model.
