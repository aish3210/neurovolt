
import numpy as np

from simulation.solver import simulate


def test_simulation_runs():
    result = simulate(duration=20.0, dt=0.01)

    assert len(result["time"]) > 0
    assert np.all(np.isfinite(result["voltage"]))


def test_resting_state_stability():
    result = simulate(duration=20.0, dt=0.01)

    voltage = result["voltage"]

    assert np.allclose(voltage, -65.0, atol=0.1)


def test_gating_variables_remain_bounded():
    result = simulate(duration=20.0, dt=0.01)

    for gate in ["n", "m", "h"]:
        assert np.all(result[gate] >= 0.0)
        assert np.all(result[gate] <= 1.0)


def test_current_traces_are_finite():
    result = simulate(duration=20.0, dt=0.01)

    for current in ["I_Na", "I_K", "I_L"]:
        assert np.all(np.isfinite(result[current]))
