# 🔬 Tailset Sintering Tally Application

A comprehensive Streamlit-based web application for managing and tracking sintering processes in manufacturing environments. This application provides a complete workflow management system for tailset sintering operations with real-time data visualization and reporting capabilities.

## 📋 Features

- **Multi-page Dashboard**: Comprehensive overview of sintering operations with interactive visualizations
- **Sample Management**: Complete lifecycle tracking from sample creation to final measurements
- **Database Integration**: SQLite-based data storage with robust connection management
- **Data Visualization**: Interactive charts and graphs for process monitoring and analysis
- **PDF Report Generation**: Automated traveler document creation
- **Real-time Filtering**: Dynamic data filtering by date ranges, sample types, and operators
- **User-friendly Interface**: Intuitive web-based interface built with Streamlit

## 🚀 Quick Start Guide

### ⚡ EASIEST METHOD (Windows PowerShell Users)
1. **Double-click `start_app.ps1`** or right-click and "Run with PowerShell"
2. The script will automatically install dependencies and start the application
3. Open your web browser and go to `http://localhost:8501`

### Alternative PowerShell Commands
If you prefer manual control, copy and paste these commands into PowerShell:

```powershell
# Install required packages
pip install -r requirements.txt

# Start the application
streamlit run app.py
```

### Prerequisites
- Python 3.12 or higher
- Windows PowerShell (or PowerShell 7)
- SQLite3 (included with Python)
- Internet connection for initial setup

### Manual Installation (if needed)

1. **Clone or download the project files** to your local machine

2. **Install required dependencies**:
   ```powershell
   pip install -r requirements.txt
   ```

3. **Ensure database file is present**:
   - Place your `All_Tables_FFROM_ACCESS_SQL.db` file in the project directory
   - The application will automatically detect and connect to the database

4. **Access the application**:
   - Open your web browser and navigate to `http://localhost:8501`
   - The application will load with the main dashboard

## 📁 Project Structure

```
tailset_tally_app/
├── app.py                          # Main Streamlit application entry point
├── database_config.py              # Database connection and configuration management
├── requirements.txt                # Python dependencies
├── All_Tables_FFROM_ACCESS_SQL.db  # SQLite database file
├── pages/                          # Application pages
│   ├── 0_Dashboard.py             # Main dashboard with data visualizations
│   ├── 1_Start_Sample.py          # Sample initiation workflow
│   ├── 2_Green_Compact.py         # Green compact processing
│   ├── 3_Sinter_Prep.py           # Sintering preparation
│   ├── 4_Substrate_Prep.py        # Substrate preparation
│   ├── 5_Traveler.py              # PDF report generation
│   ├── 6_Oven_Profile.py          # Oven profile management
│   └── 7_Final_Measurements.py    # Final measurement recording
└── README.md                      # This file
```

## 🛠 Database Setup

The application expects a SQLite database file named `All_Tables_FFROM_ACCESS_SQL.db` with the following required tables:

- `Tbl_Data_SinterInfo` - Main sintering data table
- `Tbl_Users` - User information
- `Tbl_SampleType` - Sample type definitions
- `Tbl_SinterCategory` - Sintering categories
- `Tbl_SubstrateMaterial` - Substrate material information

### Database Connection

The application includes intelligent database path resolution that will:
1. Check the current directory for the database file
2. Check the parent directory if not found
3. Allow manual path specification if needed
4. Provide clear error messages and guidance if the database cannot be located

## 📖 Usage Guide

### Navigation
- Use the sidebar to navigate between different sections
- Each page represents a different stage in the sintering workflow
- The dashboard provides an overview of all operations

### Data Entry
1. **Start Sample** (Page 1): Initialize new samples with basic information
2. **Green Compact** (Page 2): Record green compact processing data
3. **Sinter Prep** (Page 3): Document sintering preparation steps
4. **Substrate Prep** (Page 4): Manage substrate preparation
5. **Traveler** (Page 5): Generate PDF reports for process tracking
6. **Oven Profile** (Page 6): Manage oven temperature profiles
7. **Final Measurements** (Page 7): Record final measurement data

### Dashboard Features
- **Real-time Filtering**: Filter data by date range and sample type
- **Interactive Charts**: View sample distribution, operator contributions, and process trends
- **Data Export**: Export filtered data for external analysis
- **Visual Analytics**: Pie charts and bar graphs for quick insights

## 🔧 Configuration

### Database Configuration
The `database_config.py` file contains all database-related settings and can be modified to:
- Change database file locations
- Adjust connection parameters
- Customize error handling behavior

### Application Settings
Modify `app.py` to adjust:
- Page layout and styling
- Application title and metadata
- Sidebar behavior and navigation

## 🐛 Troubleshooting

### Common Issues

**Database Connection Errors**:
- Ensure the database file `All_Tables_FFROM_ACCESS_SQL.db` exists in the project directory
- Check file permissions and path accessibility
- Verify database file is not corrupted

**Import Errors**:
- Run `pip install -r requirements.txt` to install missing dependencies
- Ensure Python 3.12+ is installed and accessible
- Check for conflicting package versions

**Streamlit Display Issues**:
- Clear Streamlit cache: Delete `.streamlit/secrets.toml` if it exists
- Restart the application if experiencing display problems
- Check browser compatibility and console for JavaScript errors

### Getting Help
- Check the Streamlit documentation: https://docs.streamlit.io/
- Review application logs in the terminal for detailed error messages
- Ensure all dependencies are up to date with `pip install -r requirements.txt --upgrade`

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add some amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## 📄 License

This project is part of the manufacturing workflow system. Please refer to your organization's data handling and software usage policies.

## 🆘 Support

For technical support or questions about the sintering process:
- Contact the manufacturing engineering team
- Review the process documentation
- Check the database schema documentation

---

**Built with ❤️ using Streamlit, Python, and SQLite**