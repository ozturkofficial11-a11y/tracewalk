"""Layer 1. Online moments, Beta-Bernoulli working model, offline prior store."""

import json
import math
from dataclasses import dataclass
from functools import lru_cache
from importlib.resources import files

from .domain import Prior


@dataclass
class Welford:
    count: int = 0
    mean: float = 0
    m2: float = 0

    def add(self, x: float):
        if not math.isfinite(x):
            raise ValueError("Non-finite observation")
        n = self.count + 1
        delta = x - self.mean
        mean = self.mean + delta / n
        m2 = self.m2 + delta * (x - mean)
        if not math.isfinite(m2) or m2 < 0:
            raise ArithmeticError("Outside Welford's numeric domain")
        self.count, self.mean, self.m2 = n, mean, m2

    @property
    def variance(self):
        return self.m2 / self.count if self.count else 0.0


@dataclass(frozen=True)
class Beta:
    alpha: float
    beta: float

    def __post_init__(self):
        if min(self.alpha, self.beta) <= 0 or not math.isfinite(self.alpha + self.beta):
            raise ValueError("Expected finite, positive shape parameters")

    @property
    def mu(self):
        return self.alpha / (self.alpha + self.beta)

    @property
    def variance(self):
        n = self.alpha + self.beta
        return (self.alpha / n) * (self.beta / n) / (n + 1)

    @property
    def sigma(self):
        return math.sqrt(self.variance)

    def observe(self, novel: bool):
        if type(novel) is not bool:
            raise TypeError("A Bernoulli observation must be boolean")
        return Beta(self.alpha + int(novel), self.beta + int(not novel))

    @classmethod
    def from_moments(cls, mu, sigma):
        if not 0 < mu < 1 or not 0 < sigma**2 < mu * (1 - mu) or sigma < 0:
            raise ValueError("Moments outside the Beta family")
        concentration = mu * (1 - mu) / sigma**2 - 1
        return cls(mu * concentration, (1 - mu) * concentration)


@lru_cache
def prior(name: Prior) -> Beta:
    folder = files("tracewalk").joinpath("data")
    record = json.loads(folder.joinpath("priors.json").read_bytes())[name.value]
    if "group" in record:
        source = json.loads(folder.joinpath("moments.json").read_bytes())
        values = source["groups"][record["group"]]
        return Beta.from_moments(values["mu"], values["sigma"])
    return Beta(record["alpha"], record["beta"])
