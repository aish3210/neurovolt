
import pytest

from simulation.refractory import (
    simulate_paired_pulses_variable,
    detect_paired_spikes,
    estimate_second_pulse_threshold,
    calculate_recovery_index
)


def test_both_pulses_produce_action_potentials():
    result = simulate_paired_pulses_variable(
        first_current=10.0,
        second_current=10.0,
        pulse_duration=2.0,
        interval=15.0,
        dt=0.01
    )

    response = detect_paired_spikes(result)

    assert response["first_spike"] is True
    assert response["second_spike"] is True


def test_second_pulse_amplitude_changes_response():
    weak_result = simulate_paired_pulses_variable(
        first_current=10.0,
        second_current=4.0,
        pulse_duration=2.0,
        interval=15.0,
        dt=0.01
    )

    strong_result = simulate_paired_pulses_variable(
        first_current=10.0,
        second_current=15.0,
        pulse_duration=2.0,
        interval=15.0,
        dt=0.01
    )

    weak_response = detect_paired_spikes(weak_result)
    strong_response = detect_paired_spikes(strong_result)

    assert weak_response["first_spike"] is True
    assert weak_response["second_spike"] is False

    assert strong_response["first_spike"] is True
    assert strong_response["second_spike"] is True


def test_second_pulse_threshold_is_positive():
    threshold = estimate_second_pulse_threshold(
        interval=15.0,
        first_current=10.0,
        pulse_duration=2.0,
        tolerance=0.5,
        max_current=20.0,
        dt=0.01
    )

    assert threshold is not None
    assert threshold > 0
    assert threshold < 20.0


def test_no_recovery_threshold_within_tested_range():
    threshold = estimate_second_pulse_threshold(
        interval=5.0,
        first_current=10.0,
        pulse_duration=2.0,
        tolerance=0.5,
        max_current=100.0,
        dt=0.01
    )

    assert threshold is None


def test_recovery_index_calculation():
    assert calculate_recovery_index(5.0, 10.0) == 2.0
    assert calculate_recovery_index(10.0, 10.0) == 1.0
    assert calculate_recovery_index(20.0, 10.0) == 0.5
    assert calculate_recovery_index(None, 10.0) is None


def test_recovery_index_rejects_invalid_single_threshold():
    with pytest.raises(ValueError):
        calculate_recovery_index(5.0, 0.0)
