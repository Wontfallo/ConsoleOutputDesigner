import streamlit as st
import pandas as pd
import sqlite3

# --- Dark Mode Styling ---
st.markdown("""
<style>
    /* Dark mode background */
    .stApp {
        background: linear-gradient(135deg, #1a1a2e 0%, #16213e 100%);
        color: #ffffff;
    }

    /* Form styling */
    .stForm {
        background: rgba(255, 255, 255, 0.05);
        border-radius: 15px;
        padding: 2rem;
        border: 1px solid rgba(255, 255, 255, 0.1);
        backdrop-filter: blur(10px);
    }

    /* Input field styling */
    .stTextInput input, .stSelectbox select, .stNumberInput input, .stTextArea textarea {
        background: rgba(255, 255, 255, 0.1) !important;
        border: 1px solid rgba(255, 255, 255, 0.2) !important;
        border-radius: 8px !important;
        color: #ffffff !important;
        padding: 0.75rem !important;
    }

    /* Input field labels */
    .stTextInput label, .stSelectbox label, .stNumberInput label, .stTextArea label {
        color: #e0e0e0 !important;
        font-weight: 500;
    }

    /* Checkbox styling */
    .stCheckbox {
        background: rgba(255, 255, 255, 0.05);
        border-radius: 8px;
        padding: 1rem;
        border: 1px solid rgba(255, 255, 255, 0.1);
    }

    /* Button styling */
    .stButton button {
        background: linear-gradient(45deg, #667eea 0%, #764ba2 100%) !important;
        border: none !important;
        border-radius: 25px !important;
        padding: 0.75rem 2rem !important;
        font-weight: 600 !important;
        transition: all 0.3s ease !important;
        box-shadow: 0 4px 15px rgba(102, 126, 234, 0.3) !important;
    }

    .stButton button:hover {
        transform: translateY(-2px) !important;
        box-shadow: 0 6px 20px rgba(102, 126, 234, 0.4) !important;
    }

    /* Header styling */
    .stMarkdown h1, .stMarkdown h2, .stMarkdown h3 {
        background: linear-gradient(45deg, #667eea 0%, #764ba2 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        background-clip: text;
    }

    /* Column styling */
    .stColumn {
        background: rgba(255, 255, 255, 0.03);
        border-radius: 10px;
        padding: 1rem;
        border: 1px solid rgba(255, 255, 255, 0.05);
    }

    /* Success/Error messages */
    .stSuccess {
        background: rgba(0, 255, 0, 0.1) !important;
        border: 1px solid rgba(0, 255, 0, 0.3) !important;
        border-radius: 8px !important;
    }

    .stError {
        background: rgba(255, 0, 0, 0.1) !important;
        border: 1px solid rgba(255, 0, 0, 0.3) !important;
        border-radius: 8px !important;
    }

    /* Warning styling */
    .stWarning {
        background: rgba(255, 165, 0, 0.1) !important;
        border: 1px solid rgba(255, 165, 0, 0.3) !important;
        border-radius: 8px !important;
    }
</style>
""", unsafe_allow_html=True)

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
def load_options_for_substrate_prep():
    """
    Loads options for dropdowns in the Substrate Prep form.
    """
    conn = None
    try:
        conn = sqlite3.connect(DB_FILE_PATH)
        coating_types = pd.read_sql_query("SELECT SubstrateCoatingType FROM Tbl_SubstrateCoating", conn)['SubstrateCoatingType'].tolist()
        return {
            "coating_types": coating_types,
        }
    except sqlite3.Error as e:
        st.error(f"Database error loading options: {e}")
        return {}
    finally:
        if conn:
            conn.close()

