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

@st.cache_data
def load_options_for_oven_profile():
    """
    Loads options for dropdowns in the Oven Profile form.
    """
    conn = None
    try:
        conn = sqlite3.connect(DB_FILE_PATH)
        # Get die set form factors for auto-population logic
        diesets = pd.read_sql_query("SELECT DieSetName FROM Tbl_DieSet", conn)['DieSetName'].tolist()
        return {
            "diesets": diesets,
        }
    except sqlite3.Error as e:
        st.error(f"Database error loading options: {e}")
        return {}
    finally:
        if conn:
            conn.close()

def insert_oven_profile_data(data_dict):
    """
    Inserts or replaces a record in the Tbl_Data_OvenProfile table.
    """
    conn = None
    try:
        conn = sqlite3.connect(DB_FILE_PATH)
        cursor = conn.cursor()

        columns = ', '.join(data_dict.keys())
        placeholders = ', '.join(['?' for _ in data_dict.values()])
        query = f"INSERT OR REPLACE INTO Tbl_Data_OvenProfile ({columns}) VALUES ({placeholders})"

        cursor.execute(query, tuple(data_dict.values()))
        conn.commit()
        st.success("Oven Profile data saved successfully!")
    except sqlite3.Error as e:
        st.error(f"Database error: {e}")
    finally:
        if conn:
            conn.close()

def generate_oven_profile_name(dieset_form_factor, oven_number, date):
    """
    Generates oven profile name using the format: [Die Set Form Factor]_[Oven #]_[Date]
    """
    return f"{dieset_form_factor}_{oven_number}_{date}"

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

st.title("🔥 Oven Profile Configuration")

# Get current sample data from session state
current_sample_id = st.session_state.get('sample_data', {}).get('SampleID', '')
tailset_id = st.session_state.get('tailset_id', '')

# Show current workflow info
st.markdown(f"""
<div style='background: rgba(255, 193, 7, 0.1); border-radius: 10px; padding: 1rem; margin: 1rem 0; border-left: 4px solid #FFC107;'>
    <h4 style='margin: 0; color: #FFC107;'>🔄 Current Workflow</h4>
    <p style='margin: 0.5rem 0 0 0; color: #b0b0b0;'>
        Sample ID: <strong>{current_sample_id}</strong> | Tailset ID: <strong>{tailset_id}</strong>
    </p>
</div>
""", unsafe_allow_html=True)

sample_ids = get_sample_ids()
options = load_options_for_oven_profile()

if sample_ids:
    selected_sample_id = st.selectbox("Select a Sample ID to update", sample_ids)

    with st.form("oven_profile_form"):
        st.header(f"Editing Oven Profile for Sample: {selected_sample_id}")

        # Basic Information
        col1, col2 = st.columns(2)
        with col1:
            category = st.selectbox("Category", ["Production", "Development", "Research"])
            oven_profile_name = st.text_input("Oven Profile Name")
            ramp_rate = st.number_input("Ramp Rate (°C/min)", value=0.0, format="%.1f")

        with col2:
            current_user = st.text_input("Current User", value="Jackson, Gerald")
            sinter_type = st.selectbox("Sinter Type", ["Asteroid MN82", "Other"])
            dwell_temp = st.number_input("Dwell Temp (°C)", value=0.0, format="%.1f")

        # Process Parameters
        st.subheader("Process Parameters")
        col3, col4 = st.columns(2)
        with col3:
            dwell_time = st.number_input("Dwell Time (min)", value=0.0, format="%.1f")
            process_gas_flow = st.number_input("Process Gas Flow Rate (L/min)", value=0.0, format="%.1f")
            oven_purge_start_time = st.text_input("Oven Purge Start Time")

        with col4:
            cool_ramp_rate = st.number_input("Cool Ramp Rate (°C/min)", value=0.0, format="%.1f")
            purge_gas_flow = st.number_input("Purge Gas Flow Rate (L/min)", value=0.0, format="%.1f")

        # Auto-population note
        st.info("💡 **Auto-population Note:** Cool Ramp Rate and other fields should auto-populate based on die set form factor and oven number when those features are implemented.")

        # Generate Profile Name Button
        if st.form_submit_button("Generate Oven Profile Name"):
            # This would normally get the die set from the sample data
            # For now, we'll use a placeholder
            placeholder_dieset = "5LUG"  # This should come from the sample's die set
            oven_number = "1"  # This should come from the furnace ID
            current_date = datetime.now().strftime("%m%d%Y")

            generated_name = generate_oven_profile_name(placeholder_dieset, oven_number, current_date)
            st.session_state.oven_profile_name = generated_name
            st.success(f"Generated Profile Name: {generated_name}")

        # Update the text input if we generated a name
        if 'oven_profile_name' in st.session_state:
            oven_profile_name = st.text_input("Oven Profile Name", value=st.session_state.oven_profile_name)

        submitted = st.form_submit_button("Save Oven Profile Data")
        if submitted:
            oven_profile_data = {
                "SampleName": selected_sample_id,
                "Category": category,
                "OvenProfileName": oven_profile_name,
                "CurrentUser": current_user,
                "SinterType": sinter_type,
                "RampRate_C_per_min": ramp_rate,
                "DwellTemp_C": dwell_temp,
                "DwellTime_min": dwell_time,
                "ProcessGasFlowRate_L_per_min": process_gas_flow,
                "PurgeGasFlowRate_L_per_min": purge_gas_flow,
                "OvenPurgeStartTime": oven_purge_start_time,
                "CoolRampRate_C_per_min": cool_ramp_rate,
            }
            insert_oven_profile_data(oven_profile_data)
else:
    st.warning("No sample IDs found. Please add a sample on the 'Start Sample' page first.")