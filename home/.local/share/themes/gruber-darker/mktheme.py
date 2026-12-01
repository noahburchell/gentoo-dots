#!/usr/bin/env python3
import colorsys
import os
import re
import subprocess
import sys

BASE = "#181818"
BG = "#282828"
FG = "#e4e4ef"
TEXT = "#e4e4ef"
ACCENT = "#565f73"
HOVER = "#484848"
ROW_HOVER = "#1e1e1e"
TEXT_SEL = "#484848"
LINK = "#96a6c8"
WARNING = "#cc8c3c"
ERROR = "#f43841"
SUCCESS = "#73c936"
SUCCESS_FILL = "#73c936"
DESTR = "#c73c3f"
SQUARE = "--round" not in sys.argv[1:]
LIB = "/usr/lib64/libgtk-3.so.0"
RES = "/org/gtk/libgtk/theme/Adwaita"
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "gtk-3.0")

def rgb(h):
	return tuple(int(h[i:i + 2], 16) for i in (1, 3, 5))

def hx(c):
	return "#%02x%02x%02x" % tuple(max(0, min(255, round(v))) for v in c)

def lum(h, delta):
	r, g, b = (v / 255 for v in rgb(h))
	hh, l, s = colorsys.rgb_to_hls(r, g, b)
	l = max(0.0, min(1.0, l + delta / 100))
	return hx(tuple(v * 255 for v in colorsys.hls_to_rgb(hh, l, s)))

def lighten(h, pct):
	return lum(h, pct)

def darken(h, pct):
	return lum(h, -pct)

def mix(a, b, w):
	return hx(tuple(x * w + y * (1 - w) for x, y in zip(rgb(a), rgb(b))))

BORDERS = darken(BG, 10)
BD_BORDERS = mix(BORDERS, BG, 0.8)
BASE_BD = lighten(BASE, 1)
INSENS_FG = mix(FG, BG, 0.5)

HEX = {
	"353535": BG,
	"2d2d2d": BASE,
	"eeeeec": FG,
	"f7f7f7": FG,
	"1b1b1b": BORDERS,
	"070707": darken(BG, 18),
	"202020": BD_BORDERS,
	"282828": mix(BORDERS, BG, 0.5),
	"323232": mix(BG, BASE, 0.6),
	"919190": INSENS_FG,
	"5b5b5b": lighten(BG, 15),
	"303030": BASE_BD,
	"d6d6d6": mix(TEXT, BASE_BD, 0.8),
	"313131": mix(BG, BASE, 0.5),
	"2e2e2e": mix(BD_BORDERS, BG, 0.35),
	"2a2a2a": darken(BG, 4),
	"1e1e1e": darken(BG, 9),
	"262626": darken(BG, 6),
	"373737": lighten(BG, 1),
	"2b2b2b": darken(BG, 3),
	"232323": darken(BG, 7),
	"8e8e8d": mix(FG, BASE, 0.5),
	"15539e": ACCENT,
	"1b6acb": lighten(ACCENT, 10),
	"1f76e1": lighten(ACCENT, 15),
	"1655a2": lighten(ACCENT, 1),
	"155099": darken(ACCENT, 1),
	"16447c": darken(ACCENT, 7),
	"103e75": darken(ACCENT, 8),
	"0f3b71": darken(ACCENT, 10),
	"092444": darken(ACCENT, 20),
	"030c17": darken(ACCENT, 30),
	"3584e4": LINK,
	"d0dae5": mix("#ffffff", ACCENT, 0.8),
	"cc0000": ERROR,
	"1a0000": darken(ERROR, 30),
	"f57900": WARNING,
	"26ab62": SUCCESS,
	"4e9a06": SUCCESS_FILL,
	"b2161d": DESTR,
	"ae151c": darken(DESTR, 1),
	"b7161d": lighten(DESTR, 1),
	"8a1116": darken(DESTR, 8),
	"851015": darken(DESTR, 10),
	"570b0e": darken(DESTR, 20),
	"f0d0d2": mix("#ffffff", DESTR, 0.8),
	"2f2f2f": mix(BG, BASE, 0.2),
	"424242": lighten(BG, 5),
	"404040": lighten(BG, 4),
	"a4a4a3": mix(FG, BG, 0.6),
	"c9c9c7": mix(FG, BG, 0.8),
	"3c3c3c": lighten(BG, 3),
	"444444": lighten(BG, 6),
	"3a3a3a": lighten(BG, 2),
	"4c4c4c": lighten(BG, 9),
	"3f3f3f": lighten(BG, 4),
	"545453": mix(FG, BG, 0.17),
	"6c6c6c": mix(FG, BG, 0.3),
	"bebebd": mix(FG, BG, 0.75),
	"c7c7c6": mix(FG, BASE, 0.8),
	"7e7e7d": mix(FG, BASE, 0.42),
	"878786": mix(FG, BASE, 0.47),
	"dbdbd9": mix(FG, BASE, 0.9),
	"747473": mix(FG, BG, 0.35),
	"636362": mix(FG, BG, 0.25),
	"5a5a59": lighten(BG, 15),
	"606060": mix(FG, BASE, 0.3),
	"a7a7a7": mix(FG, BASE, 0.65),
	"3181e3": lighten(ACCENT, 19),
	"1e74dd": lighten(ACCENT, 14),
	"185cb0": lighten(ACCENT, 4),
	"1961b9": lighten(ACCENT, 6),
	"2b62a6": lighten(ACCENT, 6),
	"194d8d": darken(ACCENT, 2),
}