def insert_substrate_prep_data(data_dict):
    """
    Inserts or replaces a record in the Tbl_Data_SubstratePrep table."""
    conn = None
    try:
        conn = sqlite3.connect(DB_FILE_PATH)
        cursor = conn.cursor()
        
        columns = ', '.join(data_dict.keys())
        placeholders = ', '.join(['?' for _ in data_dict.values()])
        query = f"INSERT OR REPLACE INTO Tbl_Data_SubstratePrep ({columns}) VALUES ({placeholders})"
        
        cursor.execute(query, tuple(data_dict.values()))
        conn.commit()
        st.success("Substrate Prep data saved successfully!")
    except sqlite3.Error as e:
        st.error(f"Database error: {e}")
    finally:
        if conn:
            conn.close()

# --- Streamlit App ---
st.set_page_config(layout="wide", page_icon="⚡")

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

# Header with modern styling
col1, col2, col3 = st.columns([1, 2, 1])
with col2:
    st.markdown("""
    <div style='text-align: center; padding: 2rem;'>
        <h1 style='font-size: 3rem; margin-bottom: 0.5rem;'>⚡ Substrate Preparation</h1>
        <p style='font-size: 1.2rem; color: #b0b0b0; margin-top: 0;'>Configure substrate coating and preparation parameters</p>
    </div>
    """, unsafe_allow_html=True)

# Get current sample data from session state
current_sample_id = st.session_state.get('sample_data', {}).get('SampleID', '')
tailset_id = st.session_state.get('tailset_id', '')

# Show current workflow info
st.markdown(f"""
<div style='background: rgba(33, 150, 243, 0.1); border-radius: 10px; padding: 1rem; margin: 1rem 0; border-left: 4px solid #2196F3;'>
    <h4 style='margin: 0; color: #2196F3;'>🔄 Current Workflow</h4>
    <p style='margin: 0.5rem 0 0 0; color: #b0b0b0;'>
        Sample ID: <strong>{current_sample_id}</strong> | Tailset ID: <strong>{tailset_id}</strong>
    </p>
</div>
""", unsafe_allow_html=True)

sample_ids = get_sample_ids()
options = load_options_for_substrate_prep()

