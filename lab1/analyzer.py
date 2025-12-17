from typing import List, Tuple

from .types import Token, TokenType, ParseError
from .errors import InvalidExpressionError


_ALLOWED_FUNCS = {"sin", "cos", "tan", "sqrt", "log"}


def tokenize(expr: str) -> Tuple[List[Token], List[ParseError]]:
    tokens: List[Token] = []
    errors: List[ParseError] = []
    i = 0
    n = len(expr)

    while i < n:
        ch = expr[i]

        if ch.isspace():
            i += 1
            continue

        if ch in "+-*/":
            tokens.append(Token(TokenType.OP, ch, i))
            i += 1
            continue

        if ch == "(":
            tokens.append(Token(TokenType.LPAREN, ch, i))
            i += 1
            continue

        if ch == ")":
            tokens.append(Token(TokenType.RPAREN, ch, i))
            i += 1
            continue

        if ch.isdigit() or ch == ".":
            start = i
            dot_count = 1 if ch == "." else 0
            i += 1
            while i < n and (expr[i].isdigit() or expr[i] == "."):
                if expr[i] == ".":
                    dot_count += 1
                i += 1
            value = expr[start:i]
            if dot_count > 1 or value == ".":
                errors.append(ParseError(f"Invalid number literal: {value}", start))
            else:
                tokens.append(Token(TokenType.NUMBER, value, start))
            continue

        if ch.isalpha() or ch == "_":
            start = i
            i += 1
            while i < n and (expr[i].isalnum() or expr[i] == "_"):
                i += 1
            value = expr[start:i]
            if value in _ALLOWED_FUNCS:
                tokens.append(Token(TokenType.FUNC, value, start))
            else:
                tokens.append(Token(TokenType.IDENT, value, start))
            continue

        errors.append(ParseError(f"Unknown character: {ch}", i))
        i += 1

    return tokens, errors


class State:
    EXPECT_OPERAND = 1
    EXPECT_OPERATOR = 2
    AFTER_FUNC = 3


def parse(tokens: List[Token]) -> List[ParseError]:
    errors: List[ParseError] = []
    state = State.EXPECT_OPERAND
    paren_depth = 0

    i = 0
    while i < len(tokens):
        t = tokens[i]

        # ---------- EXPECT OPERAND ----------
        if state == State.EXPECT_OPERAND:
            if t.type == TokenType.OP and t.value == "-":
                # unary minus
                if i + 1 < len(tokens) and tokens[i + 1].type in {
                    TokenType.NUMBER,
                    TokenType.IDENT,
                    TokenType.LPAREN,
                }:
                    i += 1
                    continue
                else:
                    errors.append(ParseError("Invalid use of unary '-'", t.pos))

            elif t.type == TokenType.OP:
                errors.append(ParseError("Unexpected operator in operand position", t.pos))

            elif t.type in {TokenType.NUMBER, TokenType.IDENT}:
                state = State.EXPECT_OPERATOR

            elif t.type == TokenType.FUNC:
                state = State.AFTER_FUNC
                i += 1
                continue

            elif t.type == TokenType.LPAREN:
                paren_depth += 1
                if i + 1 < len(tokens) and tokens[i + 1].type == TokenType.RPAREN:
                    errors.append(ParseError("Empty parentheses '()' are not allowed", t.pos))
                state = State.EXPECT_OPERAND

            elif t.type == TokenType.RPAREN:
                errors.append(ParseError("Unexpected ')'", t.pos))

            else:
                errors.append(ParseError("Operand expected", t.pos))


        elif state == State.AFTER_FUNC:
            if t.type != TokenType.LPAREN:
                errors.append(ParseError("After function name '(' expected", t.pos))
                state = State.EXPECT_OPERAND
                continue

            paren_depth += 1
            if i + 1 < len(tokens) and tokens[i + 1].type == TokenType.RPAREN:
                errors.append(ParseError("Empty function argument list 'f()' is not allowed", t.pos))

            state = State.EXPECT_OPERAND


        elif state == State.EXPECT_OPERATOR:
            if t.type == TokenType.OP:
                state = State.EXPECT_OPERAND

            elif t.type == TokenType.RPAREN:
                if paren_depth == 0:
                    errors.append(ParseError("Unexpected ')': no matching '('", t.pos))
                else:
                    paren_depth -= 1
                state = State.EXPECT_OPERATOR

            elif t.type == TokenType.LPAREN:
                errors.append(ParseError("Missing operator before '('", t.pos))
                paren_depth += 1
                state = State.EXPECT_OPERAND

            else:
                errors.append(ParseError("Operator expected", t.pos))

        i += 1

    if state != State.EXPECT_OPERATOR:
        errors.append(ParseError("Expression cannot end here (operator or unfinished construct)", len(tokens)))

    if paren_depth != 0:
        errors.append(ParseError("Unbalanced parentheses: missing ')'", len(tokens)))

    return errors


def validate_expression(expr: str) -> Tuple[bool, List[ParseError], List[Token]]:
    tokens, lex_errors = tokenize(expr)
    syn_errors = parse(tokens)
    errors = lex_errors + syn_errors
    return len(errors) == 0, errors, tokens


def ensure_valid_expression(expr: str) -> List[Token]:
    ok, errors, tokens = validate_expression(expr)
    if not ok:
        raise InvalidExpressionError(expr, errors)
    return tokens
