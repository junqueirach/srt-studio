"""v0.10.1: pyflakes over every Python file of the app, as part of the test run (the plan's "pyflakes clean"),
and the Python 3.9+ rule: no f-string that only Python 3.12+ can read (the same quote, or a backslash, inside {…})."""
import io
import pathlib
import sys
import tokenize

import pytest

ROOT = pathlib.Path(__file__).resolve().parents[1]
pyflakes_api = pytest.importorskip("pyflakes.api")
SKIP = {"__pycache__", "archive", ".git", "venv", ".venv", "build", "dist"}   # the repository keeps old versions
FILES = sorted(p for p in ROOT.rglob("*.py") if not SKIP & set(p.relative_to(ROOT).parts))


def test_pyflakes_clean():
    from pyflakes.reporter import Reporter
    out, err = io.StringIO(), io.StringIO()
    n = sum(pyflakes_api.checkPath(str(p), Reporter(out, err)) for p in FILES)
    assert n == 0, out.getvalue() + err.getvalue()


@pytest.mark.skipif(sys.version_info < (3, 12), reason="the f-string tokens exist from Python 3.12")
def test_no_python312_only_fstrings():
    bad = []
    for p in FILES:
        toks = list(tokenize.generate_tokens(io.StringIO(p.read_bytes().decode("utf-8")).readline))
        stack = []                                   # [quote char, depth of {…}]
        for tok in toks:
            if tok.type == tokenize.FSTRING_START:
                q = tok.string.lstrip("rRbBfFuU")[:3]
                stack.append([q if q in ('"""', "'''") else q[0], 0])
            elif tok.type == tokenize.FSTRING_END:
                stack.pop()
            elif stack and tok.type == tokenize.OP and tok.string == "{":
                stack[-1][1] += 1
            elif stack and tok.type == tokenize.OP and tok.string == "}":
                stack[-1][1] -= 1
            elif stack and stack[-1][1] > 0 and tok.type == tokenize.STRING:
                quote = stack[-1][0]
                if quote in tok.string or "\\" in tok.string:
                    bad.append(f"{p.name}:{tok.start[0]}")
            elif stack and stack[-1][1] > 0 and tok.type == tokenize.FSTRING_START:
                if tok.string.lstrip("rRbBfFuU")[0] == stack[-1][0][0]:
                    bad.append(f"{p.name}:{tok.start[0]}")
    assert not bad, bad
