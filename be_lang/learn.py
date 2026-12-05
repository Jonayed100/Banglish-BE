"""`be learn` and `be check`: step-by-step lessons with automatic checking.

Each lesson is a folder in learn/:
    learn/01-dekhao/
        README.md      the lesson (read it in VS Code)
        exercise.be    your code goes here
        expected.txt   what your program must print
        input.txt      (some lessons) what the "user" types for jiggesh
"""

import io
import json
import os

from .errors import BeError, format_error
from .interpreter import Interpreter

PROGRESS_FILE = ".progress.json"


LESSON_COPY = "be-lessons"


def find_learn_dir(start=None):
    """The lessons folder you work in.

    In the banglish-be project it is learn/. After `pip install be-lang`,
    the first `be learn` copies the lessons to ./be-lessons so you can edit them.
    """
    candidates = []
    here = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    candidates.append(os.path.join(here, "learn"))
    cwd = os.path.abspath(start or os.getcwd())
    while True:
        candidates.append(os.path.join(cwd, "learn"))
        candidates.append(os.path.join(cwd, LESSON_COPY))
        parent = os.path.dirname(cwd)
        if parent == cwd:
            break
        cwd = parent
    for c in candidates:
        if os.path.isdir(c) and any(n[:2].isdigit() for n in os.listdir(c)):
            return c
    return None


def packaged_lessons():
    """Lessons inside an installed be-lang package (be_lang/lessons)."""
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "lessons")
    return path if os.path.isdir(path) else None


def copy_lessons(out):
    import shutil
    src = packaged_lessons()
    if not src:
        return None
    target = os.path.join(os.getcwd(), LESSON_COPY)
    shutil.copytree(src, target, ignore=shutil.ignore_patterns("__pycache__", "__init__.py", ".progress.json"))
    out.write("Copied the BE lessons to %s/\n\n" % LESSON_COPY)
    return target


def lessons(learn_dir):
    out = []
    for name in sorted(os.listdir(learn_dir)):
        path = os.path.join(learn_dir, name)
        if os.path.isdir(path) and name[:2].isdigit():
            out.append((int(name[:2]), name, path))
    return out


def title_of(path):
    readme = os.path.join(path, "README.md")
    if os.path.exists(readme):
        with open(readme, encoding="utf-8") as f:
            for line in f:
                if line.startswith("# "):
                    title = line[2:].strip()
                    if title.startswith("Lesson ") and ": " in title:
                        title = title.split(": ", 1)[1]
                    return title
    return os.path.basename(path)


def load_progress(learn_dir):
    p = os.path.join(learn_dir, PROGRESS_FILE)
    if os.path.exists(p):
        try:
            with open(p, encoding="utf-8") as f:
                return set(json.load(f).get("done", []))
        except (ValueError, OSError):
            pass
    return set()


def save_progress(learn_dir, done):
    p = os.path.join(learn_dir, PROGRESS_FILE)
    with open(p, "w", encoding="utf-8") as f:
        json.dump({"done": sorted(done)}, f)


def resolve_lesson(arg, learn_dir):
    """'3', '03', '03-math', a lesson folder or a file inside one."""
    if arg and os.path.exists(arg):
        path = os.path.abspath(arg)
        if os.path.isfile(path):
            path = os.path.dirname(path)
        name = os.path.basename(path)
        if name[:2].isdigit():
            return int(name[:2]), name, path
    if learn_dir:
        digits = "".join(ch for ch in (arg or "") if ch.isdigit())[:2]
        if digits:
            for num, name, path in lessons(learn_dir):
                if num == int(digits):
                    return num, name, path
    return None


