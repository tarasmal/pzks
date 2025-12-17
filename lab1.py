from dataclasses import dataclass
from enum import Enum, auto
from typing import List, Optional, Tuple


class TokenType(Enum):
    NUMBER = auto()
    IDENT = auto()
    FUNC = auto()
    OP = auto()
    LPAREN = auto()
    RPAREN = auto()


@dataclass(frozen=True)
class Token:
    type: TokenType
    value: str
    pos: int


@dataclass(frozen=True)
class ParseError:
    message: str
    pos: int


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


class State(Enum):
    EXPECT_OPERAND = auto()
    EXPECT_OPERATOR = auto()
    AFTER_FUNC = auto()


def parse(tokens: List[Token]) -> List[ParseError]:
    errors: List[ParseError] = []
    state = State.EXPECT_OPERAND
    paren_depth = 0

    prev_token: Optional[Token] = None

    i = 0
    while i < len(tokens):
        t = tokens[i]

        if state == State.EXPECT_OPERAND:
            if t.type == TokenType.RPAREN:
                errors.append(ParseError("Unexpected ')'", t.pos))

            elif t.type == TokenType.OP:
                errors.append(ParseError("Unexpected operator (double operator or operator in operand position)", t.pos))

            elif t.type in {TokenType.NUMBER, TokenType.IDENT}:
                state = State.EXPECT_OPERATOR

            elif t.type == TokenType.FUNC:
                state = State.AFTER_FUNC

            elif t.type == TokenType.LPAREN:
                paren_depth += 1
                if i + 1 < len(tokens) and tokens[i + 1].type == TokenType.RPAREN:
                    errors.append(ParseError("Empty parentheses '()' are not allowed", t.pos))
                state = State.EXPECT_OPERAND

            else:
                errors.append(ParseError("Operand expected", t.pos))

        elif state == State.AFTER_FUNC:
            if t.type != TokenType.LPAREN:
                errors.append(ParseError("After function name '(' expected", t.pos))
                state = State.EXPECT_OPERAND
                prev_token = t
                i += 1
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

        prev_token = t
        i += 1

    if state != State.EXPECT_OPERATOR:
        errors.append(ParseError("Expression cannot end here (operator/unfinished construct at the end)", len(tokens)))

    if paren_depth != 0:
        errors.append(ParseError("Unbalanced parentheses: missing ')'", len(tokens)))

    return errors


def analyze(expr: str) -> List[ParseError]:
    tokens, lex_errors = tokenize(expr)
    syn_errors = parse(tokens)
    return lex_errors + syn_errors


def main():
    expressions = [
        "-3+12c**d/e-d*f2/cd**(a+2.2*4)",
        "-(b+c)+func1((1a*baa+1bj_ko2*(j-e))",
        "a+b2*0-nm",
        "g2*(b-17.3)))+(6-cos(5)))",
        "-(215.01+312.2)*b+(1+c"
    ]

    for expr in expressions:
        print(f"\nExpression: {expr}")
        errors = analyze(expr)
        if not errors:
            print("✔ No errors")
        else:
            for e in errors:
                print(f"✖ Error at pos {e.pos}: {e.message}")


if __name__ == "__main__":
    main()
