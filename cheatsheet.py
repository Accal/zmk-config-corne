#!/usr/bin/env python3
"""Render config/corne.keymap into cheatsheet.html (and cheatsheet.pdf via Chrome).

Usage: python3 cheatsheet.py [--pdf]
"""
import html, re, shutil, subprocess, sys
from pathlib import Path

ROOT = Path(__file__).parent
KEYMAP = (ROOT / "config/corne.keymap").read_text()

LABELS = {
    "TAB": "Tab", "LCTRL": "Ctrl", "LSHFT": "Shift", "RSHFT": "Shift", "LALT": "Alt",
    "LGUI": "Super", "SPACE": "Space", "BSPC": "Bksp", "RET": "Enter", "ESC": "Esc",
    "SEMI": ";", "SQT": "'", "COMMA": ",", "DOT": ".", "FSLH": "/", "BSLH": "\\",
    "HOME": "Home", "END": "End", "PG_UP": "PgUp", "PG_DN": "PgDn", "DEL": "Del",
    "LEFT": "<big>←</big>", "RIGHT": "<big>→</big>", "UP": "<big>↑</big>", "DOWN": "<big>↓</big>",
    "EXCL": "!", "AT": "@", "HASH": "#", "DLLR": "$", "PRCNT": "%", "CARET": "^",
    "AMPS": "&amp;", "STAR": "*", "LPAR": "(", "RPAR": ")", "GRAVE": "`", "TILDE": "~",
    "PIPE": "|", "LBKT": "[", "RBKT": "]", "LBRC": "{", "RBRC": "}", "MINUS": "-",
    "EQUAL": "=", "CAPS": "Caps", "PSCRN": "PrtSc",
    "C_PREV": "⏮", "C_PP": "⏯", "C_NEXT": "⏭", "C_VOL_DN": "Vol−", "C_VOL_UP": "Vol+",
    "C_MUTE": "Mute",
}
# What each printable key types with Shift held (shown small in the corner of the key)
SHIFTED = {";": ":", "'": '"', ",": "<", ".": ">", "/": "?", "\\": "|", "[": "{", "]": "}",
           "-": "_", "=": "+", "`": "~",
           "1": "!", "2": "@", "3": "#", "4": "$", "5": "%", "6": "^", "7": "&", "8": "*",
           "9": "(", "0": ")"}
LAYER_NAMES = {"NAV": "Nav", "SYM": "Sym"}
MODS = {"LGUI", "LALT", "LSHFT", "LCTRL", "RSHFT"}


def label(binding):
    """Return (text, css class) for one binding like '&kp LC(Z)'."""
    parts = binding.split()
    beh, args = parts[0], parts[1:]
    arg = " ".join(args)
    if beh == "&trans":
        return "", "trans"
    if beh == "&mo":
        return f"{LAYER_NAMES.get(arg, arg)}<small>hold</small>", "layer"
    if beh == "&bootloader":
        return "Boot", "sys"
    if beh == "&bt":
        if args[0] == "BT_SEL":
            return f"BT {args[1]}", "sys"
        return "BT clr", "sys"
    if beh == "&out":
        return {"OUT_USB": "USB", "OUT_BLE": "BLE"}[arg], "sys"
    if beh == "&sk":
        return f"{LABELS[arg]}<small>1-shot</small>", "mod"
    if beh == "&kp":
        m = re.fullmatch(r"LC\((\w+)\)", arg)
        if m:
            return f"^{m.group(1)}", "edit"
        if re.fullmatch(r"N\d", arg):
            return arg[1], ""
        if re.fullmatch(r"F\d+", arg):
            return arg, ""
        text = LABELS.get(arg, arg)
        return text, "mod" if arg in MODS else ""
    raise ValueError(f"no label for {binding!r}")  # fail loudly when keymap gains new behaviors


layers = []
for m in re.finditer(r'display-name = "(\w+)";\s*bindings = <(.*?)>;', KEYMAP, re.S):
    keys = ["&" + b.strip() for b in m.group(2).split("&")[1:]]
    assert len(keys) == 42, (m.group(1), len(keys))
    layers.append((m.group(1), [label(k) for k in keys]))
