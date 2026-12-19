"""Shared graders and tool-schema helpers used by every task category."""
import os
import re
import subprocess
import tempfile


def extract_code(text):
    """Return the longest fenced Python block, or the raw text if none is present."""
    blocks = re.findall(r"```(?:python|py)?\s*\n(.*?)```", text or "", re.S)
    if blocks:
        return max(blocks, key=len)
    return text or ""


def final_answer(text):
    """Return the last ANSWER: line, with surrounding markdown asterisks stripped."""
    matches = re.findall(r"ANSWER:\s*(.+)", text or "")
    if not matches:
        return None
    return matches[-1].strip().strip("*").strip()


def run_tests(code, tests, timeout=20):
    """Run extracted model code plus the task's unit tests in a temp directory."""
    with tempfile.TemporaryDirectory() as tmpdir:
        script_path = os.path.join(tmpdir, "t.py")
        with open(script_path, "w") as script:
            script.write(code + "\n\n" + tests + "\nprint('ALL_TESTS_PASSED')\n")
        try:
            result = subprocess.run(
                ["python3", script_path],
                capture_output=True,
                text=True,
                timeout=timeout,
                cwd=tmpdir,
            )
        except subprocess.TimeoutExpired:
            return False, "timeout"
        passed = result.returncode == 0 and "ALL_TESTS_PASSED" in result.stdout
        return passed, (result.stderr or result.stdout)[-400:]


def check_reasoning(task, text):
    """Grade a reasoning reply against the task's expected ANSWER line."""
    answer = final_answer(text)
    if answer is None:
        return False, "no ANSWER line"
    if task["kind"] == "number":
        numbers = re.findall(r"-?\d[\d,]*\.?\d*", answer)
        if not numbers:
            return False, "no number"
        try:
            value = float(numbers[0].replace(",", ""))
        except:
            return False, "parse"
        return abs(value - float(task["expected"])) < 0.005, f"got {answer}"
    normalize = lambda s: re.sub(r"[^a-z0-9 -]", "", s.lower()).split()
    return normalize(answer) == normalize(task["expected"]), f"got {answer}"


def fn(name, desc, props, req):
    """Build one OpenAI-style function tool definition."""
    return {
        "type": "function",
        "function": {
            "name": name,
            "description": desc,
            "parameters": {
                "type": "object",
                "properties": props,
                "required": req,
            },
        },
    }
