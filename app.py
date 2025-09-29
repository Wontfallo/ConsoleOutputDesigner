import streamlit as st

# Configure the page for multi-page app
st.set_page_config(
    page_title="Sinter Database",
    page_icon="🔬",
    layout="wide",
    initial_sidebar_state="expanded",
    menu_items={
        'Get Help': None,
        'Report a bug': None,
        'About': None,
    }
)

# Multi-page app - main page content is minimal
st.title("🔬 Sinter Database Management System")
st.markdown("---")

# Add navigation instructions
st.info("👈 Use the sidebar to navigate between different sections of the application.")

# Add some basic app info
col1, col2, col3 = st.columns(3)
with col1:
    st.metric("Database Status", "Connected", "✅")
with col2:
    st.metric("Pages Available", "8", "📄")
with col3:
    st.metric("Last Updated", "2024", "🔄")

# Hide the default Streamlit menu to reduce 404 errors
st.markdown("""
<style>
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
</style>
""", unsafe_allow_html=True)