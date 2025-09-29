import os
import sqlite3
import streamlit as st
from pathlib import Path

class DatabaseConfig:
    """Centralized database configuration with path resolution"""

    def __init__(self):
        self.db_filename = "All_Tables_FFROM_ACCESS_SQL.db"
        self.db_path = None
        self._resolve_database_path()

    def _resolve_database_path(self):
        """Find the database file using multiple fallback strategies"""

        # Strategy 1: Check current directory
        current_dir = Path.cwd()
        potential_path = current_dir / self.db_filename
        if potential_path.exists():
            self.db_path = str(potential_path)
            return

        # Strategy 2: Check parent directory
        parent_dir = current_dir.parent
        potential_path = parent_dir / self.db_filename
        if potential_path.exists():
            self.db_path = str(potential_path)
            return

        # Strategy 3: Check if user has set a custom path in session state
        if 'db_path' in st.session_state:
            if os.path.exists(st.session_state.db_path):
                self.db_path = st.session_state.db_path
                return

        # Strategy 4: Ask user for database location
        self._prompt_for_database_path()

    def _prompt_for_database_path(self):
        """Show interface to let user specify database location"""

        st.error("❌ Database file not found!")
        st.markdown(f"""
        **Looking for:** `{self.db_filename}`

        **Searched locations:**
        - Current directory: `{Path.cwd()}`
        - Parent directory: `{Path.cwd().parent}`

        **Please help locate your database file:**
        """)

        col1, col2 = st.columns(2)

        with col1:
            if st.button("🔍 Browse for Database", type="primary"):
                # This would open a file picker in a real implementation
                # For now, we'll use a text input
                pass

        with col2:
            if st.button("📁 Use Default Location"):
                # Reset to default search
                if 'db_path' in st.session_state:
                    del st.session_state.db_path
                st.rerun()

        # Manual path input
        st.markdown("**Or enter the full path manually:**")
        manual_path = st.text_input(
            "Database file path:",
            placeholder=f"e.g., C:/path/to/{self.db_filename}",
            key="manual_db_path"
        )

        if manual_path and st.button("✅ Use This Path"):
            if os.path.exists(manual_path):
                self.db_path = manual_path
                st.session_state.db_path = manual_path
                st.success(f"✅ Database found at: {manual_path}")
                st.rerun()
            else:
                st.error(f"❌ File not found: {manual_path}")

        # Stop execution if no database found
        st.stop()

    def get_connection(self):
        """Get database connection with error handling"""
        if not self.db_path:
            raise FileNotFoundError("Database path not resolved")

        try:
            return sqlite3.connect(self.db_path)
        except sqlite3.Error as e:
            st.error(f"❌ Database connection error: {e}")
            st.error(f"Database path: {self.db_path}")
            st.stop()

    def test_connection(self):
        """Test if database connection works and has required tables"""
        try:
            with self.get_connection() as conn:
                cursor = conn.cursor()

                # Check for required tables
                required_tables = [
                    'Tbl_Data_SinterInfo',
                    'Tbl_Users',
                    'Tbl_SampleType',
                    'Tbl_SinterCategory',
                    'Tbl_SubstrateMaterial'
                ]

                cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
                existing_tables = [row[0] for row in cursor.fetchall()]

                missing_tables = [table for table in required_tables if table not in existing_tables]

                if missing_tables:
                    st.warning(f"⚠️ Missing required tables: {', '.join(missing_tables)}")
                    return False

                return True

        except Exception as e:
            st.error(f"❌ Database test failed: {e}")
            return False

    def get_database_info(self):
        """Get information about the database"""
        if not self.db_path:
            return None

        try:
            with self.get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
                tables = [row[0] for row in cursor.fetchall()]

                return {
                    'path': self.db_path,
                    'filename': self.db_filename,
                    'tables': tables,
                    'table_count': len(tables)
                }
        except Exception as e:
            return {'error': str(e)}

# Global database configuration instance
db_config = DatabaseConfig()

def get_database_path():
    """Get the resolved database path"""
    return db_config.db_path

def get_database_connection():
    """Get database connection"""
    return db_config.get_connection()

def test_database():
    """Test database connection and structure"""
    return db_config.test_connection()

def get_database_info():
    """Get database information"""
    return db_config.get_database_info()