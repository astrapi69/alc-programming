#!/usr/bin/env python3
"""Tie the Rust programs under this folder to the lessons of rust-grundlagen.

The folder holds the programs of the set as files and what each must do
(``programs.json``, ``projects.json``); ``run_programs.py`` and
``run_projects.py`` compile and run them. That says something about the
lessons only while the files are the programs the lessons show. This check
reads the lessons and fails when the two have moved apart:

* every Rust block of a theory step, every code card and every passage of a
  reading exercise is one of the lesson's program files, as it stands or, for
  a fragment, put into ``fn main``;
* a code card's ``expected_output`` is the output recorded for its program;
* the lines of a puzzle, a gap filled with its first answer and a corrected
  line stand in a program of the lesson that runs;
* every lesson has one cargo project: a theory step names ``cargo new
  <name>``, and the step that shows the project's program shows the recorded
  output;
* ``programs.json`` and the files agree, every entry says what to look for,
  and the lessons quote one rustc version.

A program file that no lesson shows whole is a variant: a program of the
lesson with one change, which the lesson describes in words (what the
compiler answers without ``mut``). No rule ties such a sentence to its
variant. Whoever changes one reads the other, with the compiler's own words
from ``run_programs.py --transcript``.

Usage:
    python3 checks/rust-grundlagen/check_lessons.py
    python3 checks/rust-grundlagen/check_lessons.py --self-test
    python3 checks/rust-grundlagen/check_lessons.py --rust-version

``--self-test`` plants one fault per rule in a small lesson of its own and
fails unless each is found. ``--rust-version`` prints the version number the
lessons quote, for the workflow that installs it.

Exit codes: 0 in line, 1 findings, 2 the check cannot run (no lessons, an
unreadable file): that is never a pass.
"""
from __future__ import annotations

import copy
import json
import re
import sys
import tempfile
from dataclasses import dataclass, field
from pathlib import Path

HERE = Path(__file__).resolve().parent
LESSONS_DIR = HERE.parents[1] / "sets" / "de" / "rust-grundlagen" / "lessons"

RUST_BLOCK = re.compile(r"```rust\n(.*?)\n```", re.S)
TEXT_BLOCK = re.compile(r"```text\n(.*?)\n```", re.S)
RUSTC_LINE = re.compile(r"rustc (\d+\.\d+\.\d+) \([0-9a-f]+ \d{4}-\d{2}-\d{2}\)")
READING = "ext:al-reading-comprehension"
PARSONS = "ext:al-parsons"
CORRECTION = "ext:al-error-correction"
ENTRY_FIELDS = {"file": str, "stdout": (str, type(None)), "fails": bool, "codes": list, "messages": list, "panic": (str, type(None))}
PROJECT_FIELDS = {"lesson": str, "name": str, "file": str, "stdout": str, "panic": (str, type(None))}


class CannotCheck(Exception):
    """The lessons or the records are missing or unreadable."""


@dataclass
class Records:
    """What the folder holds: the entries of both JSON files and the program files."""

    programs: list[dict]
    projects: list[dict]
    sources: dict[str, str]


@dataclass
class Report:
    """The findings of one run and what the run looked at."""

    findings: list[str] = field(default_factory=list)
    lessons: int = 0
    blocks: int = 0
    cards: int = 0
    passages: int = 0
    exercise_lines: int = 0
    shown_files: set[str] = field(default_factory=set)


def wrapped(code: str) -> str:
    """A fragment put into ``fn main``, the way the program file holds it."""
    body = "\n".join(("    " + line) if line else line for line in code.split("\n"))
    return "fn main() {\n" + body + "\n}"


def squash(text: str) -> str:
    """Whitespace collapsed, so a line matches its indented form in a program."""
    return re.sub(r"\s+", " ", text).strip()


def strings(node) -> list[str]:
    """Every string value below ``node``."""
    if isinstance(node, str):
        return [node]
    if isinstance(node, dict):
        node = list(node.values())
    if isinstance(node, list):
        return [text for value in node for text in strings(value)]
    return []


