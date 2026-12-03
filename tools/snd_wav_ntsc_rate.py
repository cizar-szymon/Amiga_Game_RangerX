"""Ranger X: nagłówek nagrań NTSC 52 781 -> 53 267 Hz (dane bez zmian; wspólna poprawka portów MD 3.12.2026)."""
import glob, struct, sys
src = sys.argv[1]
n = 0
for p in sorted(glob.glob(src + '/k??.wav')):
    with open(p, 'r+b') as f:
        h = bytearray(f.read(44))
        assert h[0:4] == b'RIFF' and h[12:16] == b'fmt ', p
        rate, = struct.unpack_from('<I', h, 24)
        if rate != 52781:
            continue
        struct.pack_into('<I', h, 24, 53267)
        struct.pack_into('<I', h, 28, 53267 * 4)
        f.seek(0); f.write(h); n += 1
print('poprawionych nagłówków:', n)
