from __future__ import annotations

from typing import List, Dict

from lab1.types import Token, TokenType
from .expr_ast import Node, NodeKind


_PRECEDENCE: Dict[str, int] = {
    "+": 1,
    "-": 1,
    "*": 2,
    "/": 2,
}


def _normalize_unary_minus(tokens: List[Token]) -> List[Token]:
    out: List[Token] = []

    def is_operand_token(t: Token) -> bool:
        return t.type in {TokenType.NUMBER, TokenType.IDENT, TokenType.FUNC, TokenType.LPAREN}

    prev: Token | None = None

    for t in tokens:
        if t.type == TokenType.OP and t.value == "-":
            in_operand_pos = prev is None or prev.type in {TokenType.OP, TokenType.LPAREN}
            if in_operand_pos:
                out.append(Token(TokenType.NUMBER, "0", t.pos))
                out.append(Token(TokenType.OP, "-", t.pos))
                prev = out[-1]
                continue

        out.append(t)
        prev = t

    return out


def _to_rpn(tokens: List[Token]) -> List[Token]:
    output: List[Token] = []
    stack: List[Token] = []

    i = 0
    while i < len(tokens):
        t = tokens[i]

        if t.type in {TokenType.NUMBER, TokenType.IDENT}:
            output.append(t)
            i += 1
            continue

        if t.type == TokenType.FUNC:
            stack.append(t)
            i += 1
            continue

        if t.type == TokenType.LPAREN:
            stack.append(t)
            i += 1
            continue

        if t.type == TokenType.RPAREN:
            while stack and stack[-1].type != TokenType.LPAREN:
                output.append(stack.pop())
            if not stack:
                raise ValueError("Mismatched parentheses")
            stack.pop()
            if stack and stack[-1].type == TokenType.FUNC:
                output.append(stack.pop())
            i += 1
            continue

        if t.type == TokenType.OP:
            while (
                stack
                and stack[-1].type == TokenType.OP
                and _PRECEDENCE[stack[-1].value] >= _PRECEDENCE[t.value]
            ):
                output.append(stack.pop())
            stack.append(t)
            i += 1
            continue

        raise ValueError("Unexpected token")

    while stack:
        top = stack.pop()
        if top.type in {TokenType.LPAREN, TokenType.RPAREN}:
            raise ValueError("Mismatched parentheses")
        output.append(top)

    return output


def _rpn_to_ast(rpn: List[Token]) -> Node:
    st: List[Node] = []

    for t in rpn:
        if t.type in {TokenType.NUMBER, TokenType.IDENT}:
            st.append(Node(NodeKind.VALUE, t.value))
            continue

        if t.type == TokenType.OP:
            if len(st) < 2:
                raise ValueError("Invalid expression")
            b = st.pop()
            a = st.pop()
            st.append(Node(NodeKind.BINOP, t.value, left=a, right=b))
            continue

        if t.type == TokenType.FUNC:
            if len(st) < 1:
                raise ValueError("Invalid expression")
            a = st.pop()
            st.append(Node(NodeKind.FUNC, t.value, arg=a))
            continue

        raise ValueError("Unexpected token in RPN")

    if len(st) != 1:
        raise ValueError("Invalid expression")

    return st[0]


def tokens_to_ast(tokens: List[Token]) -> Node:
    normalized = _normalize_unary_minus(tokens)
    rpn = _to_rpn(normalized)
    return _rpn_to_ast(rpn)