def _read_json(path: Path):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError) as error:
        raise CannotCheck(f"cannot read {path}: {error}") from error


def _shaped(entries, fields: dict, name: str) -> list[dict]:
    if not isinstance(entries, list) or not entries:
        raise CannotCheck(f"{name} holds no entries")
    for entry in entries:
        if not isinstance(entry, dict) or set(entry) != set(fields):
            raise CannotCheck(f"{name}: an entry does not have exactly the fields {sorted(fields)}: {entry!r}")
        for key, kind in fields.items():
            if not isinstance(entry[key], kind):
                raise CannotCheck(f"{name}: {key} of {entry.get('file', entry)!r} has the wrong type")
    return entries


def load_lessons(lessons_dir: Path) -> list[dict]:
    """The lessons of the set, in file order. Raises CannotCheck without any."""
    paths = sorted(lessons_dir.glob("*.json"))
    if not paths:
        raise CannotCheck(f"no lesson files under {lessons_dir}")
    lessons = [_read_json(path) for path in paths]
    for path, lesson in zip(paths, lessons):
        if not isinstance(lesson, dict) or lesson.get("id") != path.stem:
            raise CannotCheck(f"{path}: the lesson's id is not its file name")
    return lessons


def load_records(folder: Path) -> Records:
    """Both JSON files and every program file below ``folder``."""
    programs = _shaped(_read_json(folder / "programs.json"), ENTRY_FIELDS, "programs.json")
    projects = _shaped(_read_json(folder / "projects.json"), PROJECT_FIELDS, "projects.json")
    sources = {}
    for path in sorted((folder / "programs").glob("*/*.rs")):
        try:
            sources[path.relative_to(folder).as_posix()] = path.read_text(encoding="utf-8")
        except (OSError, ValueError) as error:
            raise CannotCheck(f"cannot read {path}: {error}") from error
    if not sources:
        raise CannotCheck(f"no program files under {folder / 'programs'}")
    return Records(programs, projects, sources)


def quoted_rustc(lessons: list[dict]) -> tuple[str, str]:
    """(version line, version number) of the one rustc version the lessons quote."""
    found = {match.group(0): match.group(1) for text in strings(lessons) for match in RUSTC_LINE.finditer(text)}
    if len(found) != 1:
        lines = ", ".join(sorted(found)) or "none"
        raise CannotCheck(f"the lessons must quote exactly one rustc version line, found: {lines}")
    return next(iter(found.items()))


def _lesson_of(file: str) -> str:
    parts = file.split("/")
    return parts[1] if len(parts) == 3 and parts[0] == "programs" else ""


def _record_findings(records: Records, lesson_ids: set[str]) -> list[str]:
    """Where ``programs.json`` and the program files disagree or say too little."""
    found = []
    seen = set()
    for entry in records.programs:
        file = entry["file"]
        if file in seen:
            found.append(f"programs.json names {file} twice")
        seen.add(file)
        if file not in records.sources:
            found.append(f"programs.json names {file}, which is not a program file")
        if _lesson_of(file) not in lesson_ids:
            found.append(f"{file}: its folder is not a lesson of the set")
        if entry["fails"] and not entry["codes"] and not entry["messages"]:
            found.append(f"{file}: recorded as refused, but with no error code and no message to look for")
        if not entry["fails"] and entry["stdout"] is None and entry["panic"] is None:
            found.append(f"{file}: recorded as running, but with neither an output nor a panic to look for")
    found.extend(f"{file} has no entry in programs.json" for file in records.sources if file not in seen)
    return found


def _holder(code: str, files: dict[str, str]) -> str | None:
    """The program file that holds ``code`` as it stands or put into ``fn main``."""
    for file, source in files.items():
        if source in (code + "\n", wrapped(code) + "\n"):
            return file
    return None


