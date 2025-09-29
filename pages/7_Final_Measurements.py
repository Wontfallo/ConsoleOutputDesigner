import streamlit as st
import pandas as pd
import sqlite3
from datetime import datetime

# --- Database Configuration ---
DB_FILE_PATH = "All_Tables_FFROM_ACCESS_SQL.db"

# --- Database Functions ---
@st.cache_data
def get_sample_ids():
    """Fetches all sample IDs from the Tbl_Data_SinterInfo table."""
    conn = None
    try:
        conn = sqlite3.connect(DB_FILE_PATH)
        df = pd.read_sql_query("SELECT SampleID FROM Tbl_Data_SinterInfo", conn)
        return df['SampleID'].tolist()
    except sqlite3.Error as e:
        st.error(f"Database error: {e}")
        return []
    finally:
        if conn:
            conn.close()

def calculate_relative_density(sinter_substrate_mass, sinter_area, overall_thickness, substrate_thickness):
    """
    Calculates relative density using the formula from the screenshot:
    Relative Density = (SINTER DENSITY / 0.01049 g/mm³) * 100
    Where:
    - SINTER DENSITY = Mass/Volume
    - Mass = (sinter mass + substrate mass)
    - Volume = (sinter area) * (OVERALL THICKNESS - SUBSTRATE THICKNESS)
    """
    try:
        if overall_thickness <= substrate_thickness or sinter_area <= 0:
            return 0.0

        # Calculate volume (sinter area * (overall thickness - substrate thickness))
        volume = sinter_area * (overall_thickness - substrate_thickness)

        if volume <= 0:
            return 0.0

        # Calculate density (mass/volume)
        density = sinter_substrate_mass / volume

        # Calculate relative density
        relative_density = (density / 0.01049) * 100

        return round(relative_density, 4)
    except:
        return 0.0

def insert_final_measurements_data(data_dict):
    """
    Inserts or replaces a record in the Tbl_Data_FinalMeasurements table.
    """
    conn = None
    try:
        conn = sqlite3.connect(DB_FILE_PATH)
        cursor = conn.cursor()

        columns = ', '.join(data_dict.keys())
        placeholders = ', '.join(['?' for _ in data_dict.values()])
        query = f"INSERT OR REPLACE INTO Tbl_Data_FinalMeasurements ({columns}) VALUES ({placeholders})"

        cursor.execute(query, tuple(data_dict.values()))
        conn.commit()
        st.success("Final measurements data saved successfully!")
    except sqlite3.Error as e:
        st.error(f"Database error: {e}")
    finally:
        if conn:
            conn.close()

# --- Streamlit App ---
st.set_page_config(layout="wide")

# Check if workflow has been started
if 'workflow_started' not in st.session_state or not st.session_state.workflow_started:
    st.markdown("""
    <div style='text-align: center; padding: 4rem; background: rgba(255, 255, 255, 0.05); border-radius: 15px; border: 1px solid rgba(255, 255, 255, 0.1); margin: 2rem 0;'>
        <h1 style='font-size: 2.5rem; margin-bottom: 1rem; background: linear-gradient(45deg, #667eea 0%, #764ba2 100%); -webkit-background-clip: text; -webkit-text-fill-color: transparent; background-clip: text;'>
            🔒 Workflow Not Started
        </h1>
        <p style='font-size: 1.2rem; color: #b0b0b0; margin-bottom: 2rem;'>
            Please start a workflow on the Start Sample page before accessing this step.
        </p>
        <a href='1_Start_Sample' target='_self' style='background: linear-gradient(45deg, #667eea 0%, #764ba2 100%); border: none; border-radius: 25px; padding: 0.75rem 2rem; font-weight: 600; text-decoration: none; color: white; display: inline-block; transition: all 0.3s ease;'>
            Go to Start Sample
        </a>
    </div>
    """, unsafe_allow_html=True)
    st.stop()

st.title("📊 Final Measurements & Completion")

# Get current sample data from session state
current_sample_id = st.session_state.get('sample_data', {}).get('SampleID', '')
tailset_id = st.session_state.get('tailset_id', '')

# Show current workflow info
st.markdown(f"""
<div style='background: rgba(76, 175, 80, 0.1); border-radius: 10px; padding: 1rem; margin: 1rem 0; border-left: 4px solid #4CAF50;'>
    <h4 style='margin: 0; color: #4CAF50;'>🔄 Current Workflow</h4>
    <p style='margin: 0.5rem 0 0 0; color: #b0b0b0;'>
        Sample ID: <strong>{current_sample_id}</strong> | Tailset ID: <strong>{tailset_id}</strong>
    </p>
</div>
""", unsafe_allow_html=True)

