from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, List, Tuple, Union

from .expr_ast import Node, NodeKind


@dataclass(frozen=True)
class OpStep:
    out: str
    op: str
    a: str
    b: str
    level: int


@dataclass(frozen=True)
class FuncStep:
    out: str
    func: str
    a: str
    level: int


Step = Union[OpStep, FuncStep]


def build_schedule(root: Node) -> Tuple[List[List[Step]], int, int]:
    memo_level: Dict[int, int] = {}
    memo_name: Dict[int, str] = {}
    by_level: Dict[int, List[Step]] = {}
    tmp_counter = 0

    def level(n: Node) -> int:
        key = id(n)
        if key in memo_level:
            return memo_level[key]

        if n.kind == NodeKind.VALUE:
            memo_level[key] = 0
            return 0

        if n.kind == NodeKind.FUNC:
            lv = (level(n.arg) if n.arg else 0) + 1
            memo_level[key] = lv
            return lv

        lv = max(level(n.left) if n.left else 0, level(n.right) if n.right else 0) + 1
        memo_level[key] = lv
        return lv

    def name(n: Node) -> str:
        nonlocal tmp_counter
        key = id(n)
        if key in memo_name:
            return memo_name[key]

        if n.kind == NodeKind.VALUE:
            memo_name[key] = n.value
            return n.value

        if n.kind == NodeKind.FUNC:
            a = name(n.arg) if n.arg else "?"
            out = f"t{tmp_counter}"
            tmp_counter += 1
            lv = level(n)
            by_level.setdefault(lv, []).append(FuncStep(out=out, func=n.value, a=a, level=lv))
            memo_name[key] = out
            return out

        a = name(n.left) if n.left else "?"
        b = name(n.right) if n.right else "?"
        out = f"t{tmp_counter}"
        tmp_counter += 1
        lv = level(n)
        by_level.setdefault(lv, []).append(OpStep(out=out, op=n.value, a=a, b=b, level=lv))
        memo_name[key] = out
        return out

    total_lv = level(root)
    _ = name(root)

    layers: List[List[Step]] = []
    for lv in range(1, total_lv + 1):
        layers.append(by_level.get(lv, []))

    length = len(layers)
    width = max((len(l) for l in layers), default=0)
    return layers, width, length
