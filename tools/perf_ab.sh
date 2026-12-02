#!/bin/sh
# Ranger X: pomiar A/B renderera na Amidze (2.12.2026). Ten sam skrypt pada (rx_walk.txt), bez dźwięku,
# AUTOQUIT ticks; dla każdego wariantu opcji jeden przebieg, wynik z logu: render, blit, pominięte, wolne CPU.
# Użycie: sh tools/perf_ab.sh TICKS "wariant1" "wariant2" ...   (wariant "" = domyślny)
# Wymaga wziętej blokady (lock.py take amiga1 rangerx) i RangerXNative w Work:Games/RangerX-test.
cd "$(dirname "$0")/.."
TICKS=$1; shift
R="python tools/amiga_remote.py"
D=Work:Games/RangerX-test
OUT=${TMPDIR:-/tmp}/rx_perf
mkdir -p "$OUT"
n=0
for v in "$@"; do
	n=$((n+1))
	$R start "$D/RangerXNative $D/rangerx.md bootstart 20000000 2000000000 NODEAD TRACE=none CLUT AUTOSTART AUTOPAD=$D/rx_walk.txt AUTOQUIT=$TICKS LOG=RAM:perf.log $v" >/dev/null
	python -c "import time;time.sleep($TICKS / 60 + 25)"
	$R get RAM:perf.log "$OUT/perf$n.log" >/dev/null
	$R run "Delete RAM:perf.log QUIET" >/dev/null
	r=$(grep -a '^\[stats\] na klatk' "$OUT/perf$n.log" | sed 's/.*render \([0-9]*\) us.*blit \([0-9]*\) us.*/render \1 us, blit \2 us/')
	s=$(grep -a '^\[frameskip\]' "$OUT/perf$n.log" | sed 's/.*obrazu //')
	f=$(grep -a '^\[idle\] w grze' "$OUT/perf$n.log" | sed 's/.*wolne CPU \([0-9]*%\).*/\1/')
	echo "[$v] $r, pominiętych $s, wolne CPU $f"
done
