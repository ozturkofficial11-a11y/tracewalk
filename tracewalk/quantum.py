"""Layer 1. Unitary CTQW and analytic exponentially averaged Born probabilities."""

import numpy as np

from .domain import Graph, State


def hamiltonian(graph: Graph, q: State):
    """Return normalized incidence adjacency, goal index, and operator indices.

    All certified facts contract to a single vertex. Rules stay private.
    """
    missing = {graph.goal}
    for a in graph.operators:
        missing.update(a.preconditions)
        missing.add(a.grants)
    facts = sorted(missing - q.facts, key=lambda f: f.key)
    vertices = {f: i + 1 for i, f in enumerate(facts)}
    ops = {a.name: i + 1 + len(facts) for i, a in enumerate(graph.operators)}
    w = np.zeros((1 + len(facts) + len(ops),) * 2)
    for a in graph.operators:
        i = ops[a.name]
        sources = {vertices.get(f, 0) for f in a.preconditions} or {0}
        for j in sources | {vertices.get(a.grants, 0)}:
            w[i, j] = w[j, i] = 1
    d = w.sum(axis=1)
    denom = np.sqrt(np.outer(d, d))
    h = np.divide(w, denom, out=np.zeros_like(w), where=denom > 0)
    return h, vertices.get(graph.goal, 0), ops


def _spectrum(h):
    h = np.asarray(h, dtype=complex)
    if h.ndim != 2 or h.shape[0] == 0 or not np.isfinite(h).all():
        raise ValueError("Expected a finite nonempty matrix")
    if not np.array_equal(h, h.conj().T):
        raise ValueError("Non-Hermitian Hamiltonian")
    return np.linalg.eigh(h)


def propagator(h, t: float):
    if not np.isfinite(t):
        raise ValueError("Time must be finite")
    eigenvalues, v = _spectrum(h)
    return (v * np.exp(-1j * eigenvalues * t)) @ v.conj().T


def average(h, start: int, tau: float | None = None, *, factor=1.0):
    """Integrate |U(t)e_start|² against Exp(mean=tau), without a time grid."""
    values, v = _spectrum(h)
    n = len(values)
    if not 0 <= start < n:
        raise ValueError("Invalid initial vertex")
    if tau is None:
        # Energy standard deviation in a basis state, without cancellation.
        spread = np.linalg.norm(np.delete(np.asarray(h)[:, start], start))
        if spread == 0:
            return np.eye(n)[start]
        tau = factor / spread
    if not np.isfinite(tau) or tau <= 0:
        raise ValueError("Expected a positive, finite mean time")
    amplitudes = v * v[start, :].conj()
    gaps = values[:, None] - values[None, :]
    kernel = 1 / (1 + 1j * tau * gaps)
    mass = ((amplitudes @ kernel) * amplitudes.conj()).sum(axis=1)
    tol = np.finfo(float).eps * n**2 * max(1, tau * max(abs(values)))
    if (
        not np.isfinite(mass).all()
        or max(abs(mass.imag)) > tol
        or min(mass.real) < -tol
        or abs(mass.sum() - 1) > tol
    ):
        raise ArithmeticError("Born mass outside roundoff envelope")
    return np.maximum(mass.real, 0.0)


def quantum_scores(graph: Graph, q: State, factor=1.0):
    h, start, ops = hamiltonian(graph, q)
    probabilities = average(h, start, factor=factor)
    # Quantize at matrix-product precision for stable ordering under symmetry.
    unit = len(h) ** 2 * np.finfo(float).eps
    return {
        name: float(round(probabilities[i] / unit) * unit) for name, i in ops.items()
    }
