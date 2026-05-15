from src.llm import MockLLM
from src.messages import user


def test_mock_llm_returns_scripted_responses():
    llm = MockLLM(["one", "two"])

    assert llm.complete([user("hi")]) == "one"
    assert llm.complete([user("again")]) == "two"
    assert llm.complete([user("repeat")]) == "two"
    assert len(llm.calls) == 3
