#!/usr/bin/env python3
"""Compile and run every program of the set rust-grundlagen.

Reads ``programs.json`` beside this file. A program that must run is compiled
with rustc, run and compared with the recorded output; one that must panic
has to end with the panic's exit code and text. A program that must be
refused is compiled and the compiler's answer searched for the recorded error
codes and messages.

``check_lessons.py`` proves that these files are the programs the lessons
show. This script proves what they do, with the rustc on the path: the
workflow installs the version the lessons quote first.

With ``--transcript`` the compiler's answer, the output and the error output
of every program are printed as one JSON line each, to read a lesson's
wording against.

Exit codes: 0 every program does what is recorded, 1 at least one does not
or there is no program to check.
"""
from __future__ import annotations

import concurrent.futures
import json
import pathlib
import subprocess
import sys
import tempfile

HERE = pathlib.Path(__file__).resolve().parent
PANIC_EXIT_CODE = 101


def run(check: dict) -> dict:
    """Compile and run one program; returns its problems and everything it printed."""
    source = HERE / check["file"]
    problems = []
    run_stdout = run_stderr = ""
    with tempfile.TemporaryDirectory() as tmp:
        binary = pathlib.Path(tmp) / "program"
        compiled = subprocess.run(
            ["rustc", "--edition", "2024", "-o", str(binary), str(source)],
            capture_output=True, text=True, timeout=120,
        )
        warnings = compiled.stderr.count("warning:")
        if check["fails"]:
            if compiled.returncode == 0:
                problems.append("compiles, but is recorded as refused")
            for code in check["codes"]:
                if f"error[{code}]" not in compiled.stderr:
                    problems.append(f"error code {code} missing")
            for message in check["messages"]:
                if message not in compiled.stderr:
                    problems.append(f"message missing: {message}")
        elif compiled.returncode != 0:
            problems.append("does not compile")
        else:
            result = subprocess.run([str(binary)], capture_output=True, text=True, timeout=20)
            run_stdout, run_stderr = result.stdout, result.stderr
            if check["stdout"] is not None and result.stdout.rstrip("\n") != check["stdout"]:
                problems.append(f"output {result.stdout.rstrip(chr(10))!r}, expected {check['stdout']!r}")
            if check["panic"]:
                if result.returncode != PANIC_EXIT_CODE:
                    problems.append(f"exit code {result.returncode}, expected the panic code {PANIC_EXIT_CODE}")
                if check["panic"] not in result.stderr:
                    problems.append(f"panic text missing: {check['panic']} (got {result.stderr.strip()!r})")
            elif result.returncode != 0:
                problems.append(f"exit code {result.returncode}: {result.stderr.strip()!r}")
    return {
        "file": check["file"],
        "warnings": warnings,
        "problems": problems,
        "compiler": compiled.stderr,
        "stdout": run_stdout,
        "stderr": run_stderr,
    }


def main(argv: list[str]) -> int:
    checks = json.loads((HERE / "programs.json").read_text(encoding="utf-8"))
    if not checks:
        print("no programs to check: that is a failure, not a pass")
        return 1
    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
        results = list(pool.map(run, checks))
    failed = 0
    for result, check in zip(results, checks):
        kind = "refused" if check["fails"] else ("panics" if check["panic"] else "runs")
        warned = result["warnings"] and not check["fails"]
        note = f", {result['warnings']} warning line(s)" if warned else ""
        print(f"{'FAIL' if result['problems'] else 'ok  '} {result['file']} ({kind}{note})")
        for problem in result["problems"]:
            print(f"       {problem}")
        if result["problems"] or warned:
            print("\n".join("       | " + line for line in result["compiler"].strip().split("\n")[:40]))
        failed += bool(result["problems"])
    if "--transcript" in argv:
        print("TRANSCRIPT-BEGIN")
        for result in results:
            entry = {key: result[key] for key in ("file", "compiler", "stdout", "stderr")}
            print("TRANSCRIPT " + json.dumps(entry, ensure_ascii=False))
        print("TRANSCRIPT-END")
    refused = sum(check["fails"] for check in checks)
    print(f"{len(checks)} programs: {len(checks) - refused} must run, {refused} must be refused; {failed} failed")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