RGBA = {
	(238, 238, 236): FG,
	(21, 83, 158): ACCENT,
	(53, 53, 53): BG,
	(45, 45, 45): BASE,
	(27, 27, 27): BORDERS,
	(32, 32, 32): BD_BORDERS,
	(145, 145, 144): INSENS_FG,
	(91, 91, 91): lighten(BG, 15),
	(91, 91, 90): lighten(BG, 15),
	(90, 90, 89): lighten(BG, 15),
	(53, 132, 228): LINK,
	(32, 91, 162): lighten(ACCENT, 5),
	(29, 88, 161): lighten(ACCENT, 5),
	(3, 12, 23): darken(ACCENT, 30),
	(15, 59, 113): darken(ACCENT, 10),
	(164, 164, 163): mix(FG, BG, 0.65),
	(141, 141, 141): mix(FG, BASE, 0.5),
	(178, 22, 29): DESTR,
	(204, 0, 0): ERROR,
}

FLAT = (
	("#1b1b1b linear-gradient(to top, #262626, #2b2b2b)", BASE),
	("#15539e linear-gradient(to top, #185cb0, #1961b9)", ACCENT),
	("linear-gradient(to top, #323232 2px, #353535)", "image(%s)" % BG),
	("linear-gradient(to top, #323232, #373737 1px)", "image(%s)" % HOVER),
	("linear-gradient(to top, #070707 25%, #1b1b1b 50%)", "image(%s)" % BORDERS),
	("linear-gradient(to top, #155099 2px, #15539e)", "image(%s)" % ACCENT),
	("linear-gradient(to top, #155099, #1655a2 1px)", "image(%s)" % lighten(ACCENT, 6)),
	("linear-gradient(to top, #ae151c 2px, #b2161d)", "image(%s)" % DESTR),
	("linear-gradient(to top, #ae151c, #b7161d 1px)", "image(%s)" % lighten(DESTR, 6)),
	("linear-gradient(to bottom, #3c3c3c 20%, #353535 90%)", "image(%s)" % BG),
	("linear-gradient(to bottom, #444444 20%, #3a3a3a 90%)", "image(%s)" % HOVER),
	("linear-gradient(to bottom, #424242 20%, #353535 90%)", "image(%s)" % BG),
	("linear-gradient(to bottom, #4c4c4c 10%, #3f3f3f 90%)", "image(%s)" % HOVER),
	("linear-gradient(to bottom, #1f76e1 20%, #1b6acb 90%)", "image(%s)" % lighten(ACCENT, 10)),
	("linear-gradient(to bottom, #3181e3 10%, #1e74dd 90%)", "image(%s)" % lighten(ACCENT, 15)),
	("linear-gradient(to bottom, #2d2d2d 20%, #262626 90%)", "image(%s)" % BG),
	("linear-gradient(to bottom, #353535 20%, #2b2b2b 90%)", "image(%s)" % HOVER),
)

BEVEL = (
	"inset 0 1px rgba(255, 255, 255, 0.02), 0 1px rgba(0, 0, 0, 0.1), 0 1px 2px rgba(0, 0, 0, 0.07)",
	"inset 0 1px rgba(255, 255, 255, 0.02), 0 1px 2px rgba(0, 0, 0, 0.07)",
	"inset 0 1px rgba(238, 238, 236, 0.07)",
	"inset 0 1px rgba(29, 88, 161, 0.535)",
	"inset 0 1px rgba(32, 91, 162, 0.442)",
)

