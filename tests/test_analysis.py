
import pytest

from simulation.solver import simulate
from simulation.analysis import analyse_action_potential


def test_action_potential_measurements_are_valid():
    result = simulate(
        duration=40,
        dt=0.01,
        I_ext=10,
        stimulus_start=5,
        stimulus_duration=2
    )

    measurements = analyse_action_potential(result)

    assert measurements["peak_voltage_mV"] > 0
    assert measurements["amplitude_mV"] > 80
    assert measurements["time_to_peak_ms"] > 0
    assert measurements["ahp_minimum_mV"] < -65
    assert measurements["apd50_ms"] is not None
    assert measurements["apd50_ms"] > 0


def test_analysis_rejects_simulation_without_spike():
    result = simulate(
        duration=40,
        dt=0.01,
        I_ext=0,
        stimulus_start=5,
        stimulus_duration=2
    )

    with pytest.raises(ValueError):
        analyse_action_potential(result)