assert [n for n, _ in layers] == ["Base", "Nav", "Sym", "Fn"], layers

# Corne positions: 0-11 top, 12-23 home, 24-35 bottom, 36-41 thumbs (L outer..inner, R inner..outer)
THUMB_CLASS = {38: "space", 39: "bksp", 37: "layer", 40: "layer"}
HELD = {"Nav": {37}, "Sym": {40}, "Fn": {37, 40}}  # thumb keys you're holding to reach the layer
SUB = {
    "Base": "Always on. Combo: J+K = Esc",
    "Nav": "Hold left middle thumb. Left home row = held mods",
    "Sym": "Hold right middle thumb. Shift still works (Shift + - = _)",
    "Fn": "Hold BOTH middle thumbs",
}


def board(name, keys):
    def key(i):
        text, cls = keys[i]
        if name == "Base" and i in THUMB_CLASS:
            cls = THUMB_CLASS[i]
        if i in HELD.get(name, ()):
            text, cls = "held", "held"
        sh = SHIFTED.get(text)
        corner = f'<i class="sh">{html.escape(sh)}</i>' if sh else ""
        return f'<div class="key {cls}">{corner}{text}</div>'

    rows = []
    for r in range(3):
        left = "".join(key(r * 12 + c) for c in range(6))
        right = "".join(key(r * 12 + 6 + c) for c in range(6))
        rows.append(f'<div class="row"><div class="half">{left}</div><div class="half">{right}</div></div>')
    lt = "".join(key(i) for i in (36, 37, 38))
    rt = "".join(key(i) for i in (39, 40, 41))
    rows.append(f'<div class="row thumbs"><div class="half">{lt}</div><div class="half">{rt}</div></div>')
    return (f'<section class="layer"><h2>{name} <span>{html.escape(SUB[name])}</span></h2>'
            f'<div class="board">{"".join(rows)}</div></section>')


PLAN = """
<h1>Learning plan</h1>
<div class="cols">
<div>
<h3>Week 1 &mdash; letters and thumbs only</h3>
<ul>
<li>Practice only the Base layer: 15&ndash;20 min a day on <b>keybr.com</b> or <b>monkeytype.com</b>. Accuracy before speed.</li>
<li>Thumb discipline: <b>Space = left thumb stretched in</b>, <b>Backspace = right thumb stretched in</b>. Never reach for a pinky Backspace.</li>
<li>Ctrl sits where Caps Lock was. Shift is one-shot: tap it, then the next letter is capital (or hold it as usual).</li>
<li>Keep your old keyboard nearby for urgent work. Switch fully once you are around 60% of your old speed.</li>
</ul>
<h3>Week 2 &mdash; Nav layer</h3>
<ul>
<li>Hold left middle thumb: <b>H J K L = ← ↓ ↑ →</b> (vim order), Y U I O = Home PgDn PgUp End, P = Del.</li>
<li>Selection: keep holding Nav, add <b>Shift (D)</b> or <b>Ctrl (F)</b> with the left hand, arrow with the right. Ctrl+Shift+→ = select word.</li>
<li>Bottom row under Nav: undo, cut, copy, paste, redo.</li>
</ul>
</div>
<div>
<h3>Week 3 &mdash; Sym layer</h3>
<ul>
<li>Hold right middle thumb: top row is the number row 1&ndash;0, middle row is exactly the shifted numbers <b>! @ # $ % ^ &amp; * ( )</b> &mdash; same fingers as on a normal keyboard.</li>
<li>Bottom row: brackets mirror around the centre: <b>[ {</b> left, <b>} ]</b> right. Then <b>- = \\</b>; add Shift for <b>_ + |</b>.</li>
<li>Drill with code or prose with numbers (monkeytype &rarr; punctuation + numbers).</li>
</ul>
<h3>Fn layer (rare)</h3>
<ul>
<li>Hold <b>both</b> middle thumbs. F-keys on top, Bluetooth profiles on the right home row, media on the left bottom row, USB/BLE output switch.</li>
<li><b>Boot</b> (outer top corners) puts that half into flashing mode.</li>
</ul>
<h3>Stage 2 (optional, after ~1 month)</h3>
<ul>
<li>Home-row mods: A S D F / J K L ; act as Super Alt Shift Ctrl when held. Frees the outer columns, but needs timing tuning &mdash; only once Base feels automatic.</li>
</ul>
</div>
</div>
"""

