from __future__ import annotations


def build_root_cause_prompt(context: dict) -> str:
    code_sections: list[str] = []
    for item in context.get("relevant_code", []):
        code_sections.append(f"### {item['id']}\n```python\n{item['source']}\n```")
    code_block = "\n\n".join(code_sections) if code_sections else "No code retrieved."

    deps = ", ".join(context.get("dependency_context", [])) or "None identified"
    flow = " -> ".join(context.get("execution_flow", [])) or "None traced"

    log_lines: list[str] = []
    for lp in context.get("log_patterns", []):
        log_lines.append(f"- [{lp.get('level', '?')}] {lp.get('pattern', lp.get('node', ''))}")
    log_block = "\n".join(log_lines) if log_lines else "No relevant log patterns."

    files = ", ".join(context.get("affected_files", [])) or "Unknown"

    return f"""You are a senior software engineer performing root cause analysis.

## Error
{context.get('error_message', 'No error message provided.')}

## Stack Trace
{context.get('stack_trace', 'No stack trace available.')}

## Relevant Code
{code_block}

## Dependency Context
{deps}

## Execution Flow
{flow}

## Log Patterns
{log_block}

## Affected Files
{files}

## Instructions
1. Analyze the error in the context of the code, dependencies, and execution flow.
2. Identify the root cause — explain exactly what goes wrong and why.
3. List every function and module involved in the failure chain.
4. Provide your reasoning step by step.

Respond in this JSON format:
{{
    "root_cause": "Clear explanation of the root cause",
    "reasoning_chain": ["Step 1: ...", "Step 2: ...", "Step 3: ..."],
    "affected_functions": ["module.function1", "module.function2"],
    "affected_files": ["file1.py", "file2.py"],
    "severity": "critical|high|medium|low"
}}"""


def build_fix_prompt(root_cause: str, context: dict) -> str:
    code_sections: list[str] = []
    for item in context.get("relevant_code", []):
        code_sections.append(f"### {item['id']}\n```python\n{item['source']}\n```")
    code_block = "\n\n".join(code_sections) if code_sections else "No code available."

    files = ", ".join(context.get("affected_files", [])) or "Unknown"

    return f"""You are a senior software engineer generating a bug fix.

## Root Cause
{root_cause}

## Relevant Code
{code_block}

## Affected Files
{files}

## Instructions
1. Generate a minimal fix that addresses the root cause.
2. Show the fix as a unified diff patch.
3. Explain why this fix is correct.
4. Note any side effects or risks.

Respond in this JSON format:
{{
    "suggested_fix": "Brief description of the fix",
    "fix_patch": "unified diff patch",
    "explanation": "Why this fix is correct",
    "side_effects": ["potential side effect 1"],
    "confidence": 0.0-1.0
}}"""
