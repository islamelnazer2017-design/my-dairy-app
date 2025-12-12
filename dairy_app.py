import streamlit as st
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

# --- Page Setup ---
st.set_page_config(page_title="DairyFlow Pro", page_icon="🥛", layout="wide")

# --- CSS Styling ---
st.markdown("""
    <style>
    .main {
        background-color: #f5f5f5;
    }
    .stButton>button {
        color: white;
        background-color: #0072bc; 
        border-radius: 10px;
    }
    h1 {
        color: #004b7c;
    }
    h2, h3 {
        color: #0072bc;
    }
    .warning-box {
        background-color: #ffcccc;
        padding: 10px;
        border-radius: 5px;
        border: 1px solid #ff0000;
        color: #990000;
        font-weight: bold;
    }
    </style>
    """, unsafe_allow_html=True)

# --- Sidebar Navigation ---
st.sidebar.image("https://cdn-icons-png.flaticon.com/512/2933/2933942.png", width=100)
st.sidebar.title("DairyFlow Pro ©")
st.sidebar.markdown("**Smart Heat Exchanger Companion**")

menu = st.sidebar.radio(
    "Main Menu",
    ["🏠 Dashboard (Simulation)", "🧮 Engineering Calculators", "🧪 CIP Wizard", "📚 Knowledge Hub"]
)

# --- 1. Dashboard & Simulation ---
if menu == "🏠 Dashboard (Simulation)":
    st.title("🏭 Control Room & Live Simulation")
    st.markdown("---")

    col1, col2 = st.columns([1, 2])

    with col1:
        st.subheader("Operating Parameters")
        # Inputs
        fouling_factor = st.slider("Fouling Factor (%)", 0, 100, 0, format="%d%%")
        pump_speed_hz = st.slider("Pump Speed (Hz - VFD)", 30, 60, 50)
        
        st.info("💡 Adjust sliders to simulate Fouling & VFD effects.")

    with col2:
        st.subheader("Key Performance Indicators (KPIs)")
        
        # --- Physics Engine ---
        # Assumptions: Nominal Pressure 3 Bar, Nominal Flow 10 Ton/hr
        base_resistance = 0.03 
        # Resistance increases with fouling (quadratic approximation)
        current_resistance = base_resistance * (1 + (fouling_factor/20))**2 
        
        # Pump Curve: P = P_max - k*Q^2
        # Affinity Laws applied
        speed_ratio = pump_speed_hz / 50.0
        p_max_pump = 4.5 * (speed_ratio ** 2) 
        
        # Operating Point Calculation
        k_pump_curve = 0.015
        flow_rate = np.sqrt(p_max_pump / (current_resistance + k_pump_curve))
        pressure_in = current_resistance * (flow_rate ** 2)
        
        # Power Consumption (Amps) approximation
        base_amps = 10
        amps = base_amps * (pressure_in * flow_rate) / (3 * 10) * speed_ratio
        
        # --- Metrics Display ---
        kpi1, kpi2, kpi3 = st.columns(3)
        
        with kpi1:
            st.metric(label="Inlet Pressure (Bar)", value=f"{pressure_in:.2f}", delta=f"{pressure_in-3:.2f}", delta_color="inverse")
        
        with kpi2:
            st.metric(label="Flow Rate (Ton/hr)", value=f"{flow_rate:.2f}", delta=f"{flow_rate-10:.2f}")
            
        with kpi3:
            st.metric(label="Pump Current (Amps)", value=f"{amps:.2f}", delta=f"{amps-10:.2f}", delta_color="inverse")

        # --- Smart Analysis Logic ---
        st.markdown("### 🚦 Status Analysis")
        if pressure_in > 6.5:
            st.markdown('<div class="warning-box">⛔ CRITICAL: Extreme Pressure! Stop immediately to prevent gasket blowout.</div>', unsafe_allow_html=True)
        elif flow_rate < 8.5 and pressure_in > 4.0:
            st.warning("⚠️ Warning: Suspected Fouling. High pressure with low flow detected.")
        elif amps > 18:
            st.warning("⚠️ Warning: Motor Overload.")
        else:
            st.success("✅ System Healthy. Optimum operating conditions.")

