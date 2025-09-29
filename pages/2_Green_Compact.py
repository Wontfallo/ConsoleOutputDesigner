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
from database_config import get_database_connection, get_database_path, test_database

# --- Database Functions ---
@st.cache_data
def get_sample_ids():
    """Fetches all sample IDs from the Tbl_Data_SinterInfo table."""
    conn = None
    try:
        conn = get_database_connection()
        df = pd.read_sql_query("SELECT SampleID FROM Tbl_Data_SinterInfo", conn)
        return df['SampleID'].tolist()
    except sqlite3.Error as e:
        st.error(f"Database error: {e}")
        return []
    finally:
        if conn:
            conn.close()

@st.cache_data
def load_options_for_green_compact():
    """
    Loads options for dropdowns in the Green Compact form.
    """
    conn = None
    try:
        conn = get_database_connection()
        powder_sources = pd.read_sql_query("SELECT PowderSourceName FROM Tbl_PowderSource", conn)['PowderSourceName'].tolist()
        powder_lots = pd.read_sql_query("SELECT PowderLotName FROM Tbl_PowderLot", conn)['PowderLotName'].tolist()
        adhesion_layers = pd.read_sql_query("SELECT AdhesionLayerName FROM Tbl_AdhesionLayer", conn)['AdhesionLayerName'].tolist()
        substrate_materials = pd.read_sql_query("SELECT SubstrateMaterialName FROM Tbl_SubstrateMaterial", conn)['SubstrateMaterialName'].tolist()
        return {
            "powder_sources": powder_sources,
            "powder_lots": powder_lots,
            "adhesion_layers": adhesion_layers,
            "substrate_materials": substrate_materials,
        }
    except sqlite3.Error as e:
        st.error(f"Database error loading options: {e}")
        return {}
    finally:
        if conn:
            conn.close()

def insert_green_compact_data(data_dict):
    """
    Inserts or replaces a record in the Tbl_Data_GreenCompactPrep table."""
    conn = None
    try:
        conn = get_database_connection()
        cursor = conn.cursor()

        columns = ', '.join(data_dict.keys())
        placeholders = ', '.join(['?' for _ in data_dict.values()])
        query = f"INSERT OR REPLACE INTO Tbl_Data_GreenCompactPrep ({columns}) VALUES ({placeholders})"

        cursor.execute(query, tuple(data_dict.values()))
        conn.commit()
        st.success("Green Compact data saved successfully!")
    except sqlite3.Error as e:
        st.error(f"Database error: {e}")
    finally:
        if conn:
            conn.close()

# --- Streamlit App ---
st.set_page_config(layout="wide", page_icon="🟢")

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
        <h1 style='font-size: 3rem; margin-bottom: 0.5rem;'>🟢 Green Compact Preparation</h1>
        <p style='font-size: 1.2rem; color: #b0b0b0; margin-top: 0;'>Configure powder preparation and pressing parameters</p>
    </div>
    """, unsafe_allow_html=True)

# Get current IDs from session state
sample_id = st.session_state.get('sample_id', '')
tailset_id = st.session_state.get('tailset_id', '')

# Show current workflow info
st.markdown(f"""
<div style='background: rgba(76, 175, 80, 0.1); border-radius: 10px; padding: 1rem; margin: 1rem 0; border-left: 4px solid #4CAF50;'>
    <h4 style='margin: 0; color: #4CAF50;'>🔄 Current Workflow</h4>
    <p style='margin: 0.5rem 0 0 0; color: #b0b0b0;'>
        Sample ID: <strong>{sample_id}</strong> | Tailset ID: <strong>{tailset_id}</strong>
    </p>