if sample_ids:
    selected_sample_id = st.selectbox("Select a Sample ID to update", sample_ids)

    # Progress indicator
    st.markdown("""
    <div style='background: rgba(255, 255, 255, 0.05); border-radius: 10px; padding: 1rem; margin: 1rem 0; border: 1px solid rgba(255, 255, 255, 0.1);'>
        <h4 style='margin: 0; color: #2196F3;'>⚙️ Substrate Prep Progress</h4>
        <p style='margin: 0.5rem 0 0 0; color: #b0b0b0;'>Configure the substrate preparation parameters below</p>
    </div>
    """, unsafe_allow_html=True)

    with st.form("substrate_prep_form"):
        # Coating Configuration Section
        st.markdown("""
        <div style='background: rgba(33, 150, 243, 0.1); border-radius: 10px; padding: 1rem; margin: 1rem 0; border-left: 4px solid #2196F3;'>
            <h3 style='margin: 0 0 1rem 0; color: #2196F3;'>🔬 Coating Configuration</h3>
        </div>
        """, unsafe_allow_html=True)

        col1, col2 = st.columns(2)
        with col1:
            coating_type = st.selectbox("🧪 Substrate Coating Type", options=options.get("coating_types", []),
                                      help="Select the type of coating to apply to the substrate")

        with col2:
            # Additional coating parameters that might be useful
            coating_thickness = st.number_input("🎯 Coating Thickness (μm)", value=0.0, format="%.2f",
                                              help="Target thickness of the coating layer")
            coating_method = st.selectbox("🔧 Coating Method", ["Physical Vapor Deposition (PVD)", "Chemical Vapor Deposition (CVD)", "Sputtering", "Other"],
                                        help="Method used for coating application")

        # Preparation Parameters Section
        st.markdown("""
        <div style='background: rgba(76, 175, 80, 0.1); border-radius: 10px; padding: 1rem; margin: 1rem 0; border-left: 4px solid #4CAF50;'>
            <h3 style='margin: 0 0 1rem 0; color: #4CAF50;'>⚙️ Preparation Parameters</h3>
        </div>
        """, unsafe_allow_html=True)

        col3, col4 = st.columns(2)
        with col3:
            preparation_temperature = st.number_input("🌡️ Preparation Temperature (°C)", value=25.0, format="%.1f",
                                                    help="Temperature during substrate preparation")
            cleaning_method = st.selectbox("🧽 Cleaning Method", ["Solvent Cleaning", "Plasma Cleaning", "Ultrasonic Cleaning", "Other"],
                                         help="Method used to clean the substrate")

        with col4:
            surface_roughness = st.number_input("📏 Surface Roughness (Ra, μm)", value=0.0, format="%.3f",
                                              help="Measured surface roughness of the substrate")
            preparation_time = st.number_input("⏱️ Preparation Time (min)", value=30.0, format="%.1f",
                                             help="Time spent on substrate preparation")

        # Quality Control Section
        st.markdown("""
        <div style='background: rgba(255, 193, 7, 0.1); border-radius: 10px; padding: 1rem; margin: 1rem 0; border-left: 4px solid #FFC107;'>
            <h3 style='margin: 0 0 1rem 0; color: #FFC107;'>✅ Quality Control</h3>
        </div>
        """, unsafe_allow_html=True)

        col5, col6 = st.columns(2)
        with col5:
            visual_inspection = st.checkbox("✅ Visual Inspection Passed", help="Substrate passed visual inspection")
            adhesion_test = st.checkbox("🧪 Adhesion Test Passed", help="Coating adhesion test passed")

        with col6:
            thickness_measurement = st.checkbox("📏 Thickness Measurement Completed", help="Coating thickness verified")
            contamination_check = st.checkbox("🔍 Contamination Check Passed", help="No contamination detected")

        # Notes and Completion Section
        st.markdown("""
        <div style='background: rgba(255, 255, 255, 0.05); border-radius: 10px; padding: 1rem; margin: 1rem 0; border-left: 4px solid #e0e0e0;'>
            <h3 style='margin: 0 0 1rem 0; color: #e0e0e0;'>📝 Notes & Completion</h3>
        </div>
        """, unsafe_allow_html=True)

        notes = st.text_area("Substrate Preparation Notes", height=100,
                           placeholder="Enter detailed notes about the substrate preparation process, any issues encountered, or special observations...")

        # Completion status with enhanced styling
        st.markdown("**Completion Status**")
        col_complete1, col_complete2 = st.columns([3, 1])
        with col_complete1:
            is_complete = st.checkbox("✅ Substrate Preparation Complete",
                                    help="Check this box when substrate preparation is fully completed")
        with col_complete2:
            if is_complete:
                st.success("Complete!")
            else:
                st.warning("In Progress")

        # Submit section with modern styling
        st.markdown("---")
        col_submit1, col_submit2, col_submit3 = st.columns([1, 2, 1])
        with col_submit2:
            submitted = st.form_submit_button("💾 Save Substrate Prep Data", use_container_width=True)
            if submitted:
                substrate_prep_data = {
                    "SampleName": selected_sample_id,
                    "SubstrateCoatingType": coating_type,
                    "CoatingThickness_um": coating_thickness,
                    "CoatingMethod": coating_method,
                    "PreparationTemperature_C": preparation_temperature,
                    "CleaningMethod": cleaning_method,
                    "SurfaceRoughness_Ra_um": surface_roughness,
                    "PreparationTime_min": preparation_time,
                    "VisualInspectionPassed": 1 if visual_inspection else 0,
                    "AdhesionTestPassed": 1 if adhesion_test else 0,
                    "ThicknessMeasurementCompleted": 1 if thickness_measurement else 0,
                    "ContaminationCheckPassed": 1 if contamination_check else 0,
                    "SubstratePrepNotes": notes,
                    "SubstratePrepComplete": 1 if is_complete else 0,
                }
                insert_substrate_prep_data(substrate_prep_data)
else:
    st.warning("No sample IDs found. Please add a sample on the 'Start Sample' page first.")