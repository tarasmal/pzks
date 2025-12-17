from typing import List
from .types import ParseError

def _format_error(expr: str, err: ParseError, context: int = 20) -> str:
    pos = max(0, min(err.pos, len(expr)))
    start = max(0, pos - context)
    end = min(len(expr), pos + context)

    snippet = expr[start:end]
    caret_pos = pos - start

    prefix = "..." if start > 0 else ""
    suffix = "..." if end < len(expr) else ""

    line1 = f"{prefix}{snippet}{suffix}"
    line2 = " " * (len(prefix) + caret_pos) + "^"

    return f"{err.message} (pos {err.pos})\n{line1}\n{line2}"

class InvalidExpressionError(Exception):
    def __init__(self, expr: str, errors: List[ParseError]):
        super().__init__("Expression is invalid")
        self.expr = expr
        self.errors = errors

    def __str__(self) -> str:
        blocks = [_format_error(self.expr, e) for e in self.errors]
        return "Expression is invalid:\n\n" + "\n\n".join(blocks)