CSS = """
@page { size: A4 landscape; margin: 9mm; }
* { box-sizing: border-box; margin: 0; padding: 0; }
body { font: 11px system-ui, sans-serif; color: #111; }
h1 { font-size: 17px; margin-bottom: 6px; }
.grid { display: grid; grid-template-columns: 1fr 1fr; gap: 22px 16px; }
.layer h2 { font-size: 13px; margin-bottom: 4px; }
.layer h2 span { font-weight: normal; font-size: 10px; color: #555; }
.board { display: flex; flex-direction: column; gap: 3px; }
.row { display: flex; justify-content: center; gap: 18px; }
.half { display: flex; gap: 3px; }
.thumbs .half:first-child { margin-left: 126px; } .thumbs .half:last-child { margin-right: 126px; }
.key { width: 39px; height: 50px; border: 1px solid #333; border-radius: 5px; display: flex;
       flex-direction: column; align-items: center; justify-content: center; font-weight: 600;
       font-size: 13px; text-align: center; line-height: 1.05; }
.key { position: relative; }\n.sh { position: absolute; top: 3px; right: 5px; font: 600 10px system-ui; color: #777; }\n.key small { font-size: 7px; font-weight: normal; }
.key big { font-size: 20px; }
.trans { border-color: #ccc; }
.mod { background: #e3ecf7; }
.edit { background: #eef6e6; }
.layer .key.layer { background: #ffe8b3; }
.held { background: #ffcf66; font-size: 9px; }
.space { background: #b9e4c9; }
.bksp { background: #f6c1c1; }
.sys { background: #e6e0f3; font-size: 9px; }
.legend { margin-top: 8px; font-size: 10px; color: #333; }
.legend b { padding: 0 5px; border-radius: 3px; border: 1px solid #333; }
.page2 { page-break-before: always; }
.cols { display: grid; grid-template-columns: 1fr 1fr; gap: 24px; }
h3 { font-size: 13px; margin: 10px 0 4px; }
ul { padding-left: 16px; } li { margin-bottom: 4px; line-height: 1.35; }
"""

page = f"""<!DOCTYPE html><html lang="en"><head><meta charset="utf-8">
<title>Corne cheat sheet</title><style>{CSS}</style></head><body>
<h1>Corne &mdash; general layout</h1>
<div class="grid">{"".join(board(n, k) for n, k in layers)}</div>
<p class="legend"><b style="background:#b9e4c9">Space</b> <b style="background:#f6c1c1">Bksp</b>
<b style="background:#ffe8b3">layer key</b> <b style="background:#e3ecf7">modifier</b>
<b style="background:#eef6e6">^X = Ctrl+X</b> <b style="background:#e6e0f3">system</b> &nbsp; Small grey character = what you get with Shift held. Blank = same as Base.</p>
<div class="page2">{PLAN}</div>
</body></html>"""

(ROOT / "cheatsheet.html").write_text(page)
print("wrote cheatsheet.html")

if "--pdf" in sys.argv:
    chrome = next(filter(None, map(shutil.which, ["google-chrome", "chromium", "chromium-browser"])))
    subprocess.run([chrome, "--headless", "--no-pdf-header-footer",
                    f"--print-to-pdf={ROOT / 'cheatsheet.pdf'}", (ROOT / "cheatsheet.html").as_uri()],
                   check=True, capture_output=True)
    print("wrote cheatsheet.pdf")
