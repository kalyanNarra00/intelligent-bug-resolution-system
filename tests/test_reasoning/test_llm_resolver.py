import json
from unittest.mock import MagicMock, patch

from ibrs.reasoning.llm_resolver import LLMResolver
from ibrs.models import BugReport


def _mock_anthropic_response(content: str):
    mock_msg = MagicMock()
    mock_block = MagicMock()
    mock_block.text = content
    mock_msg.content = [mock_block]
    return mock_msg


def test_resolve_returns_resolution():
    mock_response = _mock_anthropic_response(json.dumps({
        "root_cause": "User.find returns None",
        "reasoning_chain": ["Step 1: get_user calls User.find", "Step 2: find returns None"],
        "affected_functions": ["app.get_user"],
        "affected_files": ["app.py"],
        "severity": "high",
    }))

    with patch("ibrs.reasoning.llm_resolver.anthropic") as mock_anthropic:
        mock_client = MagicMock()
        mock_client.messages.create.return_value = mock_response
        mock_anthropic.Anthropic.return_value = mock_client

        resolver = LLMResolver(api_key="test-key")
        context = {
            "error_message": "TypeError: NoneType has no attribute 'id'",
            "stack_trace": "File app.py, line 5",
            "relevant_code": [{"id": "app.get_user", "source": "def get_user(): ..."}],
            "dependency_context": [],
            "execution_flow": [],
            "log_patterns": [],
            "affected_files": ["app.py"],
        }
        bug = BugReport(
            title="NoneType error",
            error_message="TypeError: NoneType has no attribute 'id'",
        )

        resolution = resolver.analyze_root_cause(bug, context)
        assert resolution.root_cause == "User.find returns None"
        assert len(resolution.reasoning_chain) == 2
        assert resolution.bug_id == bug.id


def test_generate_fix():
    mock_response = _mock_anthropic_response(json.dumps({
        "suggested_fix": "Add null check",
        "fix_patch": "--- a/app.py\n+++ b/app.py\n@@ -4 +4 @@\n+    if user is None: raise ValueError",
        "explanation": "Prevents NoneType access",
        "side_effects": [],
        "confidence": 0.85,
    }))

    with patch("ibrs.reasoning.llm_resolver.anthropic") as mock_anthropic:
        mock_client = MagicMock()
        mock_client.messages.create.return_value = mock_response
        mock_anthropic.Anthropic.return_value = mock_client

        resolver = LLMResolver(api_key="test-key")
        resolution = resolver.generate_fix(
            bug_id="bug-123",
            root_cause="User.find returns None",
            context={
                "error_message": "TypeError",
                "relevant_code": [{"id": "app.get_user", "source": "def get_user(): ..."}],
                "affected_files": ["app.py"],
                "stack_trace": "",
                "dependency_context": [],
                "execution_flow": [],
                "log_patterns": [],
            },
        )
        assert resolution.suggested_fix == "Add null check"
        assert resolution.confidence_score == 85.0
