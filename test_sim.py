import sys
import pandas as pd
sys.path.append(r"C:\Users\Muhammad Faishal\Desktop\PROJEK ICAL 2026\natuna")
from data_loader import load_dataset
from detection_engine import analyze_vessel_data
from risk_engine import calculate_risk
from dashboard import build_live_map

def test():
    df = load_dataset(r"C:\Users\Muhammad Faishal\Desktop\PROJEK ICAL 2026\natuna\datasets\mixed_attack_spoofing.csv")
    history = []
    previous_data = None
    
    for idx, row in df.iterrows():
        try:
            row_dict = row.to_dict()
            analyzed = analyze_vessel_data(row_dict, previous_data)
            risk_score, risk_level, spoofing = calculate_risk(
                analyzed['speed_alert'], analyzed['course_alert'],
                analyzed['geofence_alert'], analyzed['border_alert']
            )
            analyzed['risk_score']       = risk_score
            analyzed['risk_level']       = risk_level
            analyzed['spoofing_detected'] = spoofing
            
            history.append(analyzed)
            
            # This is what st_folium calls!
            m = build_live_map(history, analyzed)
            print(f"Step {idx} success!")
            if idx > 2:
                break
                
        except Exception as e:
            print(f"FAILED AT STEP {idx}: {e}")
            import traceback
            traceback.print_exc()
            break

test()
