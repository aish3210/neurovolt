
import streamlit as st
import numpy as np
import plotly.graph_objects as go
import plotly.io as pio
import pandas as pd
from plotly.subplots import make_subplots
from components.lightfall import render_lightfall
from simulation.solver import simulate
from simulation.refractory import (
    simulate_paired_pulses,
    detect_paired_spikes,
    simulate_paired_pulses_variable,
    estimate_second_pulse_threshold,
    calculate_recovery_index
)

from simulation.analysis import analyse_action_potential
from simulation.hodgkin_huxley import gating_kinetics
from simulation.experiments import (
    strength_duration_curve,
    estimate_chronaxie
)


# --------------------------------------------------
# PAGE CONFIGURATION
# --------------------------------------------------

st.set_page_config(
    page_title="NEUROVOLT | Simulation Laboratory",
    page_icon="N",
    layout="wide"
)
# --------------------------------------------------
# GLOBAL APPLICATION STYLING
# --------------------------------------------------

from pathlib import Path

css_path = Path(__file__).parent / "assets" / "style.css"

with open(css_path, encoding="utf-8") as css_file:
    st.markdown(
        f"<style>{css_file.read()}</style>",
        unsafe_allow_html=True
    )
# --------------------------------------------------
# NEUROVOLT SCIENTIFIC PLOT THEME
# --------------------------------------------------

neurovolt_theme = go.layout.Template(
    layout=go.Layout(
        paper_bgcolor="#080B0D",
        plot_bgcolor="#11181D",
        font=dict(
            family="Smooch Sans, sans-serif",
            size=12,
            color="#DCE4EC"
        ),
        title=dict(
            font=dict(
                family="Smooch Sans, sans-serif",
                size=25,
                color="#F2F5F7"
            )
        ),
        xaxis=dict(
            showgrid=True,
            gridcolor="#242424",
            zeroline=True,
            zerolinecolor="#414141",
            linecolor="#414141",
            ticks="outside",
            tickcolor="#414141"
        ),
        yaxis=dict(
            showgrid=True,
            gridcolor="#242424",
            zeroline=True,
            zerolinecolor="#414141",
            linecolor="#414141",
            ticks="outside",
            tickcolor="#414141"
        ),
        legend=dict(
            bgcolor="rgba(0,0,0,0)",
            font=dict(color="#C1CCD6")
        ),
        hoverlabel=dict(
            bgcolor="#111111",
            bordercolor="#49647B",
            font=dict(
                family="Smooch Sans, sans-serif",
                color="#F2F5F7"
            )
        )
    )
)

pio.templates["neurovolt"] = neurovolt_theme

# --------------------------------------------------
# LANDING SECTION
# --------------------------------------------------

with st.container(key="hero"):
    st.title("NEUROVOLT")

    st.markdown(
    """
    <div style="width:100%; text-align:center;">
        <p style="
            display:block;
            width:100%;
            max-width:900px;
            margin:0 auto 1.2rem auto;
            text-align:center;
            font-family:'Smooch Sans', sans-serif;
            font-size:clamp(1.6rem, 3vw, 2.4rem);
            line-height:1.2;
            color:#DCE8F0;
        ">
            An interactive laboratory for investigating membrane
            excitability through the Hodgkin-Huxley
            single-compartment model.
        </p>
    </div>
    """,
    unsafe_allow_html=True
)

    render_lightfall(height=430)

st.divider()

st.header("Simulation Laboratory")

st.write(
    "Investigate membrane excitability by varying "
    "stimulus amplitude, pulse duration and simulation time."
)


# --------------------------------------------------
# SIMULATION CONTROLS
# --------------------------------------------------

st.subheader("Experimental Parameters")

col1, col2, col3 = st.columns(3)

with col1:
    current = st.slider(
        "Stimulus amplitude (µA/cm²)",
        min_value=0.0,
        max_value=30.0,
        value=10.0,
        step=0.5
    )

with col2:
    pulse_duration = st.slider(
        "Stimulus duration (ms)",
        min_value=0.5,
        max_value=10.0,
        value=2.0,
        step=0.5
    )

with col3:
    simulation_duration = st.slider(
        "Simulation duration (ms)",
        min_value=20,
        max_value=100,
        value=30,
        step=5
    )


# --------------------------------------------------
# RUN SIMULATION
# --------------------------------------------------

run_simulation = st.button(
    "Run simulation",
    type="primary",
    use_container_width=True
)


