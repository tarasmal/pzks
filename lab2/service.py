from __future__ import annotations

from dataclasses import dataclass
from typing import List

from lab1 import ensure_valid_expression
from lab1.types import Token

from .expr_ast import Node
from .parser import tokens_to_ast
from .transforms import optimize_for_parallelism
from .schedule import build_schedule, Step


@dataclass(frozen=True)
class ParallelFormResult:
    tokens: List[Token]
    ast: Node
    optimized_ast: Node
    layers: List[List[Step]]
    width: int
    length: int


def build_parallel_form(expr: str) -> ParallelFormResult:
    tokens = ensure_valid_expression(expr)
    ast = tokens_to_ast(tokens)
    optimized = optimize_for_parallelism(ast)
    layers, width, length = build_schedule(optimized)

    return ParallelFormResult(
        tokens=tokens,
        ast=ast,
        optimized_ast=optimized,
        layers=layers,
        width=width,
        length=length,
    )
