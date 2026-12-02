"""Render the profile README images from profile.html with headless Chrome at 2x.

The stats card is drawn with rounded corners on a transparent ground, the dividers on a transparent ground, so all
of them read on GitHub's light and dark themes. Each output is checked: it must exist, have the expected pixel size,
and (for the transparent ones) actually carry transparent pixels; an empty or opaque result fails loudly.
"""
import os
import subprocess
import sys
import urllib.parse

from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__)).replace("\\", "/")
OUT = os.path.join(os.path.dirname(HERE), "assets").replace("\\", "/")
CHROME = "C:/Program Files/Google/Chrome/Application/chrome.exe"
SCALE = 2

JOBS = [
    ("banner.png", {"frame": "banner"}, 1280, 420, False),
    ("stats.png", {"frame": "stats"}, 1280, 210, True),
    ("divider_tools.png", {"frame": "divider", "n": "01", "t": "Tools"}, 1280, 96, True),
    ("divider_claude.png", {"frame": "divider", "n": "02", "t": "Built with Claude Code"}, 1280, 96, True),
    ("divider_mods.png", {"frame": "divider", "n": "03", "t": "Game mods"}, 1280, 96, True),
    ("divider_links.png", {"frame": "divider", "n": "04", "t": "Find me"}, 1280, 96, True),
]

os.makedirs(OUT, exist_ok=True)
bad = 0
for name, q, w, h, transparent in JOBS:
    dst = "%s/%s" % (OUT, name)
    if os.path.exists(dst):
        os.remove(dst)
    url = "file:///%s/profile.html?%s" % (HERE, urllib.parse.urlencode(q))
    subprocess.run([CHROME, "--headless=new", "--disable-gpu", "--hide-scrollbars", "--default-background-color=00000000",
                    "--force-device-scale-factor=%d" % SCALE, "--window-size=%d,%d" % (w, h),
                    "--virtual-time-budget=20000", "--allow-file-access-from-files",
                    "--user-data-dir=%s/chrome-profile" % HERE, "--screenshot=%s" % dst, url],
                   capture_output=True, text=True, timeout=180)
    if not os.path.isfile(dst):
        print("FAIL %s: no output" % name); bad += 1; continue
    im = Image.open(dst).convert("RGBA")
    alpha = im.getchannel("A")
    clear = sum(1 for a in alpha.getdata() if a == 0)
    ok = im.size == (w * SCALE, h * SCALE) and (clear > 0) == transparent and im.getbbox() is not None
    print("%s %s %s transparent_px=%d" % ("ok  " if ok else "FAIL", name, im.size, clear))
    bad += not ok
sys.exit(1 if bad else 0)