if run_simulation:

    result = simulate(
        duration=float(simulation_duration),
        dt=0.01,
        I_ext=float(current),
        stimulus_start=5.0,
        stimulus_duration=float(pulse_duration)
    )
    st.session_state["last_simulation_result"] = result
    st.session_state["last_simulation_start"] = 5.0

    time = result["time"]
    voltage = result["voltage"]

    peak_voltage = float(np.max(voltage))
    minimum_voltage = float(np.min(voltage))

    # --------------------------------------------------
    # MEASUREMENTS
    # --------------------------------------------------

    st.divider()
    st.subheader("Simulation Results")

    metric1, metric2, metric3 = st.columns(3)

    metric1.metric(
        "Peak membrane voltage",
        f"{peak_voltage:.2f} mV"
    )

    metric2.metric(
        "Minimum membrane voltage",
        f"{minimum_voltage:.2f} mV"
    )

    metric3.metric(
        "Final membrane voltage",
        f"{voltage[-1]:.2f} mV"
    )

    # --------------------------------------------------
    # VOLTAGE AND STIMULUS GRAPHS
    # --------------------------------------------------

    st.subheader("Membrane Response")

    fig = make_subplots(
        rows=2,
        cols=1,
        shared_xaxes=True,
        vertical_spacing=0.12,
        subplot_titles=(
            "Membrane Voltage",
            "Injected Current"
        )
    )

    fig.add_trace(
        go.Scatter(
            x=time,
            y=voltage,
            mode="lines",
            name="Membrane voltage",
            line=dict(color="#D97745", width=2)
        ),
        row=1,
        col=1
    )

    fig.add_trace(
        go.Scatter(
            x=time,
            y=result["I_stim"],
            mode="lines",
            name="Injected current",
            line=dict(color="#668C78", width=2)
        ),
        row=2,
        col=1
    )

    fig.update_xaxes(
        title_text="Time (ms)",
        row=2,
        col=1
    )

    fig.update_yaxes(
        title_text="Voltage (mV)",
        row=1,
        col=1
    )

    fig.update_yaxes(
        title_text="Current (µA/cm²)",
        row=2,
        col=1
    )

    fig.update_layout(
        template="neurovolt",
        height=650,
        showlegend=False,
        margin=dict(l=20, r=20, t=60, b=20)
    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )

    # --------------------------------------------------
    # IONIC CURRENT GRAPHS
    # --------------------------------------------------

    st.subheader("Ionic Currents")

    current_fig = go.Figure()

    current_fig.add_trace(
        go.Scatter(
            x=time,
            y=result["I_Na"],
            name="Sodium current",
            line=dict(color="#D97745")
        )
    )

    current_fig.add_trace(
        go.Scatter(
            x=time,
            y=result["I_K"],
            name="Potassium current",
            line=dict(color="#668C78")
        )
    )

    current_fig.add_trace(
        go.Scatter(
            x=time,
            y=result["I_L"],
            name="Leak current",
            line=dict(color="#65758B")
        )
    )

    current_fig.update_layout(
        template="neurovolt",
        height=400,
        xaxis_title="Time (ms)",
        yaxis_title="Current density (µA/cm²)",
        hovermode="x unified"
    )

    st.plotly_chart(
        current_fig,
        use_container_width=True
    )

    # --------------------------------------------------
    # DATA EXPORT
    # --------------------------------------------------

    st.subheader("Experimental Data")

    import pandas as pd

    data = pd.DataFrame({
        "Time (ms)": time,
        "Voltage (mV)": voltage,
        "Sodium current (µA/cm²)": result["I_Na"],
        "Potassium current (µA/cm²)": result["I_K"],
        "Leak current (µA/cm²)": result["I_L"],
        "Injected current (µA/cm²)": result["I_stim"],
        "n": result["n"],
        "m": result["m"],
        "h": result["h"]
    })

    st.download_button(
        label="Download simulation data (CSV)",
        data=data.to_csv(index=False).encode("utf-8"),
        file_name="neurovolt_simulation.csv",
        mime="text/csv"
    )

else:

        st.info(
        "Adjust the experimental parameters and select "
        "'Run simulation' to generate your first experiment."
    )

# --------------------------------------------------
# ACTION POTENTIAL ANALYSIS
# --------------------------------------------------

st.divider()
st.header("Action Potential Analysis")

st.write(
    "Quantitative waveform measurements from the "
    "most recently completed simulation."
)

