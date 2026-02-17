# Oura Ring Analytics: Subscription-Free Biometric Pipeline

## Project Overview
This project was developed to bypass the data visualization limitations of the Oura Ring "inactive membership" tier. As an engineer and inventor with a long-standing Product Management experience, I identified a gap between raw data availability and user insight. This Python-based pipeline automates the extraction, transformation, and visualization of biometric telemetry directly from Oura’s cloud exports.

## Key Features
- **Automated Ingestion**: One-click extraction of Oura `.zip` exports.
- **Data Normalization**: Handles regional CSV variations (semicolon/comma separators) and standardizes timezones for local alignment.
- **Advanced Metrics**: 
    - 7-day Moving Averages for Sleep and Readiness to filter daily "noise."
    - **Balance Gap Analysis**: Quantifies the delta between physical capacity (Readiness) and recovery (Sleep).
    - **Pearson Correlation Matrix**: Visualizes the relationship between activity levels and biological recovery.
- **European Localization**: Dates formatted as `DD Mon YY` for a more global visibility.

## Technical Architecture
The pipeline is built using the Python data science stack:
- **Pandas**: For complex data merging and rolling window calculations.
- **Matplotlib/Seaborn**: For generating high-resolution health dashboards.
- **Zipfile/Glob**: For automated file system management.



## Usage
1. Export your data from the Oura Cloud portal.
2. Place the Oura exported .zip file `data*.zip` into the root directory.
3. Execute `Run_Oura.bat` (Windows) or run `OuraRing.py`.
4. The system will generate a `Master_Biometric_Data.csv` for raw analysis and an `Oura_Health_Dashboard.png` for visual reporting.

## About the Author
**Jan P. Mahlstedt** is a **Product Management Expert** and **Industrial Engineer** with over 20 years of experience across Technology, Telecoms, and Finance in Germany, the UK, France, and the USA. 

A leader at the interface of **marketing and technology**, Jan is an inventor holding a **European Patent** for a breakthrough mobile email method that simplified connectivity for millions. He is also a **Certified European Financial Analyst (CEFA)**.


Driven by a passion for delivering **great customer experiences**, Jan is currently leveraging his background in customer-focused innovation and technical expertise to build AI-driven digital operations and data analytics solutions.
