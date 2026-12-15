import json
import math
import statistics
from importlib.resources import files

import numpy as np
import pytest

from tracewalk.domain import Prior
from tracewalk.policies import MeanVariance, Score
from tracewalk.quantum import average, hamiltonian, propagator, quantum_scores
from tracewalk.scenarios import Scenario, make_world
from tracewalk.statistics import Beta, Welford, prior


@pytest.mark.parametrize("scenario", Scenario)
def test_spectrum_and_unitarity(scenario):
    w = make_world(scenario, 7)
    h, start, ops = hamiltonian(w.graph, w.initial)
    np.testing.assert_array_equal(h, h.conj().T)
    assert len(ops) == len(w.graph.operators)
    assert max(abs(np.linalg.eigvalsh(h))) <= 1 + 1e-12
    for t in [0, -1, 0.3, 7, 1e5]:
        u = propagator(h, t)
        np.testing.assert_allclose(u.conj().T @ u, np.eye(len(h)), atol=1e-12)
        assert np.linalg.norm(u[:, start]) == pytest.approx(1, abs=1e-12)
    p = average(h, start)
    assert p.sum() == pytest.approx(1, abs=1e-12)
    assert min(p) >= 0


def test_two_site_closed_form_and_rescaling():
    h = np.array([[0, 1], [1, 0]])
    t = 0.731
    np.testing.assert_allclose(propagator(h, t)[:, 0], [np.cos(t), -1j * np.sin(t)])
    for tau in (0.01, 1, 10):
        p = 2 * tau**2 / (1 + 4 * tau**2)
        np.testing.assert_allclose(average(h, 0, tau), [1 - p, p])
    np.testing.assert_allclose(average(h, 0), average(27 * h, 0))


def test_interference_and_degenerate_eigenspace():
    # Signed diamond. Opposite paths cancel exactly at the far vertex.
    h = np.array([[0, 1, 1, 0], [1, 0, 0, 1], [1, 0, 0, -1], [0, 1, -1, 0]])
    assert average(h, 0)[3] == pytest.approx(0, abs=1e-13)
    assert average(abs(h), 0)[3] > 0
    np.testing.assert_array_equal(average(np.eye(4), 1), [0, 1, 0, 0])


def test_complex_analytic_average_against_gauss_laguerre():
    h = np.array([[0, 1j, 1], [-1j, 0, 1], [1, 1, 0]])
    nodes, weights = np.polynomial.laguerre.laggauss(64)
    expected = sum(
        w * abs(propagator(h, t * 0.3)[:, 1]) ** 2 for t, w in zip(nodes, weights)
    )
    np.testing.assert_allclose(average(h, 1, 0.3), expected, atol=1e-12)


def test_invalid_dynamics():
    for h in (np.array([[0.0, 1.0], [0.0, 0.0]]), [[float("nan")]], np.zeros((0, 0))):
        with pytest.raises(ValueError):
            propagator(h, 0)
    with pytest.raises(ValueError):
        average(np.eye(2), 0, -1)


def test_symmetry_respected_in_ranking():
    w = make_world(Scenario.FORK, 7)
    scores = quantum_scores(w.graph, w.initial)
    for label in ("MAP", "LINK", "END"):
        assert scores[label + "0"] == scores[label + "1"]


def test_welford_large_shift_and_invalid_observation():
    w = Welford()
    samples = [1e10 + x for x in (-1, 0, 1)] * 3000
    for x in samples:
        w.add(x)
        assert w.variance >= 0
    assert w.variance == pytest.approx(statistics.pvariance(samples), rel=1e-6)
    with pytest.raises(ValueError):
        w.add(float("inf"))
    assert w.count == len(samples)


def test_conjugacy_and_stability():
    p = Beta(1, 1)
    for success in [True, False, True]:
        p = p.observe(success)
    assert p == Beta(3, 2)
    assert p.mu == 0.6 and p.variance == 0.04
    assert Beta(1e18, 1).variance > 0
    with pytest.raises(ValueError):
        Beta(0, 1)
    with pytest.raises(ValueError):
        Beta.from_moments(0.5, 0.5)
    with pytest.raises(TypeError):
        p.observe(1)


def test_moments_and_weak_prior():
    values = json.loads(files("tracewalk").joinpath("data/moments.json").read_bytes())
    for name, group in [(Prior.CATALOG, "listed"), (Prior.INVENTORY, "unlisted")]:
        p, m = prior(name), values["groups"][group]
        assert p.mu == pytest.approx(float(m["total"]) / m["n"])
        assert p.variance == pytest.approx(float(m["squares"]) / m["n"] - p.mu**2)
    for key in [Prior.OBJECT, Prior.CONFIGURATION, Prior.POLICY]:
        assert prior(key) == Beta(1, 1)


def test_statistical_scores():
    w = make_world(Scenario.ORDER, 0)
    scale = w.graph.scale(3)
    ucb = MeanVariance(w.graph, False, 3, c=2)
    sharpe = MeanVariance(w.graph, True, 3, Score.SHARPE)
    assert ucb.scores(w.initial)["B"] == pytest.approx(0.5 + 2 / math.sqrt(12))
    outcomes = [1 - i / scale for i in (1, 2, 3)] + [-3 / scale] * 3
    assert sharpe.scores(w.initial)["B"] == pytest.approx(
        statistics.fmean(outcomes) / statistics.pstdev(outcomes)
    )
    with pytest.raises(ValueError):
        MeanVariance(w.graph, False, 3, c=-1)