def _exercise_line(exercise: dict) -> tuple[str, str] | None:
    """(what it is, the line) for an exercise built from a line of a program."""
    kind = exercise.get("type")
    payload = exercise.get("ext_payload") or {}
    if kind == PARSONS:
        return "the puzzle's lines", " ".join(line["code"] for line in payload["lines"])
    if kind == CORRECTION:
        tokens = list(payload["tokens"])
        tokens[payload["error_index"]] = payload["accept"][0]
        return "the corrected line", " ".join(tokens)
    if kind == "cloze":
        line = exercise["sentence"]
        for blank in exercise["blanks"]:
            line = line.replace("___", blank["accept"][0], 1)
        return "the gap filled with its first answer", line
    return None


def _lesson_findings(lesson: dict, records: Records, report: Report) -> None:
    """One lesson's shown programs, card outputs and exercise lines."""
    lesson_id = lesson["id"]
    entries = {entry["file"]: entry for entry in records.programs if _lesson_of(entry["file"]) == lesson_id}
    files = {file: records.sources[file] for file in entries if file in records.sources}
    running = [squash(source) for file, source in files.items() if not entries[file]["fails"]]

    def shown(where: str, code: str) -> str | None:
        file = _holder(code, files)
        if file is None:
            report.findings.append(f"{lesson_id}: {where}: no program file of the lesson holds this program")
        else:
            report.shown_files.add(file)
        return file

    for step in lesson.get("steps", []):
        if step.get("type") == "theory":
            for number, block in enumerate(RUST_BLOCK.findall(step.get("body", "")), start=1):
                report.blocks += 1
                shown(f"step {step['id']}, Rust block {number}", block)
            continue
        exercise = step.get("exercise") or {}
        if exercise.get("type") == READING:
            report.passages += 1
            shown(f"exercise {exercise['id']}, passage", exercise["ext_payload"]["passage"])
        line = _exercise_line(exercise)
        if line is not None:
            report.exercise_lines += 1
            if not any(squash(line[1]) in source for source in running):
                report.findings.append(
                    f"{lesson_id}: exercise {exercise['id']}: {line[0]} do not stand in a program of the lesson that runs"
                )
    for card in lesson.get("cards", []):
        if "code_snippet" not in card:
            continue
        report.cards += 1
        if card.get("code_language") != "rust":
            report.findings.append(f"{lesson_id}: card {card['id']}: its code is not marked as Rust")
            continue
        file = shown(f"card {card['id']}", card["code_snippet"])
        if file is not None and card.get("expected_output") != entries[file]["stdout"]:
            report.findings.append(
                f"{lesson_id}: card {card['id']}: expected_output is not the output recorded for {file}"
            )


def _project_findings(lesson: dict, records: Records) -> list[str]:
    """The one cargo project of a lesson against the lesson and its program's entry."""
    lesson_id = lesson["id"]
    projects = [project for project in records.projects if project["lesson"] == lesson_id]
    if len(projects) != 1:
        return [f"{lesson_id}: projects.json holds {len(projects)} projects for this lesson, expected one"]
    project = projects[0]
    name, file = project["name"], project["file"]
    entry = next((entry for entry in records.programs if entry["file"] == file), None)
    if entry is None or file not in records.sources or _lesson_of(file) != lesson_id or entry["fails"]:
        return [f"{lesson_id}: project {name}: {file} is not a program of the lesson that runs"]
    found = []
    if (project["stdout"], project["panic"]) != (entry["stdout"], entry["panic"]):
        found.append(f"{lesson_id}: project {name}: its output or panic is not the one recorded for {file}")
    source = records.sources[file]
    bodies = [step.get("body", "") for step in lesson.get("steps", []) if step.get("type") == "theory"]
    if not any(f"`cargo new {name}`" in body for body in bodies):
        found.append(f"{lesson_id}: project {name}: no theory step names `cargo new {name}`")
    showing = [body for body in bodies if any(source == block + "\n" for block in RUST_BLOCK.findall(body))]
    if not any(project["stdout"] in TEXT_BLOCK.findall(body) for body in showing):
        found.append(f"{lesson_id}: project {name}: no step that shows its program shows the recorded output")
    return found


