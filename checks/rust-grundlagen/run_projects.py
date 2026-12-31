#!/usr/bin/env python3
"""Build the cargo projects the lessons of rust-grundlagen ask the learner to build.

Reads ``projects.json`` beside this file. For each project it does what the
lesson's "Selbst ausprobieren" says: ``cargo new <name>``, the lesson's
program into ``src/main.rs``, ``cargo run``, and compares what the program
prints with the recorded output. Before the program is replaced it checks
what lesson 01 says about a fresh project: the files cargo creates, the
generated program and the line it prints. It also compares ``rustc
--version`` with the version line the lessons quote.

Exit codes: 0 every project behaves as recorded, 1 at least one does not or
there is no project to build, 2 the lessons cannot be read.
"""
from __future__ import annotations

import json
import pathlib
import re
import subprocess
import sys
import tempfile

import check_lessons

HERE = pathlib.Path(__file__).resolve().parent
# The program cargo puts into a fresh project, as lesson 01 shows it.
GENERATED = HERE / "programs" / "01-erste-schritte" / "hallo-welt.rs"
VERSION_LINE = r"{name} \d+\.\d+\.\d+ \([0-9a-f]+ \d{{4}}-\d{{2}}-\d{{2}}\)"
PANIC_EXIT_CODE = 101


def cargo(args: list[str], cwd) -> subprocess.CompletedProcess:
    """Run cargo and return the finished process."""
    return subprocess.run(["cargo", *args], cwd=cwd, capture_output=True, text=True, timeout=300)


def versions(quoted_rustc: str) -> list[str]:
    """What lesson 01 says the two version commands answer."""
    problems = []
    for name in ("rustc", "cargo"):
        line = subprocess.run([name, "--version"], capture_output=True, text=True, timeout=60).stdout.strip()
        print(f"     {name} --version: {line}")
        if not re.fullmatch(VERSION_LINE.format(name=name), line):
            problems.append(f"{name} --version answers {line!r}, not a name and a version number")
        if name == "rustc" and line != quoted_rustc:
            problems.append(f"rustc --version answers {line!r}, the lessons quote {quoted_rustc!r}")
    return problems


def build(project: dict) -> list[str]:
    """Create one project, run the generated program, then the lesson's."""
    problems = []
    with tempfile.TemporaryDirectory() as tmp:
        created = cargo(["new", project["name"]], tmp)
        folder = pathlib.Path(tmp) / project["name"]
        main = folder / "src" / "main.rs"
        if created.returncode != 0 or not main.is_file() or not (folder / "Cargo.toml").is_file():
            return [f"cargo new {project['name']} did not create Cargo.toml and src/main.rs: {created.stderr.strip()!r}"]
        manifest = (folder / "Cargo.toml").read_text(encoding="utf-8")
        for entry in (f'name = "{project["name"]}"', "version = ", "edition = "):
            if entry not in manifest:
                problems.append(f"Cargo.toml has no {entry!r}")
        if main.read_text(encoding="utf-8") != GENERATED.read_text(encoding="utf-8"):
            problems.append("the generated src/main.rs is not the program lesson 01 shows")
        first = cargo(["run"], folder)
        if first.returncode != 0 or first.stdout != "Hello, world!\n":
            problems.append(f"the fresh project prints {first.stdout!r}, lesson 01 says Hello, world!")
        if cargo(["check"], folder).returncode != 0:
            problems.append("cargo check fails on the fresh project")
        main.write_text((HERE / project["file"]).read_text(encoding="utf-8"), encoding="utf-8")
        result = cargo(["run"], folder)
        if result.stdout.rstrip("\n") != project["stdout"]:
            problems.append(f"output {result.stdout.rstrip(chr(10))!r}, expected {project['stdout']!r}")
        # "Unter den Meldungen von cargo": cargo reports before the program prints.
        for report in ("Compiling", "Finished", "Running"):
            if report not in result.stderr:
                problems.append(f"cargo run does not report {report!r}")
        if project["panic"]:
            if result.returncode != PANIC_EXIT_CODE:
                problems.append(f"exit code {result.returncode}, expected the panic code {PANIC_EXIT_CODE}")
            if project["panic"] not in result.stderr:
                problems.append(f"panic text missing: {project['panic']}")
        elif result.returncode != 0:
            problems.append(f"exit code {result.returncode}: {result.stderr.strip()[-400:]!r}")
    return problems


def main() -> int:
    projects = json.loads((HERE / "projects.json").read_text(encoding="utf-8"))
    if not projects:
        print("no projects to build: that is a failure, not a pass")
        return 1
    try:
        quoted_rustc = check_lessons.quoted_rustc(check_lessons.load_lessons(check_lessons.LESSONS_DIR))[0]
    except check_lessons.CannotCheck as error:
        print(f"run_projects: {error}", file=sys.stderr)
        return 2
    failed = 0
    problems = versions(quoted_rustc)
    print(f"{'FAIL' if problems else 'ok  '} the version lines of lesson 01")
    for problem in problems:
        print(f"       {problem}")
    failed += bool(problems)
    for project in projects:
        problems = build(project)
        kind = "panics" if project["panic"] else "runs"
        print(f"{'FAIL' if problems else 'ok  '} {project['lesson']}: cargo new {project['name']} ({kind})")
        for problem in problems:
            print(f"       {problem}")
        failed += bool(problems)
    print(f"{len(projects)} projects and the version lines: {failed} failed")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
