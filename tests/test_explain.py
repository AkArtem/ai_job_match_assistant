from types import SimpleNamespace
import pytest
from src.generation.explain import MatchExplanation, explain_match
from src.matching.profile import MY_PROFILE

JOB = {"id": "t1", "title": "Data Analyst", "required_skills": ["SQL"], "min_german": None}

class FakeClient:
    def __init__(self, results):
        self.results = results
        self.calls = 0
        self.prompts = []
        self.models = self

    def generate_content(self, model, contents, config):
        self.prompts.append(contents)
        self.calls += 1
        result = self.results[self.calls - 1]
        if isinstance(result, Exception):
            raise result
        return SimpleNamespace(parsed=result)

def test_explain_returns_result():
    result = MatchExplanation(match_score=70, matching_skills=["SQL"], skill_gaps=[], summary="ok")
    fake = FakeClient([result])

    assert explain_match(MY_PROFILE, JOB, client=fake).match_score == 70

def test_explain_retries_after_errors(monkeypatch):
    monkeypatch.setattr("src.generation.explain.time.sleep", lambda s: None)
    result = MatchExplanation(match_score=70, matching_skills=["SQL"], skill_gaps=[], summary="ok")
    fake = FakeClient([Exception("fail"), Exception("fail"), result])

    assert explain_match(MY_PROFILE, JOB, client=fake).match_score == 70
    assert fake.calls == 3

def test_explain_raises_after_three_errors(monkeypatch):
    monkeypatch.setattr("src.generation.explain.time.sleep", lambda s: None)
    fake = FakeClient([Exception("fail"), Exception("fail"), Exception("fail")])

    with pytest.raises(Exception):
        explain_match(MY_PROFILE, JOB, client=fake)
    assert fake.calls == 3

def test_prompt_wraps_posting_and_marks_not_stated():
    result = MatchExplanation(match_score=70, matching_skills=["SQL"], skill_gaps=[], summary="ok")
    fake = FakeClient([result])
    explain_match(MY_PROFILE, JOB, client=fake)

    assert "<job_posting>" in fake.prompts[0]
    assert "Required German: not stated" in fake.prompts[0]