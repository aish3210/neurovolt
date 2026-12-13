
"""
NEUROVOLT
Numerical Hodgkin-Huxley simulation engine.
"""

import numpy as np
from scipy.integrate import solve_ivp

from simulation import parameters as p
from simulation.hodgkin_huxley import (
    initial_gates,
    membrane_derivatives,
    ionic_currents
)


def simulate(
    duration=50.0,
    dt=0.01,
    I_ext=0.0,
    V_initial=None,
    stimulus_start=5.0,
    stimulus_duration=2.0
):
    """
    Simulate a single-compartment Hodgkin-Huxley neuron.

    I_ext is the amplitude of a rectangular current pulse.
    """

    if duration <= 0:
        raise ValueError("Duration must be positive.")

    if dt <= 0:
        raise ValueError("Time step must be positive.")

    if stimulus_start < 0 or stimulus_duration < 0:
        raise ValueError("Stimulus timing cannot be negative.")

    if V_initial is None:
        V_initial = p.V_REST

    n0, m0, h0 = initial_gates(V_initial)
    initial_state = [V_initial, n0, m0, h0]

    def stimulus(t):
        if stimulus_start <= t < stimulus_start + stimulus_duration:
            return I_ext
        return 0.0

    t_eval = np.arange(0.0, duration + dt / 2, dt)
    t_eval = t_eval[t_eval <= duration]

    solution = solve_ivp(
        fun=lambda t, y: membrane_derivatives(
            t, y, stimulus(t)
        ),
        t_span=(0.0, duration),
        y0=initial_state,
        method="RK45",
        t_eval=t_eval,
        rtol=1e-8,
        atol=1e-10,
        max_step=dt
    )

    if not solution.success:
        raise RuntimeError(
            f"Simulation failed: {solution.message}"
        )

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
        "I_stim": I_stim
    }
