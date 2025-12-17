from dataclasses import dataclass
from enum import Enum, auto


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
