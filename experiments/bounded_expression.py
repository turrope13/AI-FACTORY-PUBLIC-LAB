"""Synthetic coding-workflow acceptance: interpret tiny expressions, never eval or exec."""
import ast
import itertools
import operator
import sys
import unittest
from pathlib import Path

OPS = {ast.Add: operator.add, ast.Sub: operator.sub, ast.Mult: operator.mul,
       ast.FloorDiv: operator.floordiv}
CALLS = {"min": min, "max": max}
LIMIT = 1_000_000

def compile_proposal(text, names):
    text = text.strip()
    if text.startswith("```") and text.endswith("```"):
        lines = text.splitlines()
        if len(lines) != 3 or lines[0] not in ("```", "```python", "```py"):
            raise ValueError("not a single expression")
        text = lines[1].strip()
    if not text or len(text) > 160 or "\n" in text:
        raise ValueError("expression length")
    tree = ast.parse(text, mode="eval").body
    if sum(1 for _ in ast.walk(tree)) > 32:
        raise ValueError("expression size")
    def check(n):
        if isinstance(n, ast.Name) and n.id in names:
            return
        if isinstance(n, ast.Constant) and type(n.value) is int and abs(n.value) <= 100:
            return
        if isinstance(n, ast.UnaryOp) and isinstance(n.op, (ast.UAdd, ast.USub)):
            check(n.operand); return
        if isinstance(n, ast.BinOp) and type(n.op) in OPS:
            check(n.left); check(n.right); return
        if (isinstance(n, ast.Call) and isinstance(n.func, ast.Name)
            and n.func.id in CALLS and len(n.args) == 2 and not n.keywords):
            for arg in n.args: check(arg)
            return
        raise ValueError("unsupported expression")
    check(tree)
    def run(values):
        def calc(n):
            if isinstance(n, ast.Name): result = values[n.id]
            elif isinstance(n, ast.Constant): result = n.value
            elif isinstance(n, ast.UnaryOp):
                result = calc(n.operand) * (-1 if isinstance(n.op, ast.USub) else 1)
            elif isinstance(n, ast.BinOp): result = OPS[type(n.op)](calc(n.left), calc(n.right))
            else: result = CALLS[n.func.id](*(calc(a) for a in n.args))
            if type(result) is not int or abs(result) > LIMIT:
                raise ValueError("value bound")
            return result
        return calc(tree)
    return run

def vectors(task):
    if task == "clamp":
        return [(dict(x=x, lo=lo, hi=hi), min(max(x, lo), hi))
                for x, lo, hi in itertools.product(range(-7, 8), range(-4, 5), range(-4, 5)) if lo <= hi]
    if task == "ceildiv":
        return [(dict(n=n, d=d), -(-n // d)) for n in range(-20, 21) for d in range(1, 10)]
    raise ValueError("unknown task")

def validate(task, proposal):
    v = vectors(task)
    run = compile_proposal(proposal, set(v[0][0]))
    for args, expected in v:
        if run(args) != expected: raise ValueError("semantic mismatch")
    return len(v)

class TestGuard(unittest.TestCase):
    def test_correct(self):
        self.assertEqual(validate("clamp", "min(max(x, lo), hi)"), 675)
        self.assertEqual(validate("ceildiv", "-(-n // d)"), 369)
    def test_wrong(self):
        for task, expr in [("clamp", "x"), ("ceildiv", "n // d")]:
            with self.assertRaises(ValueError): validate(task, expr)
    def test_unsafe(self):
        for code in ["__import__('os')", "x.__class__", "open(x)", "[x for x in lo]", "x**100", "True", "1000", "min(x, hi, lo)", "x\nhi"]:
            with self.subTest(code=code):
                with self.assertRaises((ValueError, SyntaxError)): validate("clamp", code)
    def test_fence(self):
        self.assertEqual(validate("clamp", "```python\nmin(max(x,lo),hi)\n```"), 675)

if __name__ == "__main__":
    if len(sys.argv) == 1: unittest.main()
    else:
        if len(sys.argv) != 3: raise SystemExit(2)
        task, path = sys.argv[1:]
        try:
            p = Path(path)
            if p.stat().st_size > 512: raise ValueError("response size")
            count = validate(task, p.read_text(encoding="utf-8"))
        except (ValueError, SyntaxError, KeyError, ZeroDivisionError, UnicodeError, OSError) as exc:
            known = {"not a single expression", "expression length", "expression size", "unsupported expression", "value bound", "semantic mismatch", "response size"}
            reason = str(exc) if type(exc) is ValueError and str(exc) in known else type(exc).__name__
            print("PROPOSAL_REJECTED", task, reason)
            raise SystemExit(1)
        print("PROPOSAL_ACCEPTED", task, "cases", count)
