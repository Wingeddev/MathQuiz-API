from typing import Union, Dict, Any
import random

from fastapi import FastAPI, HTTPException

app = FastAPI()


@app.get("/")
def read_root() -> Dict[str, str]:
    return {"status": "ok"}


def _op_symbol(op: str) -> str:
    return {"add": "+", "subtract": "-", "multiply": "*", "divide": "/"}[op]


def _make_problem(op: str, low: float, high: float, decimals: bool) -> Dict[str, Any]:
    if low > high:
        low, high = high, low

    if decimals:
        a = random.uniform(low, high)
        b = random.uniform(low, high)
        # avoid near-zero divisor
        if op == "divide":
            while abs(b) < 1e-6:
                b = random.uniform(low, high)
    else:
        ia = int(low)
        ib = int(high)
        if ia > ib:
            ia, ib = ib, ia
        a = random.randint(ia, ib)
        b = random.randint(ia, ib)
        if op == "divide":
            while b == 0:
                b = random.randint(max(1, ia), max(1, ib))

    if op == "divide":
        solution = a / b
    elif op == "add":
        solution = a + b
    elif op == "subtract":
        solution = a - b
    elif op == "multiply":
        solution = a * b
    else:
        raise ValueError("Unknown operation")

    if decimals:
        task = f"{a:.2f} {_op_symbol(op)} {b:.2f}"
        # round solution to 4 decimals
        if isinstance(solution, float):
            solution = round(solution, 4)
    else:
        task = f"{int(a)} {_op_symbol(op)} {int(b)}"

    return {"task": task, "solution": solution}


@app.get("/add")
def add(min: float = 0.0, max: float = 100.0, decimals: bool = False) -> Dict[str, Any]:
    return _make_problem("add", min, max, decimals)


@app.get("/subtract")
def subtract(min: float = 0.0, max: float = 100.0, decimals: bool = False) -> Dict[str, Any]:
    return _make_problem("subtract", min, max, decimals)


@app.get("/multiply")
def multiply(min: float = 0.0, max: float = 100.0, decimals: bool = False) -> Dict[str, Any]:
    return _make_problem("multiply", min, max, decimals)


@app.get("/divide")
def divide(min: float = 0.0, max: float = 100.0, decimals: bool = False) -> Dict[str, Any]:
    # ensure range does not allow only zero for division
    if not decimals:
        if int(min) == 0 and int(max) == 0:
            raise HTTPException(status_code=400, detail="Range must allow non-zero divisor")
    else:
        if min == 0 and max == 0:
            raise HTTPException(status_code=400, detail="Range must allow non-zero divisor")

    return _make_problem("divide", min, max, decimals)