if "last_simulation_result" in st.session_state:

    latest_result = st.session_state["last_simulation_result"]
    stimulus_start = st.session_state["last_simulation_start"]

    try:
        measurements = analyse_action_potential(
            latest_result,
            stimulus_start=stimulus_start
        )

        st.subheader("Waveform measurements")

        metric1, metric2, metric3 = st.columns(3)

        metric1.metric(
            "Resting potential",
            f'{measurements["resting_potential_mV"]:.2f} mV'
        )

        metric2.metric(
            "Peak voltage",
            f'{measurements["peak_voltage_mV"]:.2f} mV'
        )

        metric3.metric(
            "Action potential amplitude",
            f'{measurements["amplitude_mV"]:.2f} mV'
        )

        metric4, metric5, metric6 = st.columns(3)

        metric4.metric(
            "Time to peak from 0 mV",
            f'{measurements["time_to_peak_ms"]:.2f} ms'
        )

        metric5.metric(
            "Afterhyperpolarisation",
            f'{measurements["ahp_minimum_mV"]:.2f} mV'
        )

        apd50 = measurements["apd50_ms"]

        metric6.metric(
            "APD50",
            f"{apd50:.2f} ms" if apd50 is not None else "Unavailable"
        )

        st.caption(
            "Time to peak is measured from the upward 0 mV crossing. "
            "APD50 is measured relative to the resting-to-peak "
            "voltage amplitude."
        )

    except ValueError as error:
        st.warning(str(error))

else:
    st.info(
        "Run a simulation in the Simulation Laboratory "
        "to generate waveform measurements."
    )

# --------------------------------------------------
# ION CHANNEL EXPLORER
# --------------------------------------------------

st.divider()

st.header("Ion Channel Explorer")

st.write(
    "Explore how membrane voltage influences the "
    "activation and inactivation kinetics of ion channels."
)

selected_voltage = st.slider(
    "Membrane voltage (mV)",
    min_value=-100.0,
    max_value=50.0,
    value=-65.0,
    step=1.0,
    key="channel_voltage"
)

kinetics = gating_kinetics(selected_voltage)

# Effective voltage-dependent conductances
from simulation import parameters as p

m_inf = kinetics["m"]["steady_state"]
h_inf = kinetics["h"]["steady_state"]
n_inf = kinetics["n"]["steady_state"]

g_na_effective = p.G_NA * (m_inf ** 3) * h_inf
g_k_effective = p.G_K * (n_inf ** 4)


# Display selected-voltage measurements
st.subheader("Gate properties at selected voltage")

gate_col1, gate_col2, gate_col3 = st.columns(3)

for column, gate, description in [
    (gate_col1, "m", "Sodium activation"),
    (gate_col2, "h", "Sodium inactivation"),
    (gate_col3, "n", "Potassium activation")
]:
    column.metric(
        description,
        f'{kinetics[gate]["steady_state"]:.4f}',
        f'τ = {kinetics[gate]["tau"]:.3f} ms'
    )

# Calculate voltage-dependent curves

st.subheader("Effective channel conductance")

conductance_col1, conductance_col2 = st.columns(2)

conductance_col1.metric(
    "Sodium conductance",
    f"{g_na_effective:.4f} mS/cm²"
)

conductance_col2.metric(
    "Potassium conductance",
    f"{g_k_effective:.4f} mS/cm²"
)

voltages = np.arange(-100.0, 51.0, 1.0)

curve_data = {
    gate: [
        gating_kinetics(float(v))[gate]["steady_state"]
        for v in voltages
    ]
    for gate in ["m", "h", "n"]
}

tau_data = {
    gate: [
        gating_kinetics(float(v))[gate]["tau"]
        for v in voltages
    ]
    for gate in ["m", "h", "n"]
}

# Steady-state graph

# --------------------------------------------------
# VOLTAGE-DEPENDENT CONDUCTANCE
# --------------------------------------------------

st.subheader("Voltage–Conductance Relationship")

g_na_curve = [
    p.G_NA
    * (gating_kinetics(float(v))["m"]["steady_state"] ** 3)
    * gating_kinetics(float(v))["h"]["steady_state"]
    for v in voltages
]

g_k_curve = [
    p.G_K
    * (gating_kinetics(float(v))["n"]["steady_state"] ** 4)
    for v in voltages
]

conductance_fig = go.Figure()

