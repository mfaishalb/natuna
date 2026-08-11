import pandas as pd
import os
from database import get_connection
import sqlite3

def generate_and_save_reports(run_id: str, is_admin_decrypted: bool = False, decrypted_df: pd.DataFrame = None):
    """
    Generates CSV and Text reports for a given run_id and saves them in the 'reports' folder.
    Returns the file paths (csv_path, txt_path).
    If is_admin_decrypted is True, it uses the decrypted_df. Otherwise, fetches from DB.
    """
    reports_dir = "reports"
    os.makedirs(reports_dir, exist_ok=True)
    
    prefix = "real_" if is_admin_decrypted else "raw_"
    csv_path = os.path.join(reports_dir, f"{prefix}report_{run_id}.csv")
    txt_path = os.path.join(reports_dir, f"{prefix}report_{run_id}.txt")

    if is_admin_decrypted and decrypted_df is not None:
        df = decrypted_df
    else:
        conn = get_connection()
        df = pd.read_sql_query(f"SELECT * FROM vessel_data WHERE run_id = '{run_id}' ORDER BY timestamp ASC", conn)
        conn.close()

    if df.empty:
        return None, None

    # Save CSV
    df.to_csv(csv_path, index=False)
    
    # Save Text Report
    total_rows = len(df)
    if is_admin_decrypted:
        spoofed = len(df[df['Status'].str.contains('SPOOFING', na=False)])
    else:
        spoofed = len(df[df['spoofing_detected'] == 1])
        
    with open(txt_path, "w", encoding="utf-8") as f:
        f.write("=========================================\n")
        f.write("      NATUNA GPS SPOOFING REPORT\n")
        f.write("=========================================\n")
        f.write(f"Run ID       : {run_id}\n")
        f.write(f"Total Points : {total_rows}\n")
        f.write(f"Anomalies    : {spoofed}\n")
        f.write("=========================================\n")
        f.write("Detail summary:\n")
        if spoofed > 0:
            f.write("🚨 SPOOFING DETECTED in this run.\n")
        else:
            f.write("✅ No spoofing detected. Normal operation.\n")
        f.write("\nData preview:\n")
        f.write(df.head(10).to_string(index=False))
        
    return csv_path, txt_path
