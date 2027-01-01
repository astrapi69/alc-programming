# The Rust programs of `rust-grundlagen`

The lessons of `sets/de/rust-grundlagen/` show programs, say what they print
and what the compiler answers to a wrong line. This folder holds those
programs as files, so that a machine can compile and run them.

| Path | What |
|---|---|
| `programs/<lesson>/<name>.rs` | One program per file. |
| `programs.json` | What each program must do: its output, its panic, or the error codes and messages of the compiler's refusal. |
| `projects.json` | The cargo project each lesson asks the learner to build, and what it prints. |
| `check_lessons.py` | Proves that the files are the programs the lessons show. Needs Python only. |
| `run_projects.py`, `run_programs.py` | Build the projects and compile and run the programs. Need Rust. |

## Running it

The workflow `Rust programs` runs all three scripts with the Rust version
the lessons quote. It runs by hand only:

    gh workflow run rust-programs.yml --ref <branch>

`check_lessons.py` runs anywhere:

    python3 checks/rust-grundlagen/check_lessons.py

## When a lesson changes

- A program a lesson shows (a Rust block of a theory step, a code card, the
  passage of a reading exercise) is a file here, byte for byte; a card that
  shows a fragment has it inside `fn main`. Change the lesson and the file
  together, and the entry in `programs.json` when the output changes.
- A puzzle, a gap with its first answer and a corrected line have to stand in
  a program of the lesson that runs.
- A file that no lesson shows whole is a variant: a program of the lesson
  with one change, which the lesson describes in words, for example what the
  compiler answers without `mut`. No check ties such a sentence to its
  variant. Run the workflow with `-f transcript=true` and read the sentence
  against what the compiler wrote.
- The lessons quote one rustc version line. The workflow installs that
  version, so a newer Rust comes in by changing the line in the lesson.
