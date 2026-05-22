"""
Python REPL tool. Executes code in a subprocess for isolation.
stdout/stderr captured and returned. Hard timeout enforced.
"""
from __future__ import annotations

import subprocess
import sys
import textwrap
from dataclasses import dataclass

TIMEOUT_SECONDS = 15
MAX_OUTPUT_CHARS = 4000


@dataclass
class ReplResult:
    code: str
    output: str
    error: str | None
    timed_out: bool = False


def execute_python(code: str) -> ReplResult:
    safe_code = textwrap.dedent(code).strip()
    try:
        proc = subprocess.run(
            [sys.executable, "-c", safe_code],
            capture_output=True,
            text=True,
            timeout=TIMEOUT_SECONDS,
        )
        stdout = proc.stdout[:MAX_OUTPUT_CHARS]
        stderr = proc.stderr[:MAX_OUTPUT_CHARS] if proc.returncode != 0 else None
        return ReplResult(code=safe_code, output=stdout, error=stderr)

    except subprocess.TimeoutExpired:
        return ReplResult(
            code=safe_code,
            output="",
            error=f"Execution timed out after {TIMEOUT_SECONDS}s.",
            timed_out=True,
        )
    except Exception as exc:
        return ReplResult(code=safe_code, output="", error=str(exc))
