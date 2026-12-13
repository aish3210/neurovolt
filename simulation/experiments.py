
"""
NEUROVOLT
Strength-duration experiment utilities.

Threshold criterion:
An action potential is detected when membrane voltage
crosses 0 mV in the upward direction.
"""

import numpy as np
from simulation.solver import simulate


def produces_spike(
    current,
    pulse_duration,
    stimulus_start=5.0,
    dt=0.01
):
    """Return True if the simulation produces an upward 0 mV crossing."""

    simulation_duration = stimulus_start + pulse_duration + 20.0

    result = simulate(
        duration=simulation_duration,
        dt=dt,
        I_ext=current,
        stimulus_start=stimulus_start,
        stimulus_duration=pulse_duration
    )

    voltage = result["voltage"]

    return bool(
        np.any((voltage[:-1] < 0.0) & (voltage[1:] >= 0.0))
    )


def estimate_threshold(
    pulse_duration,
    tolerance=0.01,
    max_current=100.0,
    stimulus_start=5.0,
    dt=0.01
):
    """Estimate the minimum current producing an action potential."""

    if pulse_duration <= 0:
        raise ValueError("Pulse duration must be positive.")

    if tolerance <= 0 or max_current <= 0:
        raise ValueError("Tolerance and maximum current must be positive.")

    low = 0.0
    high = 1.0

    while high <= max_current:
        if produces_spike(
            high, pulse_duration, stimulus_start, dt
        ):
            break

        low = high
        high *= 2.0

    if high > max_current:
        high = max_current

        if not produces_spike(
            high, pulse_duration, stimulus_start, dt
        ):
            return None

    while high - low > tolerance:
        midpoint = (low + high) / 2.0

        if produces_spike(
            midpoint, pulse_duration, stimulus_start, dt
        ):
            high = midpoint
        else:
            low = midpoint

    return high


def strength_duration_curve(
    durations,
    tolerance=0.01,
    max_current=100.0,
    stimulus_start=5.0,
    dt=0.01
):
    """Estimate threshold current for each supplied pulse duration."""

    results = []

    for duration in durations:
        threshold = estimate_threshold(
            pulse_duration=float(duration),
            tolerance=tolerance,
            max_current=max_current,
            stimulus_start=stimulus_start,
            dt=dt
        )

        results.append({
            "duration_ms": float(duration),
            "threshold_uA_cm2": threshold
        })

    return results


def estimate_chronaxie(
    rheobase,
    max_duration=50.0,
    duration_tolerance=0.01,
    stimulus_start=5.0,
    dt=0.01
):
    """
    Estimate chronaxie at twice the supplied rheobase.

    Rheobase must be supplied by the caller. If it is estimated
    from a finite pulse duration, the resulting chronaxie is
    also an approximation.
    """

    if rheobase <= 0:
        raise ValueError("Rheobase must be positive.")

    target_current = 2.0 * rheobase

    low = 0.01
    high = float(max_duration)

    if produces_spike(
        target_current, low, stimulus_start, dt
    ):
        return low

    if not produces_spike(
        target_current, high, stimulus_start, dt
    ):
        return None

    while high - low > duration_tolerance:
        midpoint = (low + high) / 2.0

        if produces_spike(
            target_current, midpoint, stimulus_start, dt
        ):
            high = midpoint
        else:
            low = midpoint

    return high
