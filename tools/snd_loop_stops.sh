#!/bin/sh
# Ranger X: które komendy przerywają zapętlone efekty w oryginalnym sterowniku Z80 (PC, US_KSEQ).
# Dla każdej pary (pętla L, komenda E): FF@0, L@30, E@200; rozpiętość sygnału co 30 klatek.
# Wynik: build/loopstops/<L>_<E>.txt (jedna linia liczb). Ocena: tools/snd_loop_stops.py.
#   sh tools/snd_loop_stops.sh "55 59 5C 79 7F" "41 45 46 ..."  [równolegle, domyślnie 14]
cd "$(dirname "$0")/../port/pc"
LOOPS=$1; CMDS=$2; P=${3:-14}
OUT=build/loopstops; mkdir -p "$OUT"
export OUT
for L in $LOOPS; do echo "$L _"; for E in $CMDS; do echo "$L $E"; done; done |
	xargs -P "$P" -L 1 sh -c 'L=$0; E=$1; [ "$E" = _ ] && E=; f="$OUT/${L}_${E:-none}.txt"; [ -s "$f" ] && exit 0;
	US_AUDIO=1 US_NTSC=1 US_SCRIPT_FILE=build/s2.txt US_KREC=build US_KREC_AT=3700 \
	US_KSEQ="FF.00@0,$L.40@30${E:+,$E.80@200}" US_KSEQ_WAV="$OUT/${L}_${E:-none}.wav" \
	./build/rangerx_pc.exe ../../private/rom/rangerx.md 4000 2>&1 | grep rozpi | awk "{print \$4}" | tr "\n" " " > "$f.tmp";
	mv "$f.tmp" "$f"; rm -f "$OUT/${L}_${E:-none}.wav"'
echo done