sample_ids = get_sample_ids()

if sample_ids:
    selected_sample_id = st.selectbox("Select a Sample ID to update", sample_ids)

    with st.form("final_measurements_form"):
        st.header(f"Final Measurements for Sample: {selected_sample_id}")

        # Basic Information
        col1, col2 = st.columns(2)
        with col1:
            category = st.selectbox("Category", ["Production", "Development", "Research"])
            sinter_substrate_mass = st.number_input("Sinter-Substrate Mass (g)", value=1.0, format="%.4f")
            sinter_area = st.number_input("Sinter Area (mm²)", value=0.0, format="%.2f")

        with col2:
            current_user = st.text_input("Current User", value="Jackson, Gerald")
            sinter_type = st.selectbox("Sinter Type", ["Asteroid MN82", "Other"])
            thermocouple_max_temp = st.number_input("Thermocouple Max Temp (°C)", value=1.0, format="%.1f")

        # Thickness Measurements
        st.subheader("Thickness Measurements")
        col3, col4 = st.columns(2)
        with col3:
            overall_thickness = st.number_input("Overall Thickness (mm)", value=1.0, format="%.2f")

        with col4:
            # This would normally auto-populate from substrate prep data
            substrate_thickness = st.number_input("Substrate Thickness (mm)", value=0.0, format="%.2f", help="Auto-populated from substrate preparation data")

        # Calculated Fields
        st.subheader("Calculated Results")

        # Calculate relative density when inputs change
        if overall_thickness > 0 and substrate_thickness >= 0 and sinter_area > 0:
            relative_density = calculate_relative_density(sinter_substrate_mass, sinter_area, overall_thickness, substrate_thickness)

            col5, col6 = st.columns(2)
            with col5:
                st.metric("Relative Density (%)", f"{relative_density:.4f}")

            with col6:
                eddy_current = st.number_input("Eddy Current", value=0.0, format="%.4f")

            # Show calculation details
            with st.expander("📐 Calculation Details"):
                st.write("**Relative Density Formula:**")
                st.latex(r"\text{Relative Density} = \left( \frac{\text{SINTER DENSITY}}{0.01049} \right) \times 100")

                st.write("**Where:**")
                st.latex(r"\text{SINTER DENSITY} = \frac{\text{Mass}}{\text{Volume}}")
                st.latex(r"\text{Mass} = \text{sinter mass} + \text{substrate mass}")
                st.latex(r"\text{Volume} = \text{sinter area} \times (\text{overall thickness} - \text{substrate thickness})")

                st.write(f"**Current Calculation:**")
                volume = sinter_area * (overall_thickness - substrate_thickness)
                density = sinter_substrate_mass / volume if volume > 0 else 0
                st.write(f"Volume = {sinter_area} × ({overall_thickness} - {substrate_thickness}) = {volume:.4f} mm³")
                st.write(f"Density = {sinter_substrate_mass} / {volume:.4f} = {density:.6f} g/mm³")
                st.write(f"Relative Density = ({density:.6f} / 0.01049) × 100 = {relative_density:.4f}%")
        else:
            st.warning("Please enter valid measurements to calculate relative density.")
            relative_density = 0.0
            eddy_current = st.number_input("Eddy Current", value=0.0, format="%.4f")

        # Completion Status
        st.subheader("Completion Status")
        sinter_removal_time = st.text_input("Sinter Removal Time", placeholder="mm/dd/yyyy HH:MM")
        is_complete = st.checkbox("Sample Processing Complete", value=False)

        # Auto-population note
        st.info("💡 **Auto-population Note:** Substrate thickness should auto-populate from substrate preparation data. Relative density is calculated automatically based on measurements.")

        submitted = st.form_submit_button("Save Final Measurements")
        if submitted:
            final_measurements_data = {
                "SampleName": selected_sample_id,
                "Category": category,
                "SinterSubstrateMass_g": sinter_substrate_mass,
                "SinterArea_mm2": sinter_area,
                "OverallThickness_mm": overall_thickness,
                "SubstrateThickness_mm": substrate_thickness,
                "RelativeDensity_percent": relative_density,
                "EddyCurrent": eddy_current,
                "CurrentUser": current_user,
                "SinterType": sinter_type,
                "ThermocoupleMaxTemp_C": thermocouple_max_temp,
                "SinterRemovalTime": sinter_removal_time,
                "IsComplete": 1 if is_complete else 0,
            }
            insert_final_measurements_data(final_measurements_data)
else:
    st.warning("No sample IDs found. Please add a sample on the 'Start Sample' page first.")