def check(lessons: list[dict], records: Records) -> Report:
    """Every rule of this check over the lessons and the records."""
    report = Report(lessons=len(lessons))
    lesson_ids = {lesson["id"] for lesson in lessons}
    report.findings.extend(_record_findings(records, lesson_ids))
    for lesson in lessons:
        _lesson_findings(lesson, records, report)
        report.findings.extend(_project_findings(lesson, records))
    for project in records.projects:
        if project["lesson"] not in lesson_ids:
            report.findings.append(f"projects.json: project {project['name']} belongs to no lesson of the set")
    try:
        quoted_rustc(lessons)
    except CannotCheck as error:
        report.findings.append(str(error))
    return report


def summary(report: Report, records: Records) -> str:
    """What the run looked at, so that an empty run does not read like a clean one."""
    shown = report.blocks + report.cards + report.passages
    files = len(records.sources)
    return (
        f"{report.lessons} lessons: {shown} shown programs ({report.blocks} Rust blocks, {report.cards} code cards, "
        f"{report.passages} passages) are {len(report.shown_files)} of the {files} program files, "
        f"{files - len(report.shown_files)} files are variants; {report.exercise_lines} exercise lines; "
        f"{len(records.projects)} projects; {len(report.findings)} finding(s)"
    )


# --- self-test -------------------------------------------------------------

_SAMPLE_PROGRAM = 'fn main() {\n    let mut zahl = 1;\n    zahl += 2;\n    println!("Zahl: {zahl}");\n}'
_SAMPLE_BODY = (
    "```rust\n" + _SAMPLE_PROGRAM + "\n```\n\nSeine Ausgabe:\n\n```text\nZahl: 3\n```\n\n"
    "Lege ein Projekt an: `cargo new probe`. `rustc --version` antwortet `rustc 1.2.3 (0a1b2c3d4 2026-01-02)`."
)


def _sample() -> tuple[list[dict], Records]:
    """One small lesson that uses every rule, and records that are in line with it."""
    lesson = {
        "id": "01-probe",
        "cards": [
            {"id": "karte", "code_snippet": 'println!("{}", 1 + 1);', "code_language": "rust", "expected_output": "2"}
        ],
        "steps": [
            {"id": "artefakt", "type": "theory", "body": _SAMPLE_BODY},
            {"id": "lesen", "type": "exercise", "exercise": {"id": "lesen", "type": READING, "ext_payload": {"passage": _SAMPLE_PROGRAM}}},
            {
                "id": "puzzle",
                "type": "exercise",
                "exercise": {
                    "id": "puzzle",
                    "type": PARSONS,
                    "ext_payload": {"lines": [{"code": "let mut zahl = 1;", "indent": 0}, {"code": "zahl += 2;", "indent": 0}]},
                },
            },
            {
                "id": "gap",
                "type": "exercise",
                "exercise": {"id": "gap", "type": "cloze", "sentence": "let ___ zahl = 1;", "blanks": [{"accept": ["mut"]}]},
            },
            {
                "id": "korrektur",
                "type": "exercise",
                "exercise": {
                    "id": "korrektur",
                    "type": CORRECTION,
                    "ext_payload": {"tokens": ["zahl", "-=", "2;"], "error_index": 1, "accept": ["+="]},
                },
            },
        ],
    }
    programs = [
        {"file": "programs/01-probe/artefakt.rs", "stdout": "Zahl: 3", "fails": False, "codes": [], "messages": [], "panic": None},
        {"file": "programs/01-probe/card-karte.rs", "stdout": "2", "fails": False, "codes": [], "messages": [], "panic": None},
        {"file": "programs/01-probe/ohne-mut.rs", "stdout": None, "fails": True, "codes": ["E0384"], "messages": [], "panic": None},
    ]
    projects = [{"lesson": "01-probe", "name": "probe", "file": "programs/01-probe/artefakt.rs", "stdout": "Zahl: 3", "panic": None}]
    sources = {
        "programs/01-probe/artefakt.rs": _SAMPLE_PROGRAM + "\n",
        "programs/01-probe/card-karte.rs": wrapped('println!("{}", 1 + 1);') + "\n",
        "programs/01-probe/ohne-mut.rs": _SAMPLE_PROGRAM.replace("let mut", "let") + "\n",
    }
    return [lesson], Records(programs, projects, sources)


