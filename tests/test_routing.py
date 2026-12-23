import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parents[1]))

from agents.islamic_scholar import NO_HADITH_SOURCE
from core.supervisor import QuranAppSupervisor


@pytest.fixture
def supervisor(monkeypatch):
    monkeypatch.setenv("GROQ_API_KEY", "")
    return QuranAppSupervisor()


@pytest.mark.parametrize(
    "question, agent",
    [
        ("When is Fajr in Berlin?", "prayer"),
        ("What's the Qibla direction?", "prayer"),
        ("Show me verse 2:255", "verse"),
        ("What dua should I say before traveling?", "dua"),
        ("Is this food halal?", "scholar"),
        ("Tell me something interesting", "scholar"),
    ],
)
def test_question_goes_to_the_right_agent(supervisor, question, agent):
    assert supervisor.route_request(question) == agent


@pytest.mark.parametrize("question", ["Give me a hadith about patience", "What does Sahih Muslim say about charity?"])
def test_hadith_questions_never_reach_the_model(supervisor, question):
    class ModelMustNotBeCalled:
        def invoke(self, prompt):
            raise AssertionError("the model was asked for a hadith")

    scholar = supervisor.agents["scholar"]
    scholar.llm = ModelMustNotBeCalled()
    assert scholar.process(question, state={}) == NO_HADITH_SOURCE
