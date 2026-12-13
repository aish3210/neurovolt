
"""
NEUROVOLT
Action potential waveform analysis.
"""

import numpy as np


def analyse_action_potential(result, stimulus_start=5.0):
    """
    Extract waveform measurements from a simulation.

    Assumes a single action potential occurs after stimulus onset.
    """

    time = np.asarray(result["time"])
    voltage = np.asarray(result["voltage"])

    if len(time) != len(voltage) or len(time) < 3:
        raise ValueError("Time and voltage arrays are invalid.")

    if not np.all(np.isfinite(time)) or not np.all(np.isfinite(voltage)):
        raise ValueError("Simulation contains non-finite values.")

    baseline_mask = time < stimulus_start

    if not np.any(baseline_mask):
        raise ValueError("Insufficient pre-stimulus data.")

    resting_potential = float(np.mean(voltage[baseline_mask]))

    post_stimulus_indices = np.where(time >= stimulus_start)[0]

    peak_index = post_stimulus_indices[
        np.argmax(voltage[post_stimulus_indices])
    ]

    peak_voltage = float(voltage[peak_index])

    if peak_voltage <= 0:
        raise ValueError("No action potential detected.")

    # Detect the upward crossing of 0 mV.
    spike_onset_candidates = np.where(
        (voltage[:peak_index] < 0.0)
        & (voltage[1:peak_index + 1] >= 0.0)
    )[0]

    if len(spike_onset_candidates) == 0:
        raise ValueError("No upward 0 mV crossing detected.")

    rising_spike_index = spike_onset_candidates[0] + 1

    amplitude = peak_voltage - resting_potential
    half_amplitude_voltage = resting_potential + amplitude / 2

    rising_candidates = np.where(
        (voltage[:peak_index] < half_amplitude_voltage)
        & (voltage[1:peak_index + 1] >= half_amplitude_voltage)
    )[0]

    falling_candidates = np.where(
        (voltage[peak_index:-1] >= half_amplitude_voltage)
        & (voltage[peak_index + 1:] < half_amplitude_voltage)
    )[0]

    apd50 = None

    if len(rising_candidates) and len(falling_candidates):
        rising_index = rising_candidates[-1]
        falling_index = peak_index + falling_candidates[0]

        apd50 = float(time[falling_index] - time[rising_index])

    recovery_voltage = voltage[peak_index:]

    ahp_index = peak_index + np.argmin(recovery_voltage)
    ahp_voltage = float(voltage[ahp_index])

    return {
        "resting_potential_mV": resting_potential,
        "peak_voltage_mV": peak_voltage,
        "amplitude_mV": float(amplitude),
        "time_to_peak_ms": float(
            time[peak_index] - time[rising_spike_index]
        ),
        "ahp_minimum_mV": ahp_voltage,
        "ahp_magnitude_mV": float(resting_potential - ahp_voltage),
        "apd50_ms": apd50
    }
