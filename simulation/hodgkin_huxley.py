
"""
NEUROVOLT
Hodgkin-Huxley ion channel kinetics.

Calculates the rate constants and steady-state
values of the sodium and potassium channel gates.
"""

import numpy as np
from simulation import parameters as p

def alpha_n(V):
    """Potassium activation rate."""
    x = V + 55.0

    if np.isclose(x, 0.0):
        return 0.1

    return 0.01 * x / (1.0 - np.exp(-x / 10.0))


def beta_n(V):
    """Potassium deactivation rate."""
    return 0.125 * np.exp(-(V + 65.0) / 80.0)


def alpha_m(V):
    """Sodium activation rate."""
    x = V + 40.0

    if np.isclose(x, 0.0):
        return 1.0

    return 0.1 * x / (1.0 - np.exp(-x / 10.0))


def beta_m(V):
    """Sodium deactivation rate."""
    return 4.0 * np.exp(-(V + 65.0) / 18.0)


def alpha_h(V):
    """Sodium inactivation rate."""
    return 0.07 * np.exp(-(V + 65.0) / 20.0)


def beta_h(V):
    """Sodium recovery rate."""
    return 1.0 / (1.0 + np.exp(-(V + 35.0) / 10.0))


def steady_state(alpha, beta):
    """Calculate the steady-state gating value."""
    return alpha / (alpha + beta)


def initial_gates(V):
    """Calculate initial gating values at a given voltage."""

    n = steady_state(alpha_n(V), beta_n(V))
    m = steady_state(alpha_m(V), beta_m(V))
    h = steady_state(alpha_h(V), beta_h(V))

    return n, m, h

def ionic_currents(V, m, h, n):
    """
    Calculate sodium, potassium and leak currents.

    Voltage: mV
    Current density: uA/cm²
    """

    I_Na = p.G_NA * (m ** 3) * h * (V - p.E_NA)
    I_K = p.G_K * (n ** 4) * (V - p.E_K)
    I_L = p.G_L * (V - p.E_L)

    return I_Na, I_K, I_L


def membrane_derivatives(t, state, I_ext):
    """
    Calculate the derivatives of membrane voltage
    and the three gating variables.

    State order: [V, n, m, h]
    """

    V, n, m, h = state

    # Calculate ionic currents
    I_Na, I_K, I_L = ionic_currents(V, m, h, n)

    # Membrane voltage equation
    dV_dt = (I_ext - I_Na - I_K - I_L) / p.CM

    # Gating variable equations
    dn_dt = alpha_n(V) * (1 - n) - beta_n(V) * n
    dm_dt = alpha_m(V) * (1 - m) - beta_m(V) * m
    dh_dt = alpha_h(V) * (1 - h) - beta_h(V) * h

    return np.array([dV_dt, dn_dt, dm_dt, dh_dt])

def gating_kinetics(V):
    """
    Calculate steady-state values and time constants
    for all three Hodgkin-Huxley gating variables.

    Voltage: mV
    Time constants: ms
    """

    rates = {
        "n": (alpha_n(V), beta_n(V)),
        "m": (alpha_m(V), beta_m(V)),
        "h": (alpha_h(V), beta_h(V))
    }

    results = {}

    for gate, (alpha, beta) in rates.items():
        results[gate] = {
            "alpha": alpha,
            "beta": beta,
            "steady_state": steady_state(alpha, beta),
            "tau": 1.0 / (alpha + beta)
        }

    return results
