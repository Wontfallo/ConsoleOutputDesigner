import streamlit as st
import pandas as pd
from fpdf import FPDF

# Load data
import sqlite3

# --- Database Configuration ---
DB_FILE_PATH = "All_Tables_FFROM_ACCESS_SQL.db"

@st.cache_data
def load_all_data():
    """
    Connects to the SQLite database and loads a merged DataFrame with all traveler data.
    """
    conn = None
    try:
        conn = sqlite3.connect(DB_FILE_PATH)
        # Use LEFT JOINs to ensure all samples from Tbl_Data_SinterInfo are included
        query = """
        SELECT *
        FROM Tbl_Data_SinterInfo si
        LEFT JOIN Tbl_Data_SubstratePrep sp ON si.SampleID = sp.SampleName
        LEFT JOIN Tbl_Data_GreenCompactPrep gcp ON si.SampleID = gcp.SampleName
        LEFT JOIN Tbl_Data_SinterPrep sip ON si.SampleID = sip.SampleName
        """
        df = pd.read_sql_query(query, conn)
        return df
    except sqlite3.Error as e:
        st.error(f"Database error: {e}")
        return pd.DataFrame()
    finally:
        if conn:
            conn.close()

def generate_pdf_traveler(sample_data):
    """Generates a PDF traveler from the sample data."""
    pdf = FPDF()
    pdf.add_page()
    pdf.set_font("Arial", 'B', 16)
    
    # --- Header ---
    pdf.cell(0, 10, 'Sinter Traveler', 0, 1, 'C')
    pdf.set_font("Arial", '', 12)
    pdf.cell(0, 10, f"Sinter Number: {sample_data.get('SinterName', 'N/A')}", 0, 1)
    pdf.ln(5)

    # --- Sample Information ---
    pdf.set_font("Arial", 'B', 14)
    pdf.cell(0, 10, 'Sample Information', 0, 1)
    pdf.set_font("Arial", '', 12)
    # A dictionary to map database columns to display labels
    sample_info_fields = {
        'Category': 'Category', 'SampleType': 'Sample Type', 'DieSet': 'Die Set',
        'PrimaryOperator': 'Primary Operator', 'SecondaryOperator': 'Secondary Operator',
        'FabricationDate': 'Fabrication Date', 'SinterName': 'Sinter Name'
    }
    for col, label in sample_info_fields.items():
         pdf.cell(0, 8, f"{label}: {sample_data.get(col, 'N/A')}", 0, 1)
    pdf.ln(5)

    # --- Substrate Preparation ---
    pdf.set_font("Arial", 'B', 14)
    pdf.cell(0, 10, 'Substrate Preparation', 0, 1)
    pdf.set_font("Arial", '', 12)
    substrate_fields = {'SubstrateCoatingType': 'Substrate Coating Type', 'SubstratePrepNotes': 'Substrate Preparation Notes'}
    for col, label in substrate_fields.items():
        pdf.cell(0, 8, f"{label}: {sample_data.get(col, 'N/A')}", 0, 1)
    pdf.ln(5)
    
    # --- Green Compact Preparation ---
    pdf.set_font("Arial", 'B', 14)
    pdf.cell(0, 10, 'Green Compact Preparation', 0, 1)
    pdf.set_font("Arial", '', 12)
    green_compact_fields = {
        'PowderSource': 'Powder Source', 'PowderLot': 'Powder Lot', 'AdhesionLayer': 'Adhesion Layer',
        'TargetPressure1_lbs_in2': 'Target Pressure 1 (lb/in^2)', 'Bottom_DieCavityThickness_mm': 'Bottom Die Cavity Thickness (mm)',
        'Top_DieCavityThickness_mm': 'Top Die Cavity Thickness (mm)', 'GreenCompactMass_g': 'Green Compact Mass (g)',
        'GreenBodyPeakPressure_ftlb': 'Green Body Peak Pressure (ft-lb)', 'GreenBodyCompressionTime_s': 'Green Body Compression Time (s)',
        'SubstrateMaterial': 'Substrate Material', 'SubstrateThickness_mm': 'Substrate Thickness (mm)',
        'SubstrateMass_g': 'Substrate Mass (g)', 'PressureLogFileName': 'Pressure Log File Name', 'GreenCompactNotes': 'Green Compact Notes'
    }
    for col, label in green_compact_fields.items():
        pdf.cell(0, 8, f"{label}: {sample_data.get(col, 'N/A')}", 0, 1)
    pdf.ln(5)

    # --- Sinter Preparation ---
    pdf.set_font("Arial", 'B', 14)
    pdf.cell(0, 10, 'Sinter Preparation', 0, 1)
    pdf.set_font("Arial", '', 12)
    sinter_fields = {'FurnaceID': 'Furnace ID', 'ClampID': 'Clamp ID'}
    for col, label in sinter_fields.items():
        pdf.cell(0, 8, f"{label}: {sample_data.get(col, 'N/A')}", 0, 1)
        
    return pdf.output(dest='S').encode('latin-1')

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

st.title("Sample Traveler")

# Get current sample data from session state
current_sample_id = st.session_state.get('sample_data', {}).get('SampleID', '')
tailset_id = st.session_state.get('tailset_id', '')

# Show current workflow info
st.markdown(f"""
<div style='background: rgba(255, 255, 255, 0.05); border-radius: 10px; padding: 1rem; margin: 1rem 0; border-left: 4px solid #e0e0e0;'>
    <h4 style='margin: 0; color: #e0e0e0;'>🔄 Current Workflow</h4>
    <p style='margin: 0.5rem 0 0 0; color: #b0b0b0;'>
        Sample ID: <strong>{current_sample_id}</strong> | Tailset ID: <strong>{tailset_id}</strong>
    </p>
</div>
""", unsafe_allow_html=True)

df = load_all_data()

if not df.empty:
    # Select a sample
    sample_id = st.selectbox("Select Sample ID", df['SampleID'].unique())

    if sample_id:
        # Get all data for the selected sample
        sample_data = df[df['SampleID'] == sample_id].iloc[0]

        st.header(f"Traveler for Sample: {sample_id}")
        
        # --- Display Data Sections ---
        st.subheader("Sample Information")
        st.json(sample_data.to_dict()) # For debugging and quick viewing

        # --- PDF Generation ---
        if st.button("Generate Printable Traveler (PDF)"):
            pdf_output = generate_pdf_traveler(sample_data)
            st.download_button(
                label="Download PDF",
                data=pdf_output,
                file_name=f"traveler_{sample_id}.pdf",
                mime="application/pdf"
            )
else:
    st.warning("No data found. Please ensure the database is created and contains data.")