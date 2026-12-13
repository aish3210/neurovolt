# NEUROVOLT
### An Interactive Computational Neuroscience Laboratory

NEUROVOLT is an interactive computational neuroscience platform for investigating neuronal membrane excitability through the Hodgkin–Huxley single-compartment model.

The project implements the classical Hodgkin–Huxley framework to simulate action potential generation, examine ionic conductances, investigate voltage-dependent channel kinetics and explore neuronal excitability under different stimulation conditions.

## Features

### 1. Membrane Response Laboratory
- Interactive current stimulation.
- Adjustable stimulus amplitude and duration.
- Membrane potential response visualisation.
- Action potential analysis.

### 2. Ionic Current Analysis
- Sodium, potassium and leak current visualisation.
- Examination of ionic contributions to membrane dynamics.
- Time-dependent current analysis.

### 3. Ion Channel Explorer
- Voltage-dependent gating kinetics.
- Steady-state activation and inactivation.
- Time constants of channel gating.
- Voltage-dependent conductance analysis.

### 4. Experiment Studio
- Strength-duration relationship.
- Excitation threshold estimation.
- Rheobase and chronaxie estimation.

### 5. Refractory Period Laboratory
- Paired-pulse stimulation experiments.
- Independent control of stimulus amplitudes.
- Investigation of absolute and relative refractory behaviour within the tested stimulus range.
- Recovery of excitability analysis.

## Mathematical Model

NEUROVOLT implements the classical Hodgkin–Huxley membrane equation:

\[
C_m\frac{dV}{dt}=I_{ext}-I_{Na}-I_K-I_L
\]

The ionic currents are represented by:

\[
I_{Na}=g_{Na}m^3h(V-E_{Na})
\]

\[
I_K=g_Kn^4(V-E_K)
\]

\[
I_L=g_L(V-E_L)
\]

The gating variables evolve according to voltage-dependent rate equations:

\[
\frac{dx}{dt}=\alpha_x(V)(1-x)-\beta_x(V)x
\]

## Model Parameters

| Parameter | Value |
|---|---:|
| Membrane capacitance | 1 µF/cm² |
| Sodium conductance | 120 mS/cm² |
| Potassium conductance | 36 mS/cm² |
| Leak conductance | 0.3 mS/cm² |
| Sodium equilibrium potential | +50 mV |
| Potassium equilibrium potential | −77 mV |
| Leak equilibrium potential | −54.387 mV |
| Initial resting potential | −65 mV |

## Technology Stack

- Python
- NumPy
- SciPy
- Pandas
- Plotly
- Streamlit
- Pytest

## Installation

Clone the repository:

```bash
git clone https://github.com/aish3210/neurovolt.git
cd neurovolt
```

Create a virtual environment:

```bash
python -m venv .venv
```

Activate it on Windows:

```powershell
.venv\Scripts\Activate.ps1
```

Install dependencies:

```bash
pip install -r requirements.txt
```

Run the application:

```bash
python -m streamlit run app.py
```

## Testing

Run the automated test suite:

```bash
python -m pytest tests/ -v
```

The current test suite contains 22 tests covering simulation behaviour, channel kinetics, excitability and refractory-period functionality.

## Scientific Scope and Limitations

NEUROVOLT uses a single-compartment Hodgkin–Huxley model based on the classical squid giant axon formulation.

It is intended for studying membrane excitability and ionic dynamics. It does not currently simulate spatial action potential propagation, neuronal morphology, synaptic networks or the diversity of mammalian neuronal types.

Numerical threshold and recovery measurements depend on the selected stimulus conditions, simulation resolution and operational spike-detection criteria.

## Scientific Reference

Hodgkin, A. L., & Huxley, A. F. (1952). A quantitative description of membrane current and its application to conduction and excitation in nerve. *The Journal of Physiology, 117*(4), 500–544.

https://doi.org/10.1113/jphysiol.1952.sp004764

---

**NEUROVOLT**
An interactive laboratory for computational neuroscience.