# Sinter Database Streamlit App Blueprint

This document outlines the plan and progress for creating a Streamlit application for the Sinter Database.

## Checklist

### 1. Explore the Data
- [x] Analyze `SinterSQL.db` to understand the database schema and relationships between tables.
- [x] Examine `SQL_Data_SinterInfo_All.csv` to understand the data columns and content.
- [x] Review the screenshots in `screenshots of old UI` to understand the existing user interface and functionality.

### 2. Dashboard Design
- [x] Based on the data analysis, identify key metrics and trends to visualize on the dashboard.
- [x] Propose different plot types (e.g., line charts, bar charts, scatter plots) to represent the data effectively.
- [x] Design the layout of the dashboard for a clear and intuitive user experience.

### 3. App Development
- [x] Set up the Python environment with Streamlit and other necessary libraries.
- [x] Create a new Python file for the Streamlit app (e.g., `app.py`).
- [x] Implement the dashboard with interactive plots and filters.
- [x] Create a multi-page app structure for navigation.
- [x] Develop the data entry forms for generating travelers.
- [x] Connect the app to the `SinterSQL.db` database for data storage and retrieval. (Note: Currently using CSV as a temporary solution)
- [x] Add pages for "Green Compact", "Sinter Prep", and "Substrate Prep".
- [x] Implement traveler generation functionality.
- [x] Update data entry form to use dropdowns for operators.

### 4. Testing and Deployment
- [ ] Thoroughly test the app to ensure all features are working correctly.
- [ ] Deploy the app for users to access.

## Data Exploration Findings

### `SQL_Data_SinterInfo_All.csv`
The CSV file contains the following columns:
`SampleID`, `SampleType`, `SampleTypeAbbreviation`, `SampleTypeNumber`, `FabricationDate`, `PrimaryOperator`, `SecondaryOperator`, `Category`, `OvenMultipleSamples`, `DieSet`, `LastEditBy`, `DateLastEdited`, `Active`, `LatestEdit`, `Substrate`, `SinterName`, `IsWitness`, `HasWitness`, `WitnessNumber`, `Notes`.

This appears to be the main table for sample information.

### `SinterSQL.db`
- The database contains a single table named `SQL_Data_SinterInfo_All`.
- **Issue:** The table is missing column headers, with columns named `field1`, `field2`, etc. The app will use the CSV file for now.

### `screenshots of old UI`
Based on the filenames in the `screenshots of old UI` directory, the old UI likely had the following features:
- Tabs for different stages: "Green Compact", "Sinter Prep", "Substrate Prep".
- Forms for creating new samples with various options.
- A reporting feature to view sample reports and travelers.
- Options for die sets and oven profiles.

## Dashboard Design Plan

- **Sample Count by Type:** Bar chart showing the number of samples for each `SampleType`.
- **Samples Over Time:** Line chart showing the number of samples created over time (by `FabricationDate`).
- **Operator Contribution:** Bar chart showing the number of samples processed by each `PrimaryOperator`.
- **Die Set Usage:** Pie chart showing the distribution of `DieSet` usage.
- **Category Breakdown:** Bar chart showing the number of samples in each `Category`.
- **Substrate Usage:** Pie chart showing the distribution of `Substrate` types.