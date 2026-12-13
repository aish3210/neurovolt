
import numpy as np

from simulation.hodgkin_huxley import (
    ionic_currents,
    membrane_derivatives,
    initial_gates
)


def test_ionic_currents():
    V = -65.0
    n, m, h = initial_gates(V)

    I_Na, I_K, I_L = ionic_currents(V, m, h, n)

    assert np.isfinite(I_Na)
    assert np.isfinite(I_K)
    assert np.isfinite(I_L)


def test_membrane_derivatives():
    V = -65.0
    n, m, h = initial_gates(V)

    state = [V, n, m, h]

    derivatives = membrane_derivatives(
        0.0,
        state,
        0.0
    )

    assert len(derivatives) == 4
    assert np.all(np.isfinite(derivatives))


def test_gates_are_stationary_at_steady_state():
    V = -65.0
    n, m, h = initial_gates(V)

    state = [V, n, m, h]

    derivatives = membrane_derivatives(
        0.0,
        state,
        0.0
    )

    # At steady-state, gating derivatives should be zero.
    assert np.allclose(derivatives[1:], 0.0, atol=1e-10)
