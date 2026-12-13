
"""
NEUROVOLT
Paired-pulse refractory period experiments.
"""

import numpy as np
from scipy.integrate import solve_ivp

from simulation import parameters as p
from simulation.hodgkin_huxley import (
    initial_gates,
    membrane_derivatives,
    ionic_currents
)


def simulate_paired_pulses(
    current=10.0,
    pulse_duration=2.0,
    interval=5.0,
    stimulus_start=5.0,
    dt=0.01
):
    """Simulate two identical rectangular current pulses."""

    if current <= 0:
        raise ValueError("Current must be positive.")

    if pulse_duration <= 0 or interval <= 0 or dt <= 0:
        raise ValueError("Duration, interval and time step must be positive.")

    second_start = stimulus_start + interval
    duration = second_start + pulse_duration + 20.0

    n0, m0, h0 = initial_gates(p.V_REST)
    initial_state = [p.V_REST, n0, m0, h0]

    def stimulus(t):
        first = stimulus_start <= t < stimulus_start + pulse_duration
        second = second_start <= t < second_start + pulse_duration

        return current if first or second else 0.0

    t_eval = np.arange(0.0, duration + dt / 2, dt)
    t_eval = t_eval[t_eval <= duration]

    solution = solve_ivp(
        fun=lambda t, y: membrane_derivatives(t, y, stimulus(t)),
        t_span=(0.0, duration),
        y0=initial_state,
        method="RK45",
        t_eval=t_eval,
        rtol=1e-8,
        atol=1e-10,
        max_step=dt
    )

    if not solution.success:
        raise RuntimeError(solution.message)

    V, n, m, h = solution.y
    I_Na, I_K, I_L = ionic_currents(V, m, h, n)

    I_stim = np.array([stimulus(t) for t in solution.t])

    return {
        "time": solution.t,
        "voltage": V,
        "n": n,
        "m": m,
        "h": h,
        "I_Na": I_Na,
        "I_K": I_K,
        "I_L": I_L,
        "I_stim": I_stim,
        "first_stimulus_start": stimulus_start,
        "second_stimulus_start": second_start
    }


def detect_paired_spikes(result):
    """Detect upward 0 mV crossings after each stimulus."""

    time = result["time"]
    voltage = result["voltage"]

    first_start = result["first_stimulus_start"]
    second_start = result["second_stimulus_start"]

    crossings = np.where(
        (voltage[:-1] < 0.0) & (voltage[1:] >= 0.0)
    )[0] + 1

    first_spikes = [
        i for i in crossings
        if first_start <= time[i] < second_start
    ]

    second_spikes = [
        i for i in crossings
        if second_start <= time[i]
    ]

    return {
        "first_spike": len(first_spikes) > 0,
        "second_spike": len(second_spikes) > 0,
        "first_spike_count": len(first_spikes),
        "second_spike_count": len(second_spikes)
    }

def simulate_paired_pulses_variable(
    first_current=10.0,
    second_current=10.0,
    pulse_duration=2.0,
    interval=10.0,
    stimulus_start=5.0,
    dt=0.01
):
    """Simulate paired pulses with independently adjustable amplitudes."""

    if first_current <= 0 or second_current <= 0:
        raise ValueError("Stimulus currents must be positive.")

    if pulse_duration <= 0 or interval <= 0 or dt <= 0:
        raise ValueError("Timing values must be positive.")

    second_start = stimulus_start + interval
    duration = second_start + pulse_duration + 20.0

    n0, m0, h0 = initial_gates(p.V_REST)
    initial_state = [p.V_REST, n0, m0, h0]

    def stimulus(t):
        if stimulus_start <= t < stimulus_start + pulse_duration:
            return first_current

        if second_start <= t < second_start + pulse_duration:
            return second_current

        return 0.0

    t_eval = np.arange(0.0, duration + dt / 2, dt)
    t_eval = t_eval[t_eval <= duration]

    solution = solve_ivp(
        fun=lambda t, y: membrane_derivatives(t, y, stimulus(t)),
        t_span=(0.0, duration),
        y0=initial_state,
        method="RK45",
        t_eval=t_eval,
        rtol=1e-8,
        atol=1e-10,
        max_step=dt
    )

    if not solution.success:
        raise RuntimeError(solution.message)

    V, n, m, h = solution.y
    I_Na, I_K, I_L = ionic_currents(V, m, h, n)

    return {
        "time": solution.t,
        "voltage": V,
        "n": n,
        "m": m,
        "h": h,
        "I_Na": I_Na,
        "I_K": I_K,
        "I_L": I_L,
        "I_stim": np.array([stimulus(t) for t in solution.t]),
        "first_stimulus_start": stimulus_start,
        "second_stimulus_start": second_start
    }

def estimate_second_pulse_threshold(
    interval,
    first_current=10.0,
    pulse_duration=2.0,
    tolerance=0.1,
    max_current=100.0,
    stimulus_start=5.0,
    dt=0.01
):
    """Estimate the minimum second-pulse current that evokes a spike."""

    from simulation.refractory import simulate_paired_pulses_variable

    low = 0.0
    high = 1.0

    def second_spike(current):
        result = simulate_paired_pulses_variable(
            first_current=first_current,
            second_current=current,
            pulse_duration=pulse_duration,
            interval=interval,
            stimulus_start=stimulus_start,
            dt=dt
        )

        response = detect_paired_spikes(result)

        return response["first_spike"] and response["second_spike"]

    while high <= max_current:
        if second_spike(high):
            break

        low = high
        high *= 2.0

    if high > max_current:
        high = max_current

        if not second_spike(high):
            return None

    while high - low > tolerance:
        midpoint = (low + high) / 2.0

        if second_spike(midpoint):
            high = midpoint
        else:
            low = midpoint

    return high

def calculate_recovery_index(
    paired_threshold,
    single_threshold
):
    """Calculate normalized excitability recovery."""

    if single_threshold <= 0:
        raise ValueError("Single-pulse threshold must be positive.")

    if paired_threshold is None or paired_threshold <= 0:
        return None

    return float(single_threshold / paired_threshold)