</div>
""", unsafe_allow_html=True)

sample_ids = get_sample_ids()
options = load_options_for_green_compact()

if sample_ids:
    selected_sample_id = st.selectbox("Select a Sample ID to update", sample_ids)

    # Progress indicator
    st.markdown("""
    <div style='background: rgba(255, 255, 255, 0.05); border-radius: 10px; padding: 1rem; margin: 1rem 0; border: 1px solid rgba(255, 255, 255, 0.1);'>
        <h4 style='margin: 0; color: #4CAF50;'>⚙️ Preparation Progress</h4>
        <p style='margin: 0.5rem 0 0 0; color: #b0b0b0;'>Configure the green compact preparation parameters below</p>
    </div>
    """, unsafe_allow_html=True)

with st.form("green_compact_form"):
    # Powder Configuration Section
    st.markdown("""
    <div style='background: rgba(76, 175, 80, 0.1); border-radius: 10px; padding: 1rem; margin: 1rem 0; border-left: 4px solid #4CAF50;'>
        <h3 style='margin: 0 0 1rem 0; color: #4CAF50;'>🧪 Powder Configuration</h3>
    </div>
    """, unsafe_allow_html=True)

    col1, col2 = st.columns(2)
    with col1:
        powder_source = st.selectbox("🧪 Powder Source", options=options.get("powder_sources", []),
                                   help="Select the source of the powder material")
        powder_lot = st.selectbox("📦 Powder Lot", options=options.get("powder_lots", []),
                                 help="Select the specific powder lot to use")
        adhesion_layer = st.selectbox("🔗 Adhesion Layer", options=options.get("adhesion_layers", []),
                                     help="Select the adhesion layer material")

    with col2:
        green_compact_mass_g = st.number_input("⚖️ Green Compact Mass (g)", value=0.0, format="%.4f",
                                             help="Mass of the green compact after pressing")
        substrate_material = st.selectbox("⚡ Substrate Material", options=options.get("substrate_materials", []),
                                        help="Select the substrate material")
        substrate_mass_g = st.number_input("⚖️ Substrate Mass (g)", value=0.0, format="%.4f",
                                         help="Mass of the substrate")

    # Pressing Parameters Section
    st.markdown("""
    <div style='background: rgba(255, 193, 7, 0.1); border-radius: 10px; padding: 1rem; margin: 1rem 0; border-left: 4px solid #FFC107;'>
        <h3 style='margin: 0 0 1rem 0; color: #FFC107;'>⚙️ Pressing Parameters</h3>
    </div>
    """, unsafe_allow_html=True)

    col3, col4 = st.columns(2)
    with col3:
        target_pressure_1_lbin2 = st.number_input("🎯 Target Pressure 1 (lb/in²)", value=0.0, format="%.2f",
                                                help="Target pressure for the pressing operation")
        bottom_die_cavity_thickness_mm = st.number_input("📏 Bottom Die Cavity Thickness (mm)", value=0.0, format="%.2f",
                                                      help="Thickness of the bottom die cavity")
        top_die_cavity_thickness_mm = st.number_input("📏 Top Die Cavity Thickness (mm)", value=0.0, format="%.2f",
                                                    help="Thickness of the top die cavity")
        green_body_peak_pressure_ftlb = st.number_input("📈 Green Body Peak Pressure (ft-lb)", value=0.0, format="%.2f",
                                                      help="Peak pressure achieved during pressing")

    with col4:
        green_body_compression_time_s = st.number_input("⏱️ Green Body Compression Time (s)", value=0.0, format="%.2f",
                                                      help="Time taken for compression")
        substrate_thickness_mm = st.number_input("📏 Substrate Thickness (mm)", value=0.0, format="%.2f",
                                               help="Thickness of the substrate")
        pressure_log_file_name = st.text_input("📄 Pressure Log File Name",
                                             help="Name of the pressure log file")

    # Notes Section
    st.markdown("""
    <div style='background: rgba(255, 255, 255, 0.05); border-radius: 10px; padding: 1rem; margin: 1rem 0; border-left: 4px solid #e0e0e0;'>
        <h3 style='margin: 0 0 1rem 0; color: #e0e0e0;'>📝 Additional Notes</h3>
    </div>
    """, unsafe_allow_html=True)

    notes = st.text_area("Green Compact Notes", height=100,
                       placeholder="Enter any observations, issues, or special notes about the green compact preparation...")

    # Submit section with modern styling
    st.markdown("---")
    col_submit1, col_submit2, col_submit3 = st.columns([1, 2, 1])
    with col_submit2:
        submitted = st.form_submit_button("💾 Save Green Compact Data", use_container_width=True)
        if submitted:
            green_compact_data = {
                "SampleID": sample_id,
                "TailsetID": tailset_id,
                "PowderSource": powder_source,
                "PowderLot": powder_lot,
                "AdhesionLayer": adhesion_layer,
                "TargetPressure1_lbs_in2": target_pressure_1_lbin2,
                "Bottom_DieCavityThickness_mm": bottom_die_cavity_thickness_mm,
                "Top_DieCavityThickness_mm": top_die_cavity_thickness_mm,
                "GreenCompactMass_g": green_compact_mass_g,
                "GreenBodyPeakPressure_ftlb": green_body_peak_pressure_ftlb,
                "GreenBodyCompressionTime_s": green_body_compression_time_s,
                "SubstrateMaterial": substrate_material,
                "SubstrateThickness_mm": substrate_thickness_mm,
                "SubstrateMass_g": substrate_mass_g,
                "PressureLogFileName": pressure_log_file_name,
                "GreenCompactNotes": notes,
            }
            insert_green_compact_data(green_compact_data)