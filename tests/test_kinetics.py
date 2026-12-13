
import numpy as np

from simulation.hodgkin_huxley import (
    alpha_n,
    alpha_m,
    initial_gates
)


def test_singularities():
    assert np.isclose(alpha_n(-55.0), 0.1)
    assert np.isclose(alpha_m(-40.0), 1.0)


def test_initial_gates():
    n, m, h = initial_gates(-65.0)

    assert 0.0 <= n <= 1.0
    assert 0.0 <= m <= 1.0
    assert 0.0 <= h <= 1.0