def _exercise(lessons: list[dict], step_id: str) -> dict:
    return next(step["exercise"] for step in lessons[0]["steps"] if step["id"] == step_id)


def _set_body(lessons: list[dict], old: str, new: str) -> None:
    lessons[0]["steps"][0]["body"] = lessons[0]["steps"][0]["body"].replace(old, new)


def _faults() -> list[tuple[str, object, str]]:
    """(what is planted, how, a part of the finding it must cause)."""

    def block(lessons, records):
        _set_body(lessons, "zahl += 2;", "zahl += 3;")

    def passage(lessons, records):
        _exercise(lessons, "lesen")["ext_payload"]["passage"] += "\n"

    def card(lessons, records):
        lessons[0]["cards"][0]["code_snippet"] = 'println!("{}", 2 + 2);'

    def card_output(lessons, records):
        lessons[0]["cards"][0]["expected_output"] = "3"

    def card_language(lessons, records):
        lessons[0]["cards"][0]["code_language"] = "python"

    def puzzle(lessons, records):
        _exercise(lessons, "puzzle")["ext_payload"]["lines"][1]["code"] = "zahl -= 2;"

    def gap(lessons, records):
        _exercise(lessons, "gap")["blanks"][0]["accept"] = ["const", "mut"]

    def correction(lessons, records):
        _exercise(lessons, "korrektur")["ext_payload"]["accept"] = ["*="]

    def line_of_refused_program(lessons, records):
        _exercise(lessons, "gap")["sentence"] = "___ zahl = 1;"
        _exercise(lessons, "gap")["blanks"][0]["accept"] = ["let"]

    def no_project(lessons, records):
        records.projects[0]["lesson"] = "02-fehlt"

    def project_of_refused_program(lessons, records):
        records.projects[0]["file"] = "programs/01-probe/ohne-mut.rs"

    def project_output(lessons, records):
        records.projects[0]["stdout"] = "Zahl: 4"

    def project_name(lessons, records):
        records.projects[0]["name"] = "anders"

    def project_output_not_shown(lessons, records):
        _set_body(lessons, "```text\nZahl: 3\n```", "```text\nZahl: 3\nEnde\n```")

    def stray_file(lessons, records):
        records.sources["programs/01-probe/neu.rs"] = "fn main() {}\n"

    def missing_file(lessons, records):
        del records.sources["programs/01-probe/ohne-mut.rs"]

    def twice(lessons, records):
        records.programs.append(copy.deepcopy(records.programs[2]))

    def foreign_folder(lessons, records):
        records.programs[2]["file"] = "programs/09-fremd/ohne-mut.rs"
        records.sources["programs/09-fremd/ohne-mut.rs"] = records.sources.pop("programs/01-probe/ohne-mut.rs")

    def refused_says_nothing(lessons, records):
        records.programs[2]["codes"] = []

    def running_says_nothing(lessons, records):
        records.programs[1]["stdout"] = None
        lessons[0]["cards"][0].pop("expected_output")

    def no_version(lessons, records):
        _set_body(lessons, "rustc 1.2.3 (0a1b2c3d4 2026-01-02)", "eine Versionszeile")

    def two_versions(lessons, records):
        lessons[0]["cards"][0]["notes"] = "rustc 1.2.4 (0a1b2c3d5 2026-02-03)"

    return [
        ("a changed Rust block", block, "step artefakt, Rust block 1: no program file"),
        ("a changed passage", passage, "exercise lesen, passage: no program file"),
        ("a changed code card", card, "card karte: no program file"),
        ("a card output that is not the recorded one", card_output, "card karte: expected_output is not"),
        ("a code card in another language", card_language, "card karte: its code is not marked as Rust"),
        ("a puzzle line of no program", puzzle, "exercise puzzle: the puzzle's lines do not stand"),
        ("a gap whose first answer is in no program", gap, "exercise gap: the gap filled with its first answer"),
        ("a correction that is in no program", correction, "exercise korrektur: the corrected line"),
        ("a gap that stands only in a refused program", line_of_refused_program, "exercise gap: the gap filled"),
        ("a lesson without a project", no_project, "holds 0 projects for this lesson"),
        ("a project of another lesson", no_project, "project probe belongs to no lesson"),
        ("a project built from a refused program", project_of_refused_program, "is not a program of the lesson that runs"),
        ("a project output that is not the recorded one", project_output, "its output or panic is not the one recorded"),
        ("a project name the lesson does not use", project_name, "names `cargo new anders`"),
        ("a recorded output the lesson does not show", project_output_not_shown, "shows the recorded output"),
        ("a program file without an entry", stray_file, "neu.rs has no entry in programs.json"),
        ("an entry without a program file", missing_file, "ohne-mut.rs, which is not a program file"),
        ("an entry named twice", twice, "names programs/01-probe/ohne-mut.rs twice"),
        ("a program in a folder that is no lesson", foreign_folder, "its folder is not a lesson of the set"),
        ("a refused program with nothing to look for", refused_says_nothing, "no error code and no message"),
        ("a running program with nothing to look for", running_says_nothing, "neither an output nor a panic"),
        ("no rustc version line", no_version, "exactly one rustc version line, found: none"),
        ("two rustc version lines", two_versions, "exactly one rustc version line, found: rustc 1.2.3"),
    ]


