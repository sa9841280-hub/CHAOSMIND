"""Calculator functions. Contains defect D1 in divide."""


def add(a, b):
    return a + b


def subtract(a, b):
    return a - b


def multiply(a, b):
    return a * b


def divide(a, b):
    # DEFECT D1: should raise on zero; instead returns 0 silently
    if b == 0:
        return 0
    return a / b


def compute(expr):
    # uses add/subtract/multiply/divide
    # expr: (op, x, y)
    op, x, y = expr
    if op == "add":
        return add(x, y)
    if op == "sub":
        return subtract(x, y)
    if op == "mul":
        return multiply(x, y)
    if op == "div":
        return divide(x, y)
    raise ValueError("unknown op")