def cmd_learn(arg, out, color):
    learn_dir = find_learn_dir() or copy_lessons(out)
    if learn_dir is None:
        out.write("No lessons found. Run this inside the banglish-be folder.\n")
        return 1
    all_lessons = lessons(learn_dir)
    done = load_progress(learn_dir)
    if arg:
        found = resolve_lesson(arg, learn_dir)
        if not found:
            out.write("No lesson '%s'. Run: be learn\n" % arg)
            return 1
        num, name, path = found
        with open(os.path.join(path, "README.md"), encoding="utf-8") as f:
            out.write(f.read().rstrip() + "\n\n")
        rel = os.path.relpath(os.path.join(path, "exercise.be"))
        out.write("Your turn: open %s, write your code, save, then run:\n" % rel)
        out.write("    be check %d\n" % num)
        return 0
    mark = lambda ok: ("\033[32m[x]\033[0m" if color else "[x]") if ok else "[ ]"
    out.write("BE lessons  (%d of %d done)\n\n" % (len(done & {n for n, _a, _b in all_lessons}), len(all_lessons)))
    next_lesson = None
    for num, name, path in all_lessons:
        ok = num in done
        if not ok and next_lesson is None:
            next_lesson = num
        out.write("  %s %2d. %s\n" % (mark(ok), num, title_of(path)))
    out.write("\n")
    if next_lesson is None:
        out.write("All lessons done. Well done! Try the programs in examples/.\n")
    else:
        out.write("Next: be learn %d\n" % next_lesson)
    return 0


def run_captured(path, inputs, time_limit=5):
    with open(path, encoding="utf-8") as f:
        source = f.read()
    buf = io.StringIO()
    interp = Interpreter(out=buf, input_lines=inputs, echo_input=True, time_limit=time_limit)
    try:
        interp.run(source, path)
        return buf.getvalue(), None, source
    except BeError as e:
        return buf.getvalue(), e, source


def normalize(text):
    lines = [line.rstrip() for line in text.replace("\r\n", "\n").split("\n")]
    while lines and lines[-1] == "":
        lines.pop()
    return lines


def cmd_check(arg, out, color):
    learn_dir = find_learn_dir()
    found = resolve_lesson(arg, learn_dir)
    if not found:
        out.write("Which lesson? Example: be check 1\n")
        return 1
    num, name, path = found
    exercise = os.path.join(path, "exercise.be")
    expected_file = os.path.join(path, "expected.txt")
    input_file = os.path.join(path, "input.txt")
    inputs = None
    if os.path.exists(input_file):
        with open(input_file, encoding="utf-8") as f:
            inputs = f.read().splitlines()
    with open(expected_file, encoding="utf-8") as f:
        expected = normalize(f.read())

    got_text, err, source = run_captured(exercise, inputs)
    green = (lambda s: "\033[1;32m%s\033[0m" % s) if color else (lambda s: s)
    red = (lambda s: "\033[1;31m%s\033[0m" % s) if color else (lambda s: s)

    out.write("Checking lesson %d: %s\n\n" % (num, title_of(path)))
    if err is not None:
        if got_text:
            out.write(got_text if got_text.endswith("\n") else got_text + "\n")
        out.write(format_error(err, color=color) + "\n\n")
        out.write("Fix the error, save the file, and run: be check %d\n" % num)
        return 1

    got = normalize(got_text)
    if got == expected:
        out.write(got_text if got_text.endswith("\n") or not got_text else got_text + "\n")
        out.write("\n" + green("Correct! Lesson %d is done." % num) + "\n")
        if learn_dir and os.path.dirname(path) == learn_dir:
            done = load_progress(learn_dir)
            done.add(num)
            save_progress(learn_dir, done)
            nums = [n for n, _a, _b in lessons(learn_dir)]
            later = [n for n in nums if n > num]
            if later:
                out.write("Next lesson: be learn %d\n" % later[0])
            else:
                out.write("That was the last lesson. You know BE now!\n")
        return 0

    out.write(red("Not yet.") + " Here is the first difference:\n\n")
    for i in range(max(len(got), len(expected))):
        e = expected[i] if i < len(expected) else None
        g = got[i] if i < len(got) else None
        if e != g:
            out.write("  Output line %d\n" % (i + 1))
            out.write("    should be:   %s\n" % (e if e is not None else "(nothing more)"))
            out.write("    you printed: %s\n" % (g if g is not None else "(nothing)"))
            break
    out.write("\nThe whole expected output:\n")
    for line in expected:
        out.write("    " + line + "\n")
    if "TODO" in source:
        out.write("\nTip: exercise.be still has a TODO line. Replace it with your code.\n")
    out.write("\nChange exercise.be, save, and run: be check %d\n" % num)
    return 1
