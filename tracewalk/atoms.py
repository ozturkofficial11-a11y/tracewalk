"""Typed syntax. Only the finite slot is supplied by a backend."""

import json
from typing import Literal

from .domain import Frozen, Kind, Operator, Slot, Symbol, fingerprint


def unique(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("Duplicate JSON member")
        result[key] = value
    return result


class Fill(Frozen):
    slot: Slot
    version: Literal["v1"]

    @classmethod
    def decode(cls, raw: str):
        if type(raw) is not str or len(raw) > 512:
            raise ValueError("Invalid slot response")
        data = json.loads(raw, object_pairs_hook=unique)
        return cls.model_validate_json(json.dumps(data))

    @classmethod
    def schema_for(cls, options: tuple[Slot, ...]):
        return {
            "type": "object",
            "properties": {
                "slot": {"type": "string", "enum": [s.value for s in options]},
                "version": {"type": "string", "enum": ["v1"]},
            },
            "required": ["slot", "version"],
            "additionalProperties": False,
        }


class Atom(Frozen):
    name: Symbol
    op_type: Kind
    params: Fill

    @classmethod
    def bind(cls, operator: Operator, raw: str):
        return cls(
            name=operator.name, op_type=operator.op_type, params=Fill.decode(raw)
        )

    @property
    def digest(self):
        return fingerprint(self.model_dump(mode="json"))