KEEP_WHITE = (".osd", "suggested-action", "destructive-action", "app-notification", "touch-selection", "magnifier", "printdialog")

def flatten(line):
	held = []
	for src, dst in FLAT:
		if src in line:
			line = line.replace(src, "\0%d\0" % len(held))
			held.append(dst)

	for src in BEVEL:
		line = line.replace(", " + src, "").replace(": %s;" % src, ": none;")

	line = re.sub(r"(text-shadow|-gtk-icon-shadow): 0 -1px rgba\(0, 0, 0, [0-9.]+\);", r"\1: none;", line)
	return line, held

def sub_hex(m):
	return HEX.get(m.group(1).lower(), m.group(0))

def sub_rgba(m):
	c = RGBA.get(tuple(int(v) for v in m.groups()))
	if c is None:
		return m.group(0)

	return "rgba(%d, %d, %d," % rgb(c)

def squash(m):
	vals = m.group(2).split()
	for v in vals:
		if v == "0":
			continue

		if not v.endswith("px") or float(v[:-2]) > 10:
			return m.group(0)

	return "%s-radius: 0;" % m.group(1)

def convert(line):
	if "slider-horz-scale" in line or "slider-vert-scale" in line:
		return None

	line, held = flatten(line)
	sel = line.split("{", 1)[0]
	if not any(k in sel for k in KEEP_WHITE):
		line = re.sub(r"\bwhite\b", TEXT, line)

	line = re.sub(r"#([0-9a-fA-F]{6})\b", sub_hex, line)
	line = re.sub(r"rgba\((\d+), (\d+), (\d+),", sub_rgba, line)
	if SQUARE:
		line = re.sub(r"(border|outline)-radius: ([^;]+);", squash, line)

	for i, dst in enumerate(held):
		line = line.replace("\0%d\0" % i, dst)

	if line.startswith("@define-color text_view_bg "):
		return "@define-color text_view_bg %s;" % BASE

	return line

EXTRA = """
label selection, entry selection, spinbutton selection, textview text selection, textview text selection:focus, textview text:selected, textview text:selected:focus { background-color: %(sel)s; color: #ffffff; }
label:backdrop selection, entry:backdrop selection, textview text:backdrop selection, textview text:backdrop:selected { background-color: %(sel)s; color: #ffffff; }
treeview.view > treeview.view:hover:not(:selected):not(:backdrop), row.activatable:hover:not(:selected):not(:backdrop) { background-color: %(hover)s; }
row.activatable:selected:hover { background-color: %(accent)s; }
.sidebar { background-color: %(base)s; }
.sidebar:backdrop { background-color: %(base_bd)s; }
""" % {"sel": TEXT_SEL, "hover": ROW_HOVER, "accent": ACCENT, "base": BASE, "base_bd": BASE_BD}

def extract(name):
	data = subprocess.run(["gresource", "extract", LIB, RES + "/" + name], check=True, capture_output=True).stdout
	if name.endswith(".svg"):
		data = re.sub(rb"<!--.*?-->\n?", b"", data, flags=re.S)

	with open(os.path.join(OUT, name), "wb") as f:
		f.write(data)

def strip_comments(src):
	src = re.sub(r"/\*.*?\*/", "\x01", src, flags=re.S)
	for l in src.splitlines():
		if "\x01" in l and not l.strip("\x01 \t"):
			continue

		yield l.replace("\x01", "")

def main():
	os.makedirs(os.path.join(OUT, "assets"), exist_ok=True)
	src = subprocess.run(["gresource", "extract", LIB, RES + "/gtk-contained-dark.css"], check=True, capture_output=True, text=True).stdout
	lines = []
	for l in strip_comments(src):
		l = convert(l)
		if l is None or (l == "" and lines and lines[-1] == ""):
			continue

		lines.append(l)

	with open(os.path.join(OUT, "gtk.css"), "w") as f:
		f.write("\n".join(lines) + "\n" + EXTRA)

	with open(os.path.join(OUT, "gtk-dark.css"), "w") as f:
		f.write('@import url("gtk.css");\n')

	for a in ("check-symbolic", "dash-symbolic", "bullet-symbolic"):
		extract("assets/%s.svg" % a)
		extract("assets/%s.symbolic.png" % a)

	left = {}
	for l in lines:
		for m in re.finditer(r"#([0-9a-fA-F]{6})\b", l):
			left[m.group(1).lower()] = left.get(m.group(1).lower(), 0) + 1

	print("literals in output:", " ".join("%s:%d" % kv for kv in sorted(left.items(), key=lambda kv: -kv[1])))

main()
