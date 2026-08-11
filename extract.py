import json

with open(r"C:\Users\Muhammad Faishal\.gemini\antigravity\brain\3bae800b-f908-42a1-a599-5b8965d0242f\.system_generated\logs\transcript_full.jsonl", "r", encoding="utf-8") as f:
    lines = f.readlines()

for i, line in enumerate(lines):
    if "def run_live_animation" in line and "File Path:" in line:
        pass
    
    if "def run_live_animation" in line:
        # Let's find the content!
        data = json.loads(line)
        if "output" in data.get("content", "") or "output" in str(data):
            pass # this might be a tool response
            
# A better way: just search for the view_file tool response that shows run_live_animation.
import re
text = "".join(lines)
matches = re.finditer(r'def run_live_animation.*?(?=def |\Z)', text, re.DOTALL)
for m in matches:
    code = m.group(0)
    if "ph_map" in code:
        print("FOUND CODE:")
        print(code[:2000]) # print first 2000 chars
        break
