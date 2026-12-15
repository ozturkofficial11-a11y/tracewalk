"""Immutable, closed vocabulary shared by the four layers."""

import hashlib
import json
from dataclasses import dataclass
from enum import StrEnum
from functools import cached_property
from typing import Annotated

from pydantic import BaseModel, ConfigDict, Field, model_validator

Symbol = Annotated[str, Field(pattern=r"^[A-Z][A-Z0-9_]{0,31}$")]


class Effect(StrEnum):
    READ_ONLY = "READ_ONLY"
    STATE_MUTATING = "STATE_MUTATING"


class Kind(StrEnum):
    ASSET = "asset"
    PRIVILEGE = "privilege"
    FINDING = "finding"


class Slot(StrEnum):
    AMBER = "amber"
    BLUE = "blue"
    GREEN = "green"


class Prior(StrEnum):
    INVENTORY = "inventory"
    CATALOG = "catalog"
    BOUNDARY = "boundary"
    CONFIGURATION = "configuration"
    OBJECT = "object"
    POLICY = "policy"


class Frozen(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True, strict=True)


class Fact(Frozen):
    kind: Kind
    name: Symbol

    @property
    def key(self):
        return self.kind.value, self.name


class Operator(Frozen):
    name: Symbol
    op_type: Kind
    preconditions: frozenset[Fact] = frozenset()
    grants: Fact
    effect_class: Effect
    cost: int = Field(gt=0)
    noise: int = Field(ge=0)
    prior: Prior

    @model_validator(mode="after")
    def coherent(self):
        if self.op_type != self.grants.kind:
            raise ValueError("Operator and result types disagree")
        if self.grants.kind == Kind.PRIVILEGE and self.effect_class == Effect.READ_ONLY:
            raise ValueError("Privilege changes must be mutations")
        return self

    @property
    def passive(self):
        return self.effect_class == Effect.READ_ONLY


@dataclass(frozen=True)
class State:
    facts: frozenset[Fact]

    @cached_property
    def digest(self) -> str:
        tree = sorted(f.key for f in self.facts)
        return fingerprint(tree)


def fingerprint(tree) -> str:
    canonical = json.dumps(tree, sort_keys=True, separators=(",", ":"), allow_nan=False)
    return hashlib.sha256(canonical.encode("utf-8")).hexdigest()


@dataclass(frozen=True)
class Graph:
    operators: tuple[Operator, ...]
    goal: Fact

    def __post_init__(self):
        if not self.operators or len({a.name for a in self.operators}) != len(
            self.operators
        ):
            raise ValueError("Expected nonempty, uniquely named operators")
        if self.goal not in {a.grants for a in self.operators}:
            raise ValueError("Goal has no producer")
        reads = [a for a in self.operators if a.passive]
        for a in reads:
            for b in reads:
                if a != b and a.grants in b.preconditions:
                    raise ValueError("Dependent reads must be classified as mutations")

    def enabled(self, q: State):
        return tuple(a for a in self.operators if a.preconditions <= q.facts)

    def scale(self, k: int):
        # Minimal integer upper bound strictly larger than all one-step charges.
        return 1 + k * max(a.cost + a.noise for a in self.operators)
