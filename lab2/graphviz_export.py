from __future__ import annotations

import os
import subprocess
from dataclasses import dataclass
from typing import Dict, List, Tuple

from lab2.expr_ast import Node, NodeKind


@dataclass(frozen=True)
class GraphvizFiles:
    dot_path: str
    out_path: str


def _node_label(n: Node) -> str:
    if n.kind == NodeKind.VALUE:
        return n.value
    if n.kind == NodeKind.FUNC:
        return f"{n.value}()"
    return n.value


def _children(n: Node) -> List[Tuple[str, Node]]:
    if n.kind == NodeKind.FUNC:
        return [("arg", n.arg)] if n.arg is not None else []
    if n.kind == NodeKind.BINOP:
        out: List[Tuple[str, Node]] = []
        if n.left is not None:
            out.append(("L", n.left))
        if n.right is not None:
            out.append(("R", n.right))
        return out
    return []


def ast_to_dot(root: Node) -> str:
    lines: List[str] = []
    lines.append("digraph AST {")
    lines.append('  rankdir=TB;')
    lines.append('  node [shape=box, fontname="Arial"];')
    lines.append('  edge [fontname="Arial"];')

    ids: Dict[int, str] = {}
    counter = 0

    def get_id(n: Node) -> str:
        nonlocal counter
        k = id(n)
        if k in ids:
            return ids[k]
        name = f"n{counter}"
        counter += 1
        ids[k] = name
        return name

    stack: List[Node] = [root]
    seen: set[int] = set()

    while stack:
        n = stack.pop()
        k = id(n)
        if k in seen:
            continue
        seen.add(k)

        nid = get_id(n)
        label = _node_label(n).replace('"', '\\"')
        lines.append(f'  {nid} [label="{label}"];')

        for edge_label, ch in _children(n):
            cid = get_id(ch)
            lines.append(f'  {nid} -> {cid} [label="{edge_label}"];')
            stack.append(ch)

    lines.append("}")
    return "\n".join(lines)


def render_ast(
    root: Node,
    out_dir: str = "out",
    name: str = "ast",
    fmt: str = "png",
) -> GraphvizFiles:
    os.makedirs(out_dir, exist_ok=True)

    dot_path = os.path.join(out_dir, f"{name}.dot")
    out_path = os.path.join(out_dir, f"{name}.{fmt}")

    dot_src = ast_to_dot(root)
    with open(dot_path, "w", encoding="utf-8") as f:
        f.write(dot_src)

    subprocess.run(
        ["dot", f"-T{fmt}", dot_path, "-o", out_path],
        check=True,
    )

    return GraphvizFiles(dot_path=dot_path, out_path=out_path)
