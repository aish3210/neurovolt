import numpy
import scipy
import pandas
import plotly
import streamlit
import pytest

print("NEUROVOLT ENVIRONMENT CHECK")
print("---------------------------")

print("NumPy:", numpy.__version__)
print("SciPy:", scipy.__version__)
print("Pandas:", pandas.__version__)
print("Plotly:", plotly.__version__)
print("Streamlit:", streamlit.__version__)
print("pytest:", pytest.__version__)

print("---------------------------")
print("All dependencies imported successfully!")