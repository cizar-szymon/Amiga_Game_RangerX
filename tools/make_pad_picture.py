"""CD32 pad picture (Ranger X, from Gunstar Heroes / AlienVsPredator_Jaguar) for the launcher's "CD32 pad..." button (MultiView on the Workbench).

Writes build/pad/RangerX_pad_<pl|en>.png and .iff (600x450, 256 colours, ILBM ByteRun1) from docs/pad/pad.html,
made with headless Chrome like the Crusader help pictures (ScummVM tools/make_help_images.py).
The page is laid out at 800x600 and drawn at SCALE (0.75, user 16.12.2026: smaller picture, the MultiView
window fits a 640x480 Workbench); Chrome draws it at that scale, so the text stays sharp.
    python tools/make_pad_picture.py
"""
import os, struct, subprocess, sys
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "build", "pad")
os.makedirs(OUT, exist_ok=True)
SCALE = 0.75
W, H = int(800 * SCALE), int(600 * SCALE)
CHROME = next(b for b in [r"C:\Program Files\Google\Chrome\Application\chrome.exe",
                          r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
                          r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"] if os.path.exists(b))

TXT = {
"pl": dict(LANG="pl", T_TITLE="PAD CD32", T_SUB="Domyślny układ – każdy przycisk można zmienić w oknie ustawień",
    T_L="nieużywany", T_R="nieużywany", T_DPAD="Krzyżak – ruch", T_DPAD2="lot: góra",
    T_PLAY="Start", T_PLAY2="start gry, wybór, dalej", T_PLAY3="",
    T_YELLOW="Żółty – pauza", T_YELLOW2="drugi raz: dalej",
    T_BLUE="Niebieski – strzał w prawo", T_BLUE2="",
    T_RED="Czerwony – strzał w lewo", T_GREEN="Zielony – broń specjalna", T_GREEN2="",
    T_GBOX="W GRZE", T_G0="Start (start gry, wybór, dalej)", K_YELLOW="żółty", T_G1="pauza (drugi raz: dalej)",
    K_P2="Spacja", T_G2="poza grą: Start", T_G3="pytanie, drugie Esc: logo / koniec gry", T_G4="zgłoszenie błędu",
    T_KBBOX="KLAWIATURA USB", K_ARROWS="strzałki", T_K0="ruch", T_K1="strzał w lewo · w prawo · broń",
    K_SPACE="Spacja", T_K2="poza grą: Start", T_K3="Start", T_K4="pauza",
    T_FOOT="Pad w porcie joysticka (port do zmiany w oknie ustawień). Strzał w lewo / w prawo obraca robota w tę stronę."),
"en": dict(LANG="en", T_TITLE="CD32 PAD", T_SUB="Default layout – every button can be changed in the settings window",
    T_L="not used", T_R="not used", T_DPAD="D-pad – move", T_DPAD2="fly: up",
    T_PLAY="Start", T_PLAY2="start, choose, go on", T_PLAY3="",
    T_YELLOW="Yellow – pause", T_YELLOW2="again: go on",
    T_BLUE="Blue – shoot right", T_BLUE2="",
    T_RED="Red – shoot left", T_GREEN="Green – special weapon", T_GREEN2="",
    T_GBOX="IN THE GAME", T_G0="Start (start, choose, go on)", K_YELLOW="yellow", T_G1="pause (again: go on)",
    K_P2="Space", T_G2="outside the game: Start", T_G3="question, a second Esc: logo / quit", T_G4="bug report",
    T_KBBOX="USB KEYBOARD", K_ARROWS="arrows", T_K0="move", T_K1="shoot left · right · weapon",
    K_SPACE="Space", T_K2="outside the game: Start", T_K3="Start", T_K4="pause",
    T_FOOT="Pad in the joystick port (the port can be changed in the settings window). Shooting left / right turns the robot that way."),
}


def byterun1(row):
    out = bytearray(); i = 0; n = len(row)
    while i < n:
        j = i
        while j + 1 < n and row[j + 1] == row[i] and j - i < 127: j += 1
        if j > i:
            out += bytes([(257 - (j - i + 1)) & 0xFF, row[i]]); i = j + 1; continue
        j = i
        while j < n and j - i < 128 and not (j + 1 < n and row[j + 1] == row[j]): j += 1
        if j == i: j = i + 1
        out += bytes([j - i - 1]) + bytes(row[i:j]); i = j
    return bytes(out)


def write_ilbm(img, path):
    w, h = img.size
    pal = img.getpalette()[:768]
    pal += [0] * (768 - len(pal))
    px = img.tobytes()
    rb = ((w + 15) // 16) * 2
    body = bytearray()
    for y in range(h):
        row = px[y * w:(y + 1) * w]
        for p in range(8):
            bits = bytearray(rb)
            for x in range(w):
                if row[x] >> p & 1: bits[x >> 3] |= 0x80 >> (x & 7)
            body += byterun1(bits)
    def chunk(t, d):
        return t + struct.pack(">I", len(d)) + d + (b"\0" if len(d) & 1 else b"")
    bmhd = struct.pack(">HHhhBBBBHBBhh", w, h, 0, 0, 8, 0, 1, 0, 0, 1, 1, w, h)
    form = b"ILBM" + chunk(b"BMHD", bmhd) + chunk(b"CMAP", bytes(pal)) + chunk(b"BODY", bytes(body))
    open(path, "wb").write(b"FORM" + struct.pack(">I", len(form)) + form)


def main():
    tpl = open(os.path.join(ROOT, "docs", "pad", "pad.html"), encoding="utf-8").read()
    for lang, t in TXT.items():
        html = tpl
        for k, v in t.items(): html = html.replace("{{" + k + "}}", v)
        hp = os.path.join(OUT, "pad_%s.html" % lang)
        open(hp, "w", encoding="utf-8").write(html)
        png = os.path.join(OUT, "RangerX_pad_%s.png" % lang)
        subprocess.run([CHROME, "--headless=new", "--disable-gpu", "--hide-scrollbars", "--force-device-scale-factor=%g" % SCALE,
                        "--window-size=%d,%d" % (800, 600), "--screenshot=" + png, "file:///" + hp.replace("\\", "/")],
                       check=True, capture_output=True)
        im = Image.open(png).convert("RGB").crop((0, 0, W, H))
        q = im.quantize(colors=256, method=Image.Quantize.FASTOCTREE, dither=Image.Dither.NONE)
        q.save(os.path.join(OUT, "RangerX_pad_%s_256.png" % lang))
        write_ilbm(q, os.path.join(OUT, "RangerX_pad_%s.iff" % lang))
        print(lang, os.path.getsize(os.path.join(OUT, "RangerX_pad_%s.iff" % lang)), "bytes")


if __name__ == "__main__":
    main()
