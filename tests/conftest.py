import os, subprocess, sys
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, ROOT)
os.chdir(ROOT)
if not os.path.exists("sample_exports/meta_ads.csv"):
    subprocess.run([sys.executable, "-m", "mpd.sample_data"], check=True)
