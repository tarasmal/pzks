from __future__ import annotations

from typing import List

from .expr_ast import Node, NodeKind


def _is_binop(n: Node, op: str) -> bool:
    return n.kind == NodeKind.BINOP and n.value == op


def _flatten(n: Node, op: str) -> List[Node]:
    if not _is_binop(n, op):
        return [n]
    left = _flatten(n.left, op) if n.left else []
    right = _flatten(n.right, op) if n.right else []
    return left + right


def _build_balanced(op: str, items: List[Node]) -> Node:
    if len(items) == 1:
        return items[0]
    mid = len(items) // 2
    left = _build_balanced(op, items[:mid])
    right = _build_balanced(op, items[mid:])
    return Node(NodeKind.BINOP, op, left=left, right=right)


def _rec(n: Node) -> Node:
    if n.kind == NodeKind.VALUE:
        return n

    if n.kind == NodeKind.FUNC:
        return Node(NodeKind.FUNC, n.value, arg=_rec(n.arg)) if n.arg else n

    left = _rec(n.left) if n.left else None
    right = _rec(n.right) if n.right else None
    cur = Node(NodeKind.BINOP, n.value, left=left, right=right)

    if cur.value in {"+", "*"}:
        items = [_rec(x) for x in _flatten(cur, cur.value)]
        return _build_balanced(cur.value, items)

    if cur.value == "/":
        denoms: List[Node] = []
        base = cur
        numer = cur.left

        tmp = base
        while _is_binop(tmp, "/") and tmp.right is not None:
            denoms.append(tmp.right)
            if tmp.left is None:
                break
            if _is_binop(tmp.left, "/"):
                tmp = tmp.left
            else:
                numer = tmp.left
                break

        if numer is not None and len(denoms) >= 2:
            denoms = [_rec(d) for d in denoms]
            prod = _build_balanced("*", denoms)
            return Node(NodeKind.BINOP, "/", left=_rec(numer), right=prod)

        return cur

    if cur.value == "-":
        subs: List[Node] = []
        base = cur
        a = cur.left

        tmp = base
        while _is_binop(tmp, "-") and tmp.right is not None:
            subs.append(tmp.right)
            if tmp.left is None:
                break
            if _is_binop(tmp.left, "-"):
                tmp = tmp.left
            else:
                a = tmp.left
                break

        if a is not None and len(subs) >= 2:
            subs = [_rec(s) for s in subs]
            summ = _build_balanced("+", subs)
            return Node(NodeKind.BINOP, "-", left=_rec(a), right=summ)

        return cur

    return cur


def optimize_for_parallelism(root: Node) -> Node:
    return _rec(root)