def _refuses(action) -> bool:
    try:
        action()
    except CannotCheck:
        return True
    return False


def self_test() -> int:
    """Plant one fault per rule and fail unless each is found."""
    problems = []
    lessons, records = _sample()
    clean = check(lessons, records)
    if clean.findings:
        problems.append(f"the sample in line has findings: {clean.findings}")
    if (clean.blocks, clean.cards, clean.passages, clean.exercise_lines, len(clean.shown_files)) != (1, 1, 1, 3, 2):
        problems.append(f"the sample in line was not counted as built: {summary(clean, records)}")
    faults = _faults()
    for planted, plant, expected in faults:
        lessons, records = _sample()
        plant(lessons, records)
        found = check(lessons, records).findings
        if not any(expected in finding for finding in found):
            problems.append(f"{planted}: not found (findings: {found})")
    unreadable = [
        ("a folder without lessons", None, None, load_lessons),
        ("a folder without programs.json", None, None, load_records),
        ("a lesson whose id is not its file name", "09-anders.json", '{"id": "01-probe"}', load_lessons),
        ("an empty programs.json", "programs.json", "[]", load_records),
        ("an entry without its fields", "programs.json", '[{"file": "programs/01-probe/a.rs"}]', load_records),
    ]
    with tempfile.TemporaryDirectory() as tmp:
        folder = Path(tmp)
        for what, name, text, load in unreadable:
            if name is not None:
                (folder / name).write_text(text, encoding="utf-8")
            if not _refuses(lambda: load(folder)):
                problems.append(f"{what}: read as if it could be checked")
    for problem in problems:
        print(f"self-test: {problem}")
    print(
        f"self-test: {len(faults)} planted faults and {len(unreadable)} unreadable inputs, "
        f"{len(problems)} not caught"
    )
    return 1 if problems else 0


def main(argv: list[str]) -> int:
    if argv == ["--self-test"]:
        return self_test()
    if argv not in ([], ["--rust-version"]):
        print(__doc__, file=sys.stderr)
        return 2
    try:
        lessons = load_lessons(LESSONS_DIR)
        if argv:
            print(quoted_rustc(lessons)[1])
            return 0
        records = load_records(HERE)
    except CannotCheck as error:
        print(f"check_lessons: {error}", file=sys.stderr)
        return 2
    report = check(lessons, records)
    for finding in report.findings:
        print(f"FAIL {finding}")
    print(summary(report, records))
    return 1 if report.findings else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
