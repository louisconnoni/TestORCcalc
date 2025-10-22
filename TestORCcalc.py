
import streamlit as st
import pandas as pd
import numpy as np

# --- Load Data ---
efficiency_data = pd.read_csv("ORC r245fa efficiency curve data.csv", skiprows=2)
component_data = pd.read_csv("ORC r245fa efficiency curve data1.csv", skiprows=3, header=None)
electricity_prices = pd.read_csv("Retail Price 2.csv", header=None)

# --- Prepare Electricity Price Dictionary ---
price_dict = {str(row[1]).strip("'"): float(row[0]) for _, row in electricity_prices.iterrows()}
state_codes = list(price_dict.keys())

# --- Streamlit UI ---
st.title("Data Center Payback Calculator")

with st.sidebar:
    if st.button("Help"):
        st.info("This app calculates the payback period, energy savings, and carbon savings for data center cooling systems. Future updates will include step-by-step explanations and visualizations.")

st.header("Input Parameters")

it_load_kw = st.number_input("IT Load (kW)", min_value=0, value=10000)
cooling_tech = st.selectbox("Cooling Technology", options=["Air", "Water", "Two-phase"])
default_temp = {"Air": 50, "Water": 65, "Two-phase": 80}.get(cooling_tech, 50)
source_temp = st.number_input("Source Temperature (°C)", value=default_temp)
heat_loss_percent = st.number_input("Heat Loss (%)", min_value=0.0, max_value=100.0, value=0.0)
location = st.selectbox("Data Center Location", options=state_codes)
power_loss_percent = st.number_input("Power Loss (%)", min_value=0.0, max_value=100.0, value=0.0)
pump_efficiency = st.number_input("Pump Isentropic Efficiency (%)", min_value=0.0, max_value=100.0, value=60.0)
expander_efficiency = st.number_input("Expander Isentropic Efficiency (%)", min_value=0.0, max_value=100.0, value=60.0)

# --- Auto-fill Electricity Cost ---
electricity_cost = price_dict.get(location, 10.0)

# --- Interpolation Functions ---
def interpolate_efficiency(temp):
    return np.interp(temp, efficiency_data['Unnamed: 0'], efficiency_data['ORC eff'])

def interpolate_investment(it_kw):
    it_values_raw = pd.to_numeric(component_data[11], errors='coerce')
    investment_values_raw = pd.to_numeric(component_data[36], errors='coerce')
    valid_mask = it_values_raw.notna() & investment_values_raw.notna()
    it_values = it_values_raw[valid_mask].values
    investment_values = investment_values_raw[valid_mask].values
    return np.interp(it_kw, it_values, investment_values)

# --- Calculations ---
orc_efficiency = interpolate_efficiency(source_temp)
investment_cost = interpolate_investment(it_load_kw)

net_heat_input = it_load_kw * (1 - heat_loss_percent / 100)
energy_savings_kw = net_heat_input * orc_efficiency * (1 - power_loss_percent / 100)
annual_savings_cad = energy_savings_kw * electricity_cost * 24 * 365 / 100
carbon_factor = 0.4  # tons CO/MWh
carbon_savings_megatons = energy_savings_kw * 24 * 365 * carbon_factor / 1e6
payback_period_years = investment_cost / annual_savings_cad if annual_savings_cad > 0 else None

# --- Output ---
st.header("Results")
st.write(f"f4b0 **Payback Period (years):** {payback_period_years:.2f}" if payback_period_years else "f4b0 **Payback Period (years):** N/A")
st.write(f"f4b5 **Initial Investment (CAD):** ${investment_cost:,.2f}")
st.write(f"26a1 **Energy Savings (kW):** {energy_savings_kw:,.2f}")
st.write(f"f30d **Carbon Savings (Megatons CO/year):** {carbon_savings_megatons:.4f}")
