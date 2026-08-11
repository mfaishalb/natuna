import json

with open(r"C:\Users\Muhammad Faishal\.gemini\antigravity\brain\3bae800b-f908-42a1-a599-5b8965d0242f\.system_generated\logs\transcript_full.jsonl", "r", encoding="utf-8") as f:
    for line in f:
        try:
            data = json.loads(line)
            content = str(data)
            if "def run_live_animation" in content and "def metric(label, val):" in content:
                # find the string output inside
                if "output" in data.get("content", ""):
                    out = data["content"]
                else:
                    out = json.dumps(data, indent=2)
                
                with open(r"C:\Users\Muhammad Faishal\Desktop\PROJEK ICAL 2026\natuna\original_animation.txt", "w", encoding="utf-8") as outf:
                    outf.write(out)
                print("Wrote to original_animation.txt")
                break
        except Exception as e:
            pass