# --- 2. Engineering Calculators ---
elif menu == "🧮 Engineering Calculators":
    st.title("🧮 Engineering Toolbox")
    
    tab1, tab2 = st.tabs(["🕵️ Pump Tampering Check", "📏 Darcy's Law (Gap Analysis)"])
    
    with tab1:
        st.subheader("Affinity Laws Check (Speed vs Pressure)")
        st.markdown("**Goal:** Predict consequences of increasing pump speed manually.")
        
        col_a, col_b = st.columns(2)
        with col_a:
            hz_old = st.number_input("Current Speed (Hz)", value=50)
            p_old = st.number_input("Current Pressure (Bar)", value=5.0)
            amps_old = st.number_input("Current Amps (A)", value=12.0)
        with col_b:
            hz_new = st.number_input("Proposed Speed (Hz)", value=60)
            
        if st.button("Simulate Outcome"):
            ratio = hz_new / hz_old
            p_new = p_old * (ratio ** 2)
            amps_new = amps_old * (ratio ** 3)
            
            st.write(f"📈 Speed Increase: **{((ratio-1)*100):.1f}%**")
            st.write(f"🔴 Expected Pressure: **{p_new:.2f} Bar** (Squared increase)")
            st.write(f"⚡ Expected Amps: **{amps_new:.2f} A** (Cubed increase!)")
            
            if p_new > 8:
                st.error("❌ RESULT: Gasket Failure Certain!")
            else:
                st.warning("⚠️ RESULT: High Risk Operation.")

    with tab2:
        st.subheader("Plate Gap Reduction Effect")
        d_clean = st.number_input("Design Gap (mm)", value=3.0)
        fouling_mm = st.number_input("Fouling Thickness (mm)", value=0.5, step=0.1)
        
        d_fouled = d_clean - (fouling_mm * 2) 
        
        if d_fouled <= 0:
            st.error("Channel completely blocked!")
        else:
            factor = (d_clean / d_fouled) ** 3
            st.metric("Pressure Multiplier", f"{factor:.2f}x")
            st.info(f"A {fouling_mm}mm fouling layer requires {factor:.2f}x more pressure to maintain flow!")

# --- 3. CIP Wizard ---
elif menu == "🧪 CIP Wizard":
    st.title("🧪 Smart CIP Calculator")
    
    cip_mode = st.radio("Select Cleaning Mode:", ["🟤 Traditional (Caustic Soda)", "🟢 Enzymatic (Green CIP)"])
    
    if cip_mode == "🟤 Traditional (Caustic Soda)":
        st.subheader("Caustic Soda Dosing Calculator")
        col1, col2 = st.columns(2)
        with col1:
            v_tank = st.number_input("Tank Capacity (Liters)", value=1000)
            conc_target = st.number_input("Target Concentration (%)", value=2.0)
        with col2:
            conc_current = st.number_input("Current Concentration (%)", value=0.5)
            soil_kg = st.number_input("Est. Soil Mass (kg)", value=5.0)
            
        if st.button("Calculate Dosage"):
            m_conc = v_tank * (conc_target - conc_current) / 100.0
            m_react = soil_kg * 0.36 
            total_soda = m_conc + m_react
            
            st.success(f"✅ Add **{total_soda:.2f} kg** of Solid Caustic Soda (99%).")
            st.caption(f"(Breakdown: {m_conc} kg for concentration, {m_react:.2f} kg for reaction compensation)")
            
    else:
        st.subheader("Enzymatic CIP Checklist")
        
        temp = st.slider("Water Temperature (°C)", 20, 90, 45)
        ph = st.slider("pH Level", 1, 14, 8)
        
        col_c1, col_c2 = st.columns(2)
        with col_c1:
            if 40 <= temp <= 55:
                st.success("✅ Temp: Optimal Zone")
            elif temp > 60:
                st.error("⛔ Temp: Enzymes Denatured (Inactive)")
            else:
                st.warning("⚠️ Temp: Too Low (Slow Reaction)")
                
        with col_c2:
            if 7 <= ph <= 9:
                st.success("✅ pH: Optimal")
            else:
                st.error("❌ pH: Out of Range")

# --- 4. Knowledge Hub ---
elif menu == "📚 Knowledge Hub":
    st.title("📚 Engineering Reference")
    
    with st.expander("What are Dead Points?"):
        st.write("""
        Areas with zero flow velocity, acting as breeding grounds for bacteria.
        **Solution:** Use Chevron-pattern plates to induce turbulence.
        """)
        
    with st.expander("Case Study: The 'Speed Up' Myth"):
        st.write("""
        **Scenario:** High Pressure + Low Flow.
        **Wrong Diagnosis:** "The gauge is broken" or "Pump is weak".
        **Real Issue:** Heat exchanger is fouled (blocked).
        **Action:** Do NOT increase pump speed (VFD). Start CIP immediately.
        """)

# --- Footer ---
st.markdown("---")
st.markdown("Developed with ❤️ for Dairy Engineers | **DairyFlow Pro v1.0**")