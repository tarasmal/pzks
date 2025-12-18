from __future__ import annotations

from dataclasses import dataclass
from enum import Enum, auto
from typing import Optional


class NodeKind(Enum):
    VALUE = auto()
    BINOP = auto()
    FUNC = auto()


@dataclass(frozen=True)
class Node:
    kind: NodeKind
    value: str
    left: Optional["Node"] = None
    right: Optional["Node"] = None
    arg: Optional["Node"] = None
