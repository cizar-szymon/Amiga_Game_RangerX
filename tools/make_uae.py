"""Zrób plik .uae dla WinUAE (Ranger X) na podstawie konfiguracji RoboCopa.
Woluminy: RANGER: = port/amiga/native/build (gra), RXROM: = private/rom (ROM, tylko odczyt)."""
from pathlib import Path

src = Path(r"C:/amiga-dev/winuae/RoboCop_A1200_OS32_net.uae")
dst = Path(r"C:/amiga-dev/winuae/RangerX_A1200_OS32_net.uae")
root = r"C:\Workprojects\AmigaGAMES\RangerX"

out = []
for line in src.read_text(encoding="utf-8", errors="replace").splitlines(keepends=True):
    if line.startswith("config_description="):
        line = "config_description=Ranger X - A1200 68060 OS3.2 RTG + AmiAgent\n"
    elif line.startswith("filesystem2=rw,ROBO:"):
        line = "filesystem2=rw,RANGER:RangerX:" + root + r"\port\amiga\native\build,-128" + "\n"
    elif line.startswith("filesystem2=ro,RROM:"):
        line = "filesystem2=ro,RXROM:RangerROM:" + root + r"\private\rom,-128" + "\n"
    elif line.startswith("uaehf1=") or line.startswith("uaehf2="):
        continue          # OpenDUNE z szablonu – niepotrzebne
    elif line.startswith("uaehf3="):
        line = line.replace("uaehf3=", "uaehf1=")
    out.append(line)
dst.write_text("".join(out), encoding="utf-8")
print("Napisano", dst)
for l in out:
    if "filesystem2" in l or "uaehf" in l or "config_description" in l:
        print(" ", l.rstrip())