conductance_fig.add_trace(
    go.Scatter(
        x=voltages,
        y=g_na_curve,
        mode="lines",
        name="Sodium conductance",
        line=dict(color="#D97745", width=2)
    )
)

conductance_fig.add_trace(
    go.Scatter(
        x=voltages,
        y=g_k_curve,
        mode="lines",
        name="Potassium conductance",
        line=dict(color="#668C78", width=2)
    )
)

conductance_fig.add_vline(
    x=selected_voltage,
    line_dash="dot",
    line_color="#333333"
)

conductance_fig.update_layout(
    template="neurovolt",
    height=420,
    xaxis_title="Membrane voltage (mV)",
    yaxis_title="Effective conductance (mS/cm²)",
    hovermode="x unified",
    legend=dict(orientation="h", y=1.12)
)

st.plotly_chart(
    conductance_fig,
    use_container_width=True
)

st.subheader("Steady-state gating")

steady_fig = go.Figure()

gate_colors = {
    "m": "#D97745",
    "h": "#65758B",
    "n": "#668C78"
}

for gate, label in [
    ("m", "Sodium activation (m∞)"),
    ("h", "Sodium inactivation (h∞)"),
    ("n", "Potassium activation (n∞)")
]:
    steady_fig.add_trace(
        go.Scatter(
            x=voltages,
            y=curve_data[gate],
            mode="lines",
            name=label,
            line=dict(color=gate_colors[gate], width=2)
        )
    )

    steady_fig.add_trace(
        go.Scatter(
            x=[selected_voltage],
            y=[kinetics[gate]["steady_state"]],
            mode="markers",
            showlegend=False,
            marker=dict(
                color=gate_colors[gate],
                size=10,
                line=dict(color="white", width=1)
            )
        )
    )

steady_fig.add_vline(
    x=selected_voltage,
    line_dash="dot",
    line_color="#333333"
)

steady_fig.update_layout(
    template="neurovolt",
    height=450,
    xaxis_title="Membrane voltage (mV)",
    yaxis_title="Steady-state gating value",
    yaxis=dict(range=[0, 1]),
    hovermode="x unified"
)

st.plotly_chart(
    steady_fig,
    use_container_width=True
)

# Time constant graph
st.subheader("Voltage-dependent time constants")

tau_fig = go.Figure()

for gate, label in [
    ("m", "Sodium activation (τm)"),
    ("h", "Sodium inactivation (τh)"),
    ("n", "Potassium activation (τn)")
]:
    tau_fig.add_trace(
        go.Scatter(
            x=voltages,
            y=tau_data[gate],
            mode="lines",
            name=label,
            line=dict(color=gate_colors[gate], width=2)
        )
    )

    tau_fig.add_trace(
        go.Scatter(
            x=[selected_voltage],
            y=[kinetics[gate]["tau"]],
            mode="markers",
            showlegend=False,
            marker=dict(color=gate_colors[gate], size=10)
        )
    )

tau_fig.add_vline(
    x=selected_voltage,
    line_dash="dot",
    line_color="#333333"
)

tau_fig.update_layout(
    template="neurovolt",
    height=450,
    xaxis_title="Membrane voltage (mV)",
    yaxis_title="Time constant (ms)",
    hovermode="x unified"
)

st.plotly_chart(
    tau_fig,
    use_container_width=True
)

# ============================================================
# EXPERIMENT STUDIO
# ============================================================

st.divider()
st.header("Experiment Studio")
st.write(
    "Investigate how stimulus duration influences the "
    "current required to trigger an action potential."
)

st.subheader("Strength–duration experiment")

col1, col2 = st.columns(2)

with col1:
    max_duration = st.slider(
        "Maximum pulse duration (ms)",
        min_value=5.0,
        max_value=50.0,
        value=20.0,
        step=5.0
    )

with col2:
    number_of_durations = st.slider(
        "Number of measurements",
        min_value=4,
        max_value=10,
        value=7
    )

durations = np.geomspace(
    0.5,
    max_duration,
    number_of_durations
)

st.caption(
    "Pulse durations are distributed logarithmically "
    "to capture both short and long stimulus responses."
)

if st.button("Run strength–duration experiment"):
    with st.spinner("Running simulations..."):
        experiment_results = strength_duration_curve(
            durations,
            tolerance=0.01,
            max_current=100.0
        )

    st.session_state["strength_duration_results"] = (
        experiment_results
    )

