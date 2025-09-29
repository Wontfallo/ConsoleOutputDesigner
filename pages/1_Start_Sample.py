import streamlit as st
import pandas as pd
import datetime
import sqlite3

# Initialize session state for workflow
if 'workflow_started' not in st.session_state:
    st.session_state.workflow_started = False

if 'current_step' not in st.session_state:
    st.session_state.current_step = 1

if 'sample_data' not in st.session_state:
    st.session_state.sample_data = {}

if 'tailset_id' not in st.session_state:
    st.session_state.tailset_id = None

# Modal state management
if 'show_resume_modal' not in st.session_state:
    st.session_state.show_resume_modal = False

if 'show_new_sample_modal' not in st.session_state:
    st.session_state.show_new_sample_modal = False

if 'show_existing_modal' not in st.session_state:
    st.session_state.show_existing_modal = False

if 'show_create_modal' not in st.session_state:
    st.session_state.show_create_modal = False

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
from database_config import get_database_connection, get_database_path, test_database
TABLE_NAME = "Tbl_Data_SinterInfo"

def get_next_sample_id():
    """
    Gets the next sequential SampleID from the database.
    """
    conn = None
    try:
        conn = get_database_connection()
        cursor = conn.cursor()

        # Get the maximum SampleID as integer
        cursor.execute('SELECT MAX(CAST(SampleID AS INTEGER)) FROM Tbl_Data_SinterInfo WHERE SampleID GLOB "[0-9]*"')
        result = cursor.fetchone()[0]

        # If no records exist, start with 1
        next_id = (result + 1) if result is not None else 1
        return str(next_id)

    except sqlite3.Error as e:
        st.error(f"Database error getting next SampleID: {e}")
        return "1"  # Fallback to 1 if error
    finally:
        if conn:
            conn.close()

# Test database connection on startup
if not test_database():
    st.error("❌ Database connection failed! Please check your database configuration.")
    st.stop()

# --- Database Functions ---
def load_data_for_options():
    """
    Connects to the SQLite database and loads unique values for dropdowns from various tables.
    """
    conn = None
    try:
        conn = get_database_connection()

        sample_types = pd.read_sql_query("SELECT SampleTypeName FROM Tbl_SampleType", conn)['SampleTypeName'].tolist()
        operators = pd.read_sql_query("SELECT FullName FROM Tbl_Users", conn)['FullName'].tolist()
        # Use specific form factors instead of all die sets
        form_factors = ["MXC", "5 Lug", "3 Lug", "DHX", "ICP"]
        categories = pd.read_sql_query("SELECT SinterCategoryName FROM Tbl_SinterCategory", conn)['SinterCategoryName'].tolist()
        substrates = pd.read_sql_query("SELECT SubstrateMaterialName FROM Tbl_SubstrateMaterial", conn)['SubstrateMaterialName'].tolist()

        return {
            "sample_types": sample_types,
            "operators": operators,
            "form_factors": form_factors,  # Changed from diesets to form_factors
            "categories": categories,
            "substrates": substrates,
        }
    except sqlite3.Error as e:
        st.error(f"Database error loading options: {e}")
        return {}
    finally:
        if conn:
            conn.close()

def get_existing_tailset_ids():
    """
    Gets all existing tailset IDs from the database.
    """
    conn = None
    try:
        conn = get_database_connection()
        # Try to get from TailsetID first, fall back to SampleID for backward compatibility
        try:
            df = pd.read_sql_query("SELECT DISTINCT TailsetID FROM Tbl_Data_SinterInfo WHERE TailsetID LIKE 'TS%'", conn)
            if not df.empty:
                return df['TailsetID'].tolist()
        except sqlite3.Error:
            pass  # TailsetID column might not exist yet

        # Fallback to SampleID
        df = pd.read_sql_query("SELECT DISTINCT SampleID FROM Tbl_Data_SinterInfo WHERE SampleID LIKE 'TS%'", conn)
        return df['SampleID'].tolist()
    except sqlite3.Error as e:
        st.error(f"Database error loading tailset IDs: {e}")
        return []
    finally:
        if conn:
            conn.close()

