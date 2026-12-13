
import pytest

from simulation.experiments import (
    produces_spike,
    estimate_threshold,
    strength_duration_curve,
    estimate_chronaxie
)


def test_subthreshold_stimulus_does_not_spike():
    assert not produces_spike(2.0, 2.0)


def test_suprathreshold_stimulus_produces_spike():
    assert produces_spike(10.0, 2.0)


def test_threshold_is_between_sub_and_superthreshold():
    threshold = estimate_threshold(2.0)

    assert threshold is not None
    assert 2.0 < threshold < 10.0


def test_strength_duration_threshold_decreases():
    results = strength_duration_curve([1.0, 2.0, 5.0])

    thresholds = [
        item["threshold_uA_cm2"]
        for item in results
    ]

    assert all(value is not None for value in thresholds)
    assert thresholds[0] > thresholds[1] > thresholds[2]


def test_chronaxie_is_positive():
    chronaxie = estimate_chronaxie(
        rheobase=2.25,
        max_duration=50.0
    )

    assert chronaxie is not None
    assert chronaxie > 0
