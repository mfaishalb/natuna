import difflib

with open(r"C:\Users\Muhammad Faishal\Desktop\PROJEK ICAL 2026\natuna\original_animation.txt", "r", encoding="utf-8") as f1:
    lines1 = f1.readlines()

with open(r"C:\Users\Muhammad Faishal\Desktop\PROJEK ICAL 2026\natuna\app.py", "r", encoding="utf-8") as f2:
    text2 = f2.read()

import re
m = re.search(r'def run_live_animation.*?(?=def |\Z)', text2, re.DOTALL)
lines2 = m.group(0).splitlines(True) if m else []

diff = list(difflib.unified_diff(lines1, lines2, fromfile='original', tofile='current'))
for line in diff:
    print(line, end="")