def add_new_operator(operator_name):
    """
    Adds a new operator to the Tbl_Users table.
    """
    conn = None
    try:
        conn = get_database_connection()
        cursor = conn.cursor()

        # Insert new operator
        cursor.execute("INSERT INTO Tbl_Users (FullName) VALUES (?)", (operator_name,))
        conn.commit()
        st.success(f"Added new operator: {operator_name}")

        # Return success without rerun - let Streamlit handle the refresh
        return True
    except sqlite3.Error as e:
        st.error(f"Database error adding operator: {e}")
        return False
    finally:
        if conn:
            conn.close()

def add_new_tailset_id(tailset_number):
    """
    Generates and returns a new tailset ID in the format TSXXX.
    Also checks if the tailset ID already exists in the database.
    """
    new_tailset_id = f"TS{tailset_number:03d}"

    # Check if this tailset ID already exists
    existing_ids = get_existing_tailset_ids()
    if new_tailset_id in existing_ids:
        st.warning(f"Tailset ID {new_tailset_id} already exists. Please choose a different number.")
        return None

    return new_tailset_id

def save_progress_to_database(sample_data, step_number):
    """
    Saves current progress to a temporary table for later resumption.
    """
    conn = None
    try:
        conn = get_database_connection()
        cursor = conn.cursor()

        # Create temporary progress table if it doesn't exist
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS Tbl_Sample_Progress (
                session_id TEXT PRIMARY KEY,
                tailset_id TEXT,
                step_number INTEGER,
                sample_data TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')

        # Generate a session ID based on tailset ID and timestamp
        session_id = f"{sample_data.get('tailset_id', 'unknown')}_{int(datetime.datetime.now().timestamp())}"

        # Convert sample data to JSON string for storage
        import json
        sample_data_json = json.dumps(sample_data)

        # Insert or update progress
        cursor.execute('''
            INSERT OR REPLACE INTO Tbl_Sample_Progress
            (session_id, tailset_id, step_number, sample_data, updated_at)
            VALUES (?, ?, ?, ?, CURRENT_TIMESTAMP)
        ''', (session_id, sample_data.get('tailset_id'), step_number, sample_data_json))

        conn.commit()
        return session_id

    except sqlite3.Error as e:
        st.error(f"Database error saving progress: {e}")
        return None
    finally:
        if conn:
            conn.close()

def load_progress_from_database(tailset_id):
    """
    Loads saved progress for a given tailset ID.
    """
    conn = None
    try:
        conn = get_database_connection()
        cursor = conn.cursor()

        cursor.execute('''
            SELECT sample_data, step_number FROM Tbl_Sample_Progress
            WHERE tailset_id = ?
            ORDER BY updated_at DESC
            LIMIT 1
        ''', (tailset_id,))

        result = cursor.fetchone()
        if result:
            import json
            sample_data = json.loads(result[0])
            step_number = result[1]
            return sample_data, step_number

        return None, 1

    except sqlite3.Error as e:
        st.error(f"Database error loading progress: {e}")
        return None, 1
    finally:
        if conn:
            conn.close()

def show_resume_modal():
    """Shows modal for resuming previous work"""
    st.markdown("### 🔄 Resume Previous Work")

    # Get existing tailset IDs with saved progress
    conn = None
    try:
        conn = get_database_connection()
        cursor = conn.cursor()

        cursor.execute('''
            SELECT DISTINCT tailset_id, step_number, updated_at
            FROM Tbl_Sample_Progress
            ORDER BY updated_at DESC
        ''')

        results = cursor.fetchall()
        if results:
            st.markdown("**Select a sample to resume:**")
            for tailset_id, step_number, updated_at in results:
                col1, col2, col3 = st.columns([2, 1, 1])
                with col1:
                    st.markdown(f"**{tailset_id}**")
                with col2:
                    st.caption(f"Step {step_number}")
                with col3:
                    if st.button(f"▶️ Resume", key=f"resume_{tailset_id}"):
                        # Load the saved data
                        cursor.execute('''
                            SELECT sample_data FROM Tbl_Sample_Progress
                            WHERE tailset_id = ?
                            ORDER BY updated_at DESC
                            LIMIT 1
                        ''', (tailset_id,))

                        result = cursor.fetchone()
                        if result:
                            import json
                            sample_data = json.loads(result[0])

                            # Restore session state
                            st.session_state.sample_data.update(sample_data)
                            st.session_state.tailset_id = tailset_id
                            st.session_state.sample_id = get_next_sample_id()
                            st.session_state.current_step = step_number
                            st.session_state.workflow_started = True

                            st.success(f"✅ Resumed {tailset_id} from Step {step_number}")
                            st.info(f"📋 Assigned Sample ID: {st.session_state.sample_id}")
                            # Don't use st.rerun() - let Streamlit handle the refresh naturally
        else:
            st.info("No saved progress found.")

    except sqlite3.Error as e:
        st.error(f"Database error: {e}")
    finally:
        if conn:
            conn.close()

    if st.button("⬅️ Back", key="back_from_resume"):
        st.session_state.show_resume_modal = False
        # Don't use st.rerun() - let Streamlit handle the refresh naturally

def show_new_sample_modal():
    """Shows modal for creating new sample"""
    st.markdown("### 📋 Create New Sample")

    # Get existing tailset IDs for reference
    existing_ids = get_existing_tailset_ids()

    st.markdown("**Choose Tailset ID:**")
    col1, col2 = st.columns(2)

    with col1:
        if st.button("🔖 Use Existing ID", use_container_width=True):
            st.session_state.show_existing_modal = True
            st.session_state.show_new_sample_modal = False
            # Don't use st.rerun() - let Streamlit handle the refresh naturally

    with col2:
        if st.button("➕ Create New ID", use_container_width=True):
            st.session_state.show_create_modal = True
            st.session_state.show_new_sample_modal = False
            # Don't use st.rerun() - let Streamlit handle the refresh naturally

    if st.button("⬅️ Back", key="back_from_new"):
        st.session_state.show_new_sample_modal = False
        # Don't use st.rerun() - let Streamlit handle the refresh naturally

def show_existing_id_modal():
    """Shows existing tailset IDs for selection"""
    st.markdown("### 🔖 Select Existing Tailset ID")

    existing_ids = get_existing_tailset_ids()
    if existing_ids:
        col1, col2, col3 = st.columns([2, 1, 1])
        with col1:
            selected_id = st.selectbox("Available Tailset IDs:", existing_ids, key="existing_id_select")
        with col2:
            st.caption("Selected")
        with col3:
            if st.button("✅ Use This ID", key="confirm_existing"):
                st.session_state.tailset_id = selected_id
                st.session_state.sample_id = get_next_sample_id()
                st.session_state.workflow_started = True
                st.success(f"✅ Using existing Tailset ID: {selected_id}")
                st.info(f"📋 Assigned Sample ID: {st.session_state.sample_id}")
                # Don't use st.rerun() - let Streamlit handle the refresh naturally
    else:
        st.info("No existing tailset IDs found.")

    if st.button("⬅️ Back", key="back_from_existing"):
        st.session_state.show_existing_modal = False
        # Don't use st.rerun() - let Streamlit handle the refresh naturally

def show_create_id_modal():
    """Shows interface for creating new tailset ID"""
    st.markdown("### ➕ Create New Tailset ID")

    new_tailset_number = st.number_input("Enter Tailset Number", min_value=1, step=1, key="create_tailset_number")

    if new_tailset_number:
        generated_id = f"TS{int(new_tailset_number):03d}"

        # Check if it already exists
        existing_ids = get_existing_tailset_ids()
        if generated_id in existing_ids:
            st.error(f"Tailset ID {generated_id} already exists!")
        else:
            st.success(f"Will create: {generated_id}")

            if st.button("✅ Create This ID", key="confirm_create"):
                st.session_state.tailset_id = generated_id
                st.session_state.sample_id = get_next_sample_id()
                st.session_state.workflow_started = True
                st.success(f"✅ Created new Tailset ID: {generated_id}")
                st.info(f"📋 Assigned Sample ID: {st.session_state.sample_id}")
                # Navigate to same page to refresh and show the form
                st.switch_page("pages/1_Start_Sample.py")

    if st.button("⬅️ Back", key="back_from_create"):
        st.session_state.show_create_modal = False
        # Don't use st.rerun() - let Streamlit handle the refresh naturally

def show_workflow_form():
    """Shows the main workflow form after workflow starts"""
    # Load data for form dropdowns
    options_data = load_data_for_options()

    if options_data:
        # Sample Information Section
        st.markdown("""
        <div style='background: rgba(102, 126, 234, 0.1); border-radius: 10px; padding: 1rem; margin: 1rem 0; border-left: 4px solid #667eea;'>
            <h3 style='margin: 0 0 1rem 0; color: #667eea;'>📝 Sample Information</h3>
        </div>
        """, unsafe_allow_html=True)

        # Display current tailset ID
        st.info(f"🔖 Current Tailset ID: **{st.session_state.tailset_id}**")

        # Sample Information - Two columns
        col1, col2 = st.columns(2)
        with col1:
            st.markdown("**Basic Details**")

            # Use static values for Asteroid MN82
            sample_type = "Asteroid MN82"  # Static value
            sample_type_abbreviation = "MNPRD"  # Static value

            # Get current values from session state
            current_category = st.session_state.sample_data.get('category', options_data.get("categories", ["Production"])[0] if options_data.get("categories") else "Production")

            # Display the static sample type (read-only)
            st.info(f"📦 Sample Type: **{sample_type}** (MNPRD)")
            st.caption("Sample type is fixed to Asteroid MN82 for this application")
            fabrication_date = st.date_input("📅 Fabrication Date", datetime.date.today(),
                                            help="When will this sample be fabricated?",
                                            key="fabrication_date")
            category = st.selectbox("🏷️ Category", options=options_data.get("categories", []),
                                   help="Select the appropriate category for this sample",
                                   index=options_data.get("categories", []).index(current_category) if current_category in options_data.get("categories", []) else 0,
                                   key="category")

        with col2:
            st.markdown("**Process Details**")
            # Primary Operator with "Add new operator name" functionality
            operator_options = ["Add new operator name"] + options_data.get("operators", [])
            current_operator = st.session_state.sample_data.get('primary_operator', operator_options[0] if operator_options else "")

            primary_operator_selection = st.selectbox("👨‍🔬 Primary Operator", options=operator_options,
                                                     help="Select existing operator or add a new one",
                                                     index=operator_options.index(current_operator) if current_operator in operator_options else 0,
                                                     key="primary_operator_selection")

            # Handle adding new operator
            if primary_operator_selection == "Add new operator name":
                new_operator = st.text_input("New Operator Name", placeholder="Enter operator name", key="new_operator")
                if new_operator and st.button("Add Operator"):
                    if add_new_operator(new_operator):
                        st.session_state.new_operator_name = new_operator
                        # Don't use st.rerun() - let Streamlit handle the refresh naturally
                primary_operator = st.session_state.get("new_operator_name")
            else:
                primary_operator = primary_operator_selection

            # Get current values from session state
            current_secondary_operator = st.session_state.sample_data.get('secondary_operator', "None")
            current_die_set = st.session_state.sample_data.get('die_set_form_factor', "Select Form Factor")
            current_substrate = st.session_state.sample_data.get('substrate', options_data.get("substrates", ["silver coated copper"])[0] if options_data.get("substrates") else "silver coated copper")

            secondary_operator = st.selectbox("👨‍🔬 Secondary Operator", options=["None"] + options_data.get("operators", []),
                                             help="Optional secondary operator",
                                             index=(["None"] + options_data.get("operators", [])).index(current_secondary_operator) if current_secondary_operator in ["None"] + options_data.get("operators", []) else 0,
                                             key="secondary_operator")
            form_factor_options = ["Select Form Factor"] + options_data.get("form_factors", [])
            die_set_form_factor = st.selectbox("🔧 Die Set Form Factor", options=form_factor_options,
                                               help="Select the die set form factor (MXC, 5 Lug, 3 Lug, DHX, ICP)",
                                               index=form_factor_options.index(current_die_set) if current_die_set in form_factor_options else 0,
                                               key="die_set_form_factor")
            substrate = st.selectbox("⚡ Substrate", options=options_data.get("substrates", []),
                                    help="Select the substrate material",
                                    index=options_data.get("substrates", []).index(current_substrate) if current_substrate in options_data.get("substrates", []) else 0,
                                    key="substrate")


        # Additional Details Section
        st.markdown("""
        <div style='background: rgba(255, 255, 255, 0.05); border-radius: 10px; padding: 1rem; margin: 1rem 0; border-left: 4px solid #e0e0e0;'>
            <h3 style='margin: 0 0 1rem 0; color: #e0e0e0;'>📝 Additional Details</h3>
        </div>
        """, unsafe_allow_html=True)

        # Get current notes from session state
        current_notes = st.session_state.sample_data.get('notes', "")
        notes = st.text_area("Notes", height=100, placeholder="Enter any additional notes or special instructions...",
                           value=current_notes, key="notes")

        # Navigation buttons - OUTSIDE FORM
        st.markdown("---")
        col1, col2, col3 = st.columns([1, 2, 1])
        with col1:
            if st.button("⬅️ Back", use_container_width=True):
                st.session_state.current_step = max(1, st.session_state.current_step - 1)
                # Don't use st.rerun() - let Streamlit handle the refresh naturally

        with col2:
            # Save to database for persistence
            if st.button("💾 Save & Continue to Green Compact", use_container_width=True):
                # Comprehensive validation
                if not st.session_state.tailset_id:
                    st.error("Please select or create a valid Tailset ID.")
                    st.stop()

                if not primary_operator:
                    st.error("Please select or add a Primary Operator.")
                    st.stop()

                if not fabrication_date:
                    st.error("Please select a Fabrication Date.")
                    st.stop()

                if not category or category == "Select Category":
                    st.error("Please select a Category.")
                    st.stop()

                if not die_set_form_factor or die_set_form_factor == "Select Form Factor":
                    st.error("Please select a Die Set Form Factor.")
                    st.stop()

                if not substrate or substrate == "Select Substrate":
                    st.error("Please select a Substrate.")
                    st.stop()

                # Prepare data for saving
                current_data = {
                    'tailset_id': st.session_state.tailset_id,
                    'sample_type': sample_type,  # "Asteroid MN82"
                    'sample_type_abbreviation': sample_type_abbreviation,  # "MNPRD"
                    'fabrication_date': str(fabrication_date),
                    'primary_operator': primary_operator,
                    'secondary_operator': secondary_operator if secondary_operator != "None" else None,
                    'category': category,
                    'die_set_form_factor': die_set_form_factor,
                    'substrate': substrate,
                    'notes': notes,
                }

                # Save to database for permanent storage
                session_id = save_progress_to_database(current_data, 1)

                if session_id:
                    # Also save to session state for immediate use
                    st.session_state.sample_data.update(current_data)

                    st.success("✅ Progress saved to database! You can resume this work later.")
                    st.info(f"Session ID: {session_id[:20]}... (saved for later resumption)")
                    st.session_state.current_step = 2

                    # Navigate to Green Compact page instead of rerun
                    st.success("🎉 Moving to Green Compact...")
                    st.switch_page("pages/2_Green_Compact.py")
                else:
                    st.error("Failed to save progress. Please try again.")

        with col3:
            if st.button("Next ➡️", use_container_width=True):
                # Comprehensive validation
                if not st.session_state.tailset_id:
                    st.error("Please select or create a valid Tailset ID.")
                    st.stop()

                if not primary_operator:
                    st.error("Please select or add a Primary Operator.")
                    st.stop()

                if not fabrication_date:
                    st.error("Please select a Fabrication Date.")
                    st.stop()

                if not category or category == "Select Category":
                    st.error("Please select a Category.")
                    st.stop()

                if not die_set_form_factor or die_set_form_factor == "Select Form Factor":
                    st.error("Please select a Die Set Form Factor.")
                    st.stop()

                if not substrate or substrate == "Select Substrate":
                    st.error("Please select a Substrate.")
                    st.stop()

                # Prepare data for saving
                current_data = {
                    'tailset_id': st.session_state.tailset_id,
                    'sample_type': sample_type,
                    'fabrication_date': str(fabrication_date),
                    'primary_operator': primary_operator,
                    'secondary_operator': secondary_operator if secondary_operator != "None" else None,
                    'category': category,
                    'die_set_form_factor': die_set_form_factor,
                    'substrate': substrate,
                    'notes': notes,
                }

                # Save to database for permanent storage
                session_id = save_progress_to_database(current_data, 1)

                if session_id:
                    # Also save to session state for immediate use
                    st.session_state.sample_data.update(current_data)

                    st.success("✅ Progress saved to database!")
                    st.session_state.current_step = 2  # Move to next step

                    # Navigate to Green Compact page instead of rerun
                    st.success("🎉 Moving to Green Compact...")
                    st.switch_page("pages/2_Green_Compact.py")
                else:
                    st.error("Failed to save progress. Please try again.")
    else:
        st.warning("Could not load data for form options. Please ensure the database is created and contains data.")

def insert_new_sample(data_dict):
    """
    Inserts a new sample record into the Tbl_Data_SinterInfo table.
    """
    conn = None
    try:
        conn = get_database_connection()
        cursor = conn.cursor()

        columns = ', '.join(data_dict.keys())
        placeholders = ', '.join(['?' for _ in data_dict.values()])
        query = f"INSERT INTO {TABLE_NAME} ({columns}) VALUES ({placeholders})"

        cursor.execute(query, tuple(data_dict.values()))
        conn.commit()

        st.success("Sample submitted and saved to the database successfully!")
        st.balloons()
    except sqlite3.Error as e:
        st.error(f"Database error inserting sample: {e}")
    finally:
        if conn:
            conn.close()


# --- Streamlit App ---
st.set_page_config(layout="wide", page_icon="🔬")

# Header with modern styling
col1, col2, col3 = st.columns([1, 2, 1])
with col2:
    st.markdown("""
    <div style='text-align: center; padding: 2rem;'>
        <h1 style='font-size: 3rem; margin-bottom: 0.5rem;'>🚀 Start Sample</h1>
        <p style='font-size: 1.2rem; color: #b0b0b0; margin-top: 0;'>Begin the sample creation workflow (tracked by Tailset ID)</p>
    </div>
    """, unsafe_allow_html=True)

def show_workflow_start():
    """Shows the workflow start interface with modals"""
    st.markdown("---")
    st.markdown("### 🚀 Start Sample Creation Workflow")

    col1, col2 = st.columns(2)
    with col1:
        if st.button("🔄 Resume Previous Work", use_container_width=True,
                    help="Continue working on a previously saved sample"):
            st.session_state.show_resume_modal = True

    with col2:
        if st.button("📋 Start New Sample", use_container_width=True,
                    help="Create a completely new sample from scratch"):
            st.session_state.show_new_sample_modal = True

    # Show modals based on user choice
    if st.session_state.get('show_resume_modal', False):
        show_resume_modal()
        # Don't use st.rerun() - let Streamlit handle the refresh naturally

    if st.session_state.get('show_new_sample_modal', False):
        show_new_sample_modal()
        # Don't use st.rerun() - let Streamlit handle the refresh naturally

    if st.session_state.get('show_existing_modal', False):
        show_existing_id_modal()
        # Don't use st.rerun() - let Streamlit handle the refresh naturally

    if st.session_state.get('show_create_modal', False):
        show_create_id_modal()
        # Don't use st.rerun() - let Streamlit handle the refresh naturally

    # Lock all form access until workflow starts
    st.markdown("""
    <div style='background: rgba(255, 165, 0, 0.1); border-radius: 10px; padding: 2rem; margin: 2rem 0; border: 1px solid rgba(255, 165, 0, 0.3);'>
        <h4 style='margin: 0; color: #ffa500;'>⏸️ Workflow Paused</h4>
        <p style='margin: 0.5rem 0 0 0; color: #ffa500;'>Please select "Resume Previous Work" or "Start New Sample" to begin.</p>
    </div>
    """, unsafe_allow_html=True)

# Check if workflow has started
if not st.session_state.workflow_started:
    show_workflow_start()
else:
    # If workflow has started, show the normal form
    show_workflow_form()
