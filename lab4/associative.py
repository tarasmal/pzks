from __future__ import annotations

from dataclasses import dataclass
from typing import Iterable, List, Set, Tuple

from lab2.expr_ast import Node, NodeKind


_ASSOCIATIVE_OPS: Set[str] = {"+", "*"}


def _key(node: Node) -> str:
    if node.kind == NodeKind.VALUE:
        return f"V({node.value})"
    if node.kind == NodeKind.FUNC:
        arg_key = _key(node.arg) if node.arg is not None else "?"
        return f"F({node.value},{arg_key})"
    left_key = _key(node.left) if node.left is not None else "?"
    right_key = _key(node.right) if node.right is not None else "?"
    return f"B({node.value},{left_key},{right_key})"


def _precedence(op: str) -> int:
    if op in {"+", "-"}:
        return 1
    if op in {"*", "/"}:
        return 2
    return 3


def ast_to_infix(node: Node) -> str:
    def rec(n: Node, parent_op: str | None, is_right: bool) -> str:
        if n.kind == NodeKind.VALUE:
            return n.value

        if n.kind == NodeKind.FUNC:
            arg = rec(n.arg, None, False) if n.arg is not None else ""
            return f"{n.value}({arg})"

        op = n.value
        left = rec(n.left, op, False) if n.left is not None else "?"
        right = rec(n.right, op, True) if n.right is not None else "?"

        s = f"{left}{op}{right}"

        if parent_op is None:
            return s

        cur_p = _precedence(op)
        par_p = _precedence(parent_op)

        if cur_p < par_p:
            return f"({s})"

        if cur_p == par_p and is_right and parent_op in {"-", "/"}:
            return f"({s})"

        return s

    return rec(node, None, False)


@dataclass(frozen=True)
class AssocResult:
    trees: List[Node]
    forms: List[str]


def generate_associative_forms(root: Node, max_nodes: int = 5000) -> AssocResult:
    seen: Set[str] = set()
    out_trees: List[Node] = []
    queue: List[Node] = [root]

    while queue:
        cur = queue.pop()
        k = _key(cur)
        if k in seen:
            continue
        seen.add(k)
        out_trees.append(cur)

        if len(seen) >= max_nodes:
            break

        for nxt in _neighbors_by_associativity(cur):
            nk = _key(nxt)
            if nk not in seen:
                queue.append(nxt)

    forms = [ast_to_infix(t) for t in out_trees]
    return AssocResult(trees=out_trees, forms=forms)


def _neighbors_by_associativity(root: Node) -> Iterable[Node]:
    def is_binop(n: Node | None, op: str) -> bool:
        return n is not None and n.kind == NodeKind.BINOP and n.value == op

    def assoc_rotations(n: Node) -> List[Node]:
        if n.kind != NodeKind.BINOP:
            return []
        op = n.value
        if op not in _ASSOCIATIVE_OPS:
            return []

        out: List[Node] = []

        if is_binop(n.left, op) and n.left is not None and n.right is not None:
            a = n.left.left
            b = n.left.right
            c = n.right
            if a is not None and b is not None:
                bc = Node(NodeKind.BINOP, op, left=b, right=c)
                out.append(Node(NodeKind.BINOP, op, left=a, right=bc))

        if is_binop(n.right, op) and n.left is not None and n.right is not None:
            a = n.left
            b = n.right.left
            c = n.right.right
            if b is not None and c is not None:
                ab = Node(NodeKind.BINOP, op, left=a, right=b)
                out.append(Node(NodeKind.BINOP, op, left=ab, right=c))

        return out

    def rec(n: Node) -> Tuple[Node, List[Node]]:
        if n.kind == NodeKind.VALUE:
            return n, []

        if n.kind == NodeKind.FUNC:
            if n.arg is None:
                return n, []
            new_arg, variants = rec(n.arg)
            base = Node(NodeKind.FUNC, n.value, arg=new_arg)
            out: List[Node] = [base]
            out.extend(Node(NodeKind.FUNC, n.value, arg=v) for v in variants)
            return base, out

        left = n.left
        right = n.right
        new_left, left_vars = rec(left) if left is not None else (None, [])
        new_right, right_vars = rec(right) if right is not None else (None, [])

        base = Node(NodeKind.BINOP, n.value, left=new_left, right=new_right)
        out: List[Node] = [base]

        for lv in left_vars:
            out.append(Node(NodeKind.BINOP, n.value, left=lv, right=new_right))
        for rv in right_vars:
            out.append(Node(NodeKind.BINOP, n.value, left=new_left, right=rv))

        out.extend(assoc_rotations(base))

        return base, out

    _, variants = rec(root)

    unique: List[Node] = []
    uniq_keys: Set[str] = set()
    for t in variants:
        k = _key(t)
        if k not in uniq_keys:
            uniq_keys.add(k)
            unique.append(t)

    return unique
