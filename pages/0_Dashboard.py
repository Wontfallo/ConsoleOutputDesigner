import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt

# Load data
import sqlite3

# --- Database Configuration ---
DB_FILE_PATH = "All_Tables_FFROM_ACCESS_SQL.db"

@st.cache_data
def load_data():
    """
    Connects to the SQLite database and loads the Tbl_Data_SinterInfo table into a DataFrame.
    """
    try:
        conn = sqlite3.connect(DB_FILE_PATH)
        df = pd.read_sql_query("SELECT * FROM Tbl_Data_SinterInfo", conn)
        df['FabricationDate'] = pd.to_datetime(df['FabricationDate'], format='mixed', errors='coerce')
        return df
    except sqlite3.Error as e:
        st.error(f"Database error: {e}")
        return pd.DataFrame()
    finally:
        if conn:
            conn.close()

df = load_data()

# App title
st.title("Sinter Database Dashboard")

# --- Sidebar Filters ---
st.sidebar.header("Filters")

if not df.empty:
    # Date range filter
    min_date = df['FabricationDate'].min().date()
    max_date = df['FabricationDate'].max().date()
    start_date, end_date = st.sidebar.date_input(
        "Fabrication Date Range",
        [min_date, max_date],
        min_value=min_date,
        max_value=max_date
    )

    # Sample type filter
    sample_types = df['SampleType'].unique()
    selected_sample_types = st.sidebar.multiselect(
        "Sample Type",
        sample_types,
        default=sample_types
    )

    # Filter the dataframe
    filtered_df = df[
        (df['FabricationDate'].dt.date >= start_date) &
        (df['FabricationDate'].dt.date <= end_date) &
        (df['SampleType'].isin(selected_sample_types))
    ]

    # --- Dashboard Visualizations ---

    st.header("Sample Overview")

    # Sample Count by Type
    st.subheader("Sample Count by Type")
    sample_type_counts = filtered_df['SampleType'].value_counts()
    st.bar_chart(sample_type_counts, color="#ffaa00")

    # Samples Over Time
    st.subheader("Samples Fabricated Over Time")
    fabrication_over_time = filtered_df.set_index('FabricationDate').resample('ME').size()
    st.line_chart(fabrication_over_time, color="#00aa00")

    # Operator Contribution
    st.subheader("Operator Contribution")
    operator_counts = filtered_df['PrimaryOperator'].value_counts()
    st.bar_chart(operator_counts, color="#aa00ff")

    # Die Set Usage
    st.subheader("Die Set Usage")
    die_set_counts = filtered_df['DieSet'].value_counts()
    st.bar_chart(die_set_counts, color="#00aaff")

    # Category Breakdown
    st.subheader("Sample Category Breakdown")
    category_counts = filtered_df['Category'].value_counts()
    st.bar_chart(category_counts, color="#ff00aa")

    # Substrate Usage
    st.subheader("Substrate Usage")
    substrate_counts = filtered_df['Substrate'].value_counts()
    st.bar_chart(substrate_counts, color="#aaff00")
else:
    st.warning("No data found. Please ensure the database is created and contains data.")

# --- Additional Visualizations ---
st.header("Additional Visualizations")

if not df.empty:
    col1, col2 = st.columns(2)

    with col1:
        # Sample Type Distribution
        st.subheader("Sample Type Distribution")
        if not sample_type_counts.empty:
            fig, ax = plt.subplots()
            colors = plt.cm.viridis([i/len(sample_type_counts) for i in range(len(sample_type_counts))])
            ax.pie(sample_type_counts, labels=sample_type_counts.index, autopct="%1.1f%%", startangle=90, colors=colors)
            ax.axis('equal')  # Equal aspect ratio ensures that pie is drawn as a circle.
            st.pyplot(fig)
        else:
            st.write("No data to display.")

    with col2:
        # Primary Operator Distribution
        st.subheader("Primary Operator Distribution")
        if not operator_counts.empty:
            fig, ax = plt.subplots()
            colors = plt.cm.plasma([i/len(operator_counts) for i in range(len(operator_counts))])
            ax.pie(operator_counts, labels=operator_counts.index, autopct="%1.1f%%", startangle=90, colors=colors)
            ax.axis('equal')  # Equal aspect ratio ensures that pie is drawn as a circle.
            st.pyplot(fig)
        else:
            st.write("No data to display.")