if "strength_duration_results" in st.session_state:

    results = st.session_state["strength_duration_results"]

    valid_results = [
        item for item in results
        if item["threshold_uA_cm2"] is not None
    ]

    if valid_results:

        df = pd.DataFrame(valid_results)

        st.subheader("Experimental results")
        st.dataframe(
            df,
            use_container_width=True,
            hide_index=True
        )

        fig = go.Figure()

        fig.add_trace(
            go.Scatter(
                x=df["duration_ms"],
                y=df["threshold_uA_cm2"],
                mode="lines+markers",
                name="Threshold current",
                line=dict(color="#D47B45", width=3),
                marker=dict(size=9)
            )
        )

        fig.update_layout(
            template="neurovolt",
            height=450,
            xaxis=dict(
                title="Stimulus duration (ms)",
                type="log"
            ),
            yaxis_title="Threshold current (µA/cm²)",
            hovermode="x unified"
        )

        st.plotly_chart(
            fig,
            use_container_width=True
        )

        # Finite-duration rheobase approximation
        longest_result = max(
            valid_results,
            key=lambda item: item["duration_ms"]
        )

        rheobase = longest_result["threshold_uA_cm2"]

        st.subheader("Excitability measurements")

        metric1, metric2 = st.columns(2)

        metric1.metric(
            "Estimated rheobase",
            f"{rheobase:.3f} µA/cm²"
        )

        chronaxie = estimate_chronaxie(
            rheobase=rheobase,
            max_duration=50.0,
            duration_tolerance=0.01
        )

        if chronaxie is not None:
            metric2.metric(
                "Estimated chronaxie",
                f"{chronaxie:.3f} ms"
            )
        else:
            metric2.metric(
                "Estimated chronaxie",
                "Not determined"
            )

        st.caption(
            "Rheobase is approximated using the threshold "
            "at the longest tested pulse duration. "
            "Chronaxie is the pulse duration required at "
            "twice that estimated rheobase. Both values "
            "depend on the tested duration range and "
            "numerical threshold resolution."
        )

        csv_data = df.to_csv(index=False).encode("utf-8")

        st.download_button(
            "Download experimental data (CSV)",
            data=csv_data,
            file_name="neurovolt_strength_duration.csv",
            mime="text/csv"
        )

    else:
        st.warning(
            "No action potentials were detected in the "
            "tested current range."
        )

# ============================================================
# REFRACTORY PERIOD LABORATORY
# ============================================================

st.divider()
st.header("Refractory Period Laboratory")

st.write(
    "Investigate how neuronal excitability changes "
    "following an action potential using paired-pulse stimulation."
)

st.subheader("Paired-pulse configuration")

col1, col2 = st.columns(2)

with col1:
    first_current = st.slider(
        "First stimulus amplitude (uA/cm^2)",
        min_value=5.0,
        max_value=30.0,
        value=10.0,
        step=1.0,
        key="refractory_first_current"
    )

    second_current = st.slider(
        "Second stimulus amplitude (uA/cm^2)",
        min_value=1.0,
        max_value=50.0,
        value=10.0,
        step=1.0,
        key="refractory_second_current"
    )

with col2:
    pulse_duration = st.slider(
        "Pulse duration (ms)",
        min_value=0.5,
        max_value=5.0,
        value=2.0,
        step=0.5,
        key="refractory_pulse_duration"
    )

    interval = st.slider(
        "Inter-pulse interval (ms)",
        min_value=2.0,
        max_value=50.0,
        value=15.0,
        step=0.5,
        key="refractory_interval"
    )

if st.button("Run paired-pulse experiment"):

    with st.spinner("Simulating paired-pulse response..."):

        paired_result = simulate_paired_pulses_variable(
    first_current=first_current,
    second_current=second_current,
    pulse_duration=pulse_duration,
    interval=interval,
    dt=0.01
)

        paired_response = detect_paired_spikes(paired_result)

        st.session_state["paired_result"] = paired_result
        st.session_state["paired_response"] = paired_response

