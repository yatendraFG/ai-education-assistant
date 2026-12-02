
import os
from types import SimpleNamespace
from unittest.mock import Mock

import pytest

# Dummy key: tests must never call the real Groq API
os.environ.setdefault("GROQ_API_KEY", "test-key-not-real")

import router


@pytest.mark.parametrize(
    "category, expected_chain",
    [
        ("python", "python_chain"),
        ("sql", "sql_chain"),
        ("ml", "ml_chain"),
        ("ds", "ds_chain"),
        ("general", "general_chain"),
    ],
)
def test_question_routing(monkeypatch, category, expected_chain):

    question = "Explain this topic"

    # Mock router classification
    monkeypatch.setattr(
        router.router_chain,
        "invoke",
        Mock(return_value=category)
    )

    # Mock all educational chains
    for chain_name in [
        "python_chain",
        "sql_chain",
        "ml_chain",
        "ds_chain",
        "general_chain",
    ]:
        monkeypatch.setattr(
            getattr(router, chain_name),
            "invoke",
            Mock(return_value=SimpleNamespace(
                content="Mock AI response"
            ))
        )

    # Execute routing function
    result = router.route_question(question)

    # Check response
    assert result == "Mock AI response"

    # Verify correct chain was selected
    selected_chain = getattr(router, expected_chain)

    selected_chain.invoke.assert_called_once_with({
        "question": question
    })


def test_empty_question_input():

    # This checks the router's input validation.
    # Currently the implementation has no explicit validation,
    # so this test documents a requirement to implement next.

    with pytest.raises(ValueError):
        router.route_question("")
