from ibrs.reasoning.prompt_templates import build_root_cause_prompt, build_fix_prompt


def test_root_cause_prompt_contains_error():
    context = {
        "error_message": "TypeError: NoneType has no attribute 'id'",
        "stack_trace": "File app.py, line 5",
        "relevant_code": [{"id": "app.get_user", "source": "def get_user(): ..."}],
        "dependency_context": ["models.User"],
        "execution_flow": ["app.get_user", "models.User.find"],
        "log_patterns": [],
        "affected_files": ["app.py"],
    }
    prompt = build_root_cause_prompt(context)
    assert "TypeError" in prompt
    assert "app.py" in prompt
    assert "get_user" in prompt


def test_root_cause_prompt_includes_code():
    context = {
        "error_message": "KeyError: 'name'",
        "stack_trace": "",
        "relevant_code": [{"id": "utils.process", "source": "def process(data): return data['name']"}],
        "dependency_context": [],
        "execution_flow": [],
        "log_patterns": [],
        "affected_files": ["utils.py"],
    }
    prompt = build_root_cause_prompt(context)
    assert "def process" in prompt


def test_fix_prompt_contains_root_cause():
    prompt = build_fix_prompt(
        root_cause="User.find returns None when user doesn't exist",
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
    assert "User.find returns None" in prompt
    assert "get_user" in prompt
