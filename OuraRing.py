"""
Oura Health Analytics Suite
Author: Jan P. Mahlstedt
Description: A Python-based data pipeline to extract, process, and visualize 
biometric data from Oura Ring exports without a monthly subscription.
"""

import pandas as pd
import json
import glob
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
import seaborn as sns
import zipfile
import os
import sys
from datetime import datetime

# --- 1. DATA INGESTION & EXTRACTION ---
def extract_latest_export():
    """Identifies and extracts the most recent Oura zip export."""
    zip_files = glob.glob('data*.zip')
    if zip_files:
        latest_zip = max(zip_files, key=os.path.getctime)
        with zipfile.ZipFile(latest_zip, 'r') as zip_ref:
            zip_ref.extractall('oura_data')
        return True
    return False

def load_biometric_data(file_name, label):
    """Parses Oura CSVs and standardizes metrics."""
    path = glob.glob(f'oura_data/**/{file_name}', recursive=True)
    if not path: return pd.DataFrame()
    
    try:
        df = pd.read_csv(path[0], sep=None, engine='python')
    except Exception: return pd.DataFrame()

    df.columns = [c.strip().replace('"', '').replace("'", "") for c in df.columns]
    
    score_col = [c for c in df.columns if 'score' in c.lower()]
    if score_col:
        df = df.rename(columns={score_col[0]: f'score_{label}'})
    
    if 'day' in df.columns:
        df['day'] = pd.to_datetime(df['day']).dt.tz_localize(None)
    elif 'timestamp' in df.columns:
        df['timestamp'] = pd.to_datetime(df['timestamp']).dt.tz_localize(None)
        df['day'] = df['timestamp'].dt.normalize()
        
    return df

# --- 2. EXECUTION PIPELINE ---
def main():
    if not extract_latest_export():
        print("Data Source: Using existing local 'oura_data' directory.")

    df_sleep = load_biometric_data('dailysleep.csv', 'sleep')
    df_readiness = load_biometric_data('dailyreadiness.csv', 'readiness')
    df_activity = load_biometric_data('dailyactivity.csv', 'activity')
    df_hr_raw = load_biometric_data('heartrate.csv', 'hr')

    if df_sleep.empty or df_readiness.empty:
        print("Error: Required datasets missing.")
        sys.exit()

    # --- 3. DATA TRANSFORMATION ---
    master = pd.merge(df_sleep[['day', 'score_sleep']], 
                      df_readiness[['day', 'score_readiness']], on='day')
    master = pd.merge(master, df_activity[['day', 'score_activity']], on='day')

    if not df_hr_raw.empty:
        df_rhr = df_hr_raw.groupby('day')['bpm'].min().reset_index()
        df_rhr.columns = ['day', 'rhr']
        master = pd.merge(master, df_rhr, on='day', how='left')

    master = master.sort_values('day')
    master['sleep_ma'] = master['score_sleep'].rolling(window=7).mean()
    master['readiness_ma'] = master['score_readiness'].rolling(window=7).mean()
    master['balance_gap'] = master['score_readiness'] - master['score_sleep']

    # --- 4. EXPORT (Safety Check for File Locks) ---
    try:
        master.to_csv('Master_Biometric_Data.csv', index=False)
        print("Raw data exported to 'Master_Biometric_Data.csv'")
    except PermissionError:
        print("\n--- ERROR: EXPORT FAILED ---")
        print("The file 'Master_Biometric_Data.csv' is open in Excel.")
        print("Please close Excel and run the script again.")
        return

    # --- 5. VISUALIZATION ENGINE ---
    plt.style.use('seaborn-v0_8-darkgrid')
    fig, (ax1, ax2, ax3) = plt.subplots(3, 1, figsize=(14, 16), 
                                         gridspec_kw={'height_ratios': [4, 3, 2]})

    # --- Top Plot: Trend Analysis ---
    ax1.plot(master['day'], master['sleep_ma'], label='Sleep Trend (7d Avg)', color='#1f77b4', linewidth=3)
    ax1.plot(master['day'], master['readiness_ma'], label='Readiness Trend (7d Avg)', color='#2ca02c', linewidth=3)
    
    # European Date Formatting (17 Feb 26)
    ax1.xaxis.set_major_formatter(mdates.DateFormatter('%d %b %y'))
    plt.setp(ax1.get_xticklabels(), rotation=30, ha='right')
    
    # Padding added to title to prevent overlap with X-axis labels
    ax1.set_title("Oura Health Performance & Recovery Analytics", fontsize=18, pad=30)
    ax1.set_ylabel("Normalized Scores")
    ax1.legend()

    # --- Middle Plot: Correlation Heatmap ---
    corr = master[['score_sleep', 'score_readiness', 'score_activity']].corr()
    sns.heatmap(corr, annot=True, cmap='RdYlGn', vmin=0, vmax=1, ax=ax2)
    ax2.set_title("Correlation Analysis: Activity vs. Recovery", pad=15)

    # --- Bottom Plot: Recent Data Table ---
    recent = master.tail(7).copy()
    recent['day'] = recent['day'].dt.strftime('%d %b %y')
    table_data = recent[['day', 'score_sleep', 'score_readiness', 'score_activity', 'balance_gap']].values

    ax3.axis('off')
    ax3.table(cellText=table_data, 
              colLabels=['Date', 'Sleep', 'Readiness', 'Activity', 'Balance Gap'], 
              loc='center', cellLoc='center').scale(1, 1.8)

    plt.tight_layout()
    output_img = 'Oura_Health_Dashboard.png'
    plt.savefig(output_img)
    
    # Auto-open based on OS
    if sys.platform == "win32":
        os.startfile(output_img)
    
    print(f"Success. Dashboard saved as {output_img}")
    plt.show()

if __name__ == "__main__":
    main()