if "paired_result" in st.session_state:

    paired_result = st.session_state["paired_result"]
    paired_response = st.session_state["paired_response"]

    st.subheader("Membrane response")

    fig = go.Figure()

    fig.add_trace(
        go.Scatter(
            x=paired_result["time"],
            y=paired_result["voltage"],
            mode="lines",
            name="Membrane voltage",
            line=dict(color="#4F8068", width=2)
        )
    )

    fig.add_hline(
        y=0,
        line_dash="dot",
        line_color="#888888"
    )

    fig.add_trace(
        go.Scatter(
            x=paired_result["time"],
            y=paired_result["I_stim"],
            mode="lines",
            name="Stimulus current",
            yaxis="y2",
            line=dict(color="#D47B45", width=2)
        )
    )

    fig.update_layout(
        template="neurovolt",
        height=500,
        xaxis_title="Time (ms)",
        yaxis=dict(title="Membrane voltage (mV)"),
        yaxis2=dict(
            title="Stimulus current (uA/cm^2)",
            overlaying="y",
            side="right",
            showgrid=False
        ),
        hovermode="x unified",
        legend=dict(orientation="h", y=1.12)
    )

    st.plotly_chart(fig, use_container_width=True)

    st.subheader("Response classification")

    metric1, metric2 = st.columns(2)

    metric1.metric(
        "First stimulus",
        "Action potential detected"
        if paired_response["first_spike"]
        else "No action potential"
    )

    metric2.metric(
        "Second stimulus",
        "Action potential detected"
        if paired_response["second_spike"]
        else "No action potential"
    )

    st.caption(
        "Action potentials are detected using upward "
        "crossings of 0 mV. This is an operational detection criterion."
    )

st.divider()

st.subheader("Refractory recovery curve")

st.write(
    "Estimate the second-pulse threshold at different "
    "inter-pulse intervals."
)

if st.button("Calculate recovery curve"):

    intervals = [5, 7.5, 10, 11, 12, 15, 20, 25, 30, 40, 50]

    recovery_results = []

    from simulation.experiments import estimate_threshold

    single_threshold = estimate_threshold(
        pulse_duration=2.0,
        tolerance=0.01
    )

    with st.spinner("Calculating recovery thresholds..."):

        for test_interval in intervals:

            threshold = estimate_second_pulse_threshold(
                interval=test_interval,
                first_current=10.0,
                pulse_duration=2.0,
                tolerance=0.01,
                max_current=100.0,
                dt=0.01
            )

            recovery_index = calculate_recovery_index(
                threshold,
                single_threshold
            )

            recovery_results.append({
                "interval_ms": test_interval,
                "threshold_uA_cm2": threshold,
                "recovery_index": recovery_index
            })

    st.session_state["recovery_results"] = recovery_results

if "recovery_results" in st.session_state:

    recovery_df = pd.DataFrame(
        st.session_state["recovery_results"]
    )

    st.subheader("Recovery measurements")

    st.dataframe(
        recovery_df,
        use_container_width=True,
        hide_index=True
    )

    valid_df = recovery_df.dropna(
        subset=["threshold_uA_cm2"]
    )

    fig = go.Figure()

    fig.add_trace(
        go.Scatter(
            x=valid_df["interval_ms"],
            y=valid_df["threshold_uA_cm2"],
            mode="lines+markers",
            name="Second-pulse threshold",
            line=dict(color="#D47B45", width=3),
            marker=dict(size=8)
        )
    )

    fig.update_layout(
        template="neurovolt",
        height=400,
        xaxis_title="Inter-pulse interval (ms)",
        yaxis_title="Threshold current (uA/cm^2)",
        hovermode="x unified"
    )

    st.plotly_chart(fig, use_container_width=True)

    recovery_valid = recovery_df.dropna(
        subset=["recovery_index"]
    )

    fig = go.Figure()

    fig.add_trace(
        go.Scatter(
            x=recovery_valid["interval_ms"],
            y=recovery_valid["recovery_index"],
            mode="lines+markers",
            name="Normalized excitability",
            line=dict(color="#4F8068", width=3),
            marker=dict(size=8)
        )
    )

    fig.add_hline(
        y=1.0,
        line_dash="dash",
        line_color="#888888",
        annotation_text="Baseline excitability"
    )

    fig.update_layout(
        template="neurovolt",
        height=400,
        xaxis_title="Inter-pulse interval (ms)",
        yaxis_title="Normalized recovery index",
        hovermode="x unified"
    )

    st.plotly_chart(fig, use_container_width=True)

    st.caption(
        "Recovery index = single-pulse threshold / "
        "paired-pulse threshold. Values below 1 indicate "
        "reduced excitability; values above 1 indicate "
        "transiently increased excitability."
    )

    csv_data = recovery_df.to_csv(index=False).encode("utf-8")

    st.download_button(
        "Download refractory experiment data (CSV)",
        data=csv_data,
        file_name="neurovolt_refractory_recovery.csv",
        mime="text/csv"
    )
