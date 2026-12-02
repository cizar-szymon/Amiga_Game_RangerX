/* game/rx_game.h – adresy i wzorce zależne od Ranger X (USA), SHA-1 2611c818…
 *
 * Wiedza o kodzie gry (bez bajtów ROM-u poza krótkimi wzorcami do sprawdzenia przed łatką).
 * Ustalenia: docs/PORTING.md („Ustalenia z ROM-u”). Wspólne dla PC i Amigi.
 */
#ifndef RX_GAME_H
#define RX_GAME_H

/* Wektor resetu (PC z $4) = $20A, SSP = $FFFE00. Wyjątki → $200 (pętla bez końca). */
#define RX_RESET_PC    0x0000020AUL
#define RX_EXC_LOOP    0x00000200UL

/* Suma kontrolna ROM-u: $334–$34A sumuje słowa od $200, $34E lea $18E.w,a0 ;
   $352 cmp.w (a0),d1 ; $354 bne.w $41C (zła suma). Łatka w kopii ROM-u: bne.w → 2 × nop. */
#define RX_CHK_SITE    0x000354UL
#define RX_CHK_PAT     { 0x66, 0x00, 0x00, 0xC6 }

/* VBlank (wektor $78) = $FAE: liczniki $FFC258 (+1), $FFC252 (−1); gdy $FFC254 ≠ 0:
   zadanie z tablicy $FDC + ($C254 & $3C) (4 → $93C: DMA palety z $FFC150 do CRAM i $43A),
   potem $C254 = 0. HBlank (wektor $70) = $FDE = RTE. */
#define RX_VBLANK      0x00000FAEUL

/* Czekanie na klatkę: $B532 move.l d1,-(a7) ; $B534 move.w #$2500,sr ;
   $B538: pętla `czekaj, aż status VDP bit 3 (VBlank) = 0, potem aż = 1`, dbra d0 – razem
   d0.w + 1 VBlanków ; $B554 move.l (a7)+,d1 ; rts. Woła ją ok. 20 miejsc.
   Łatka: 28 B od $B538 → jsr HAL (d0 = liczba − 1) + nop-y. */
#define RX_WAIT_SITE   0x00B538UL
#define RX_WAIT_LEN    28
#define RX_WAIT_PAT    { 0x32, 0x39, 0x00, 0xC0, 0x00, 0x04, 0x08, 0x01, 0x00, 0x03, 0x66, 0xF4 }

/* Druga procedura czekania (intro 3D, $60506): move.l d1,-(a7) ; $60508 ta sama pętla na
   bicie VBlank, ale raz (bez dbra) ; $60520 move.l (a7)+,d1 ; rts. Łatka: 24 B od $60508. */
#define RX_WAIT2_SITE  0x060508UL
#define RX_WAIT2_LEN   24

/* Czekanie na linię wiązki (licznik HV) – wszystkie to czekanie na początek VBlanku:
   4 × `move.w $C00008,d0 ; andi.w #$FF00,d0 ; cmpi.w #$E000,d0 ; bne.b *` (16 B) w procedurach
   zmiany palety ($9E1A, $9E58, $9E9C, $9EDE), $D638 `move.w $C00008,d0 ; lsr.w #8,d0 ;
   cmpi.w #$E8,d0 ; blt.b *` (14 B). Łatka: jsr HAL (1 VBlank) + nop-y. */
#define RX_HV1_SITES   { 0x009E1AUL, 0x009E58UL, 0x009E9CUL, 0x009EDEUL }
#define RX_HV1_LEN     16
/* wzorzec bez końcowego bne.b * (14 z 16 B): 16 B ciągu z ROM-u w programie zatrzymałoby
   kontrolę wydania (find_rom_bytes.py, okno 16 B) */
#define RX_HV1_PAT     { 0x30, 0x39, 0x00, 0xC0, 0x00, 0x08, 0x02, 0x40, 0xFF, 0x00, 0x0C, 0x40, 0xE0, 0x00 }
#define RX_HV2_SITE    0x00D638UL
#define RX_HV2_LEN     14
#define RX_HV2_PAT     { 0x30, 0x39, 0x00, 0xC0, 0x00, 0x08, 0xE0, 0x48, 0x0C, 0x40, 0x00, 0xE8, 0x6D, 0xF2 }

/* Kod w RAM-ie (2.12.2026): procedura skalowania $66E00 składa w $FF7800 pętlę
   (move.b (a0)+,d0 / lsl.b / or.b / move.b d0,(a1)+ …), zamyka ją `move.w #$4E75,(a2)` w $66E8E
   i woła 128 razy (jsr $FF7800 z $66EAE). Ekran „EX-CP INITIALIZE” po Starcie na tytule.
   Na 68060 RAM gry jest copyback: kod zostaje w cache danych, cache instrukcji czyta stare
   bajty – restart Amigi 1 (WinUAE bez emulacji cache tego nie pokazuje). Łatka: 6 B od $66E8E
   (`move.w #$4E75,(a2)` + `move.w d0,d2`) → jsr HAL: te dwie instrukcje + CacheClearU. */
#define RX_CODEGEN_SITE 0x066E8EUL
#define RX_CODEGEN_LEN  6
#define RX_CODEGEN_PAT  { 0x34, 0xBC, 0x4E, 0x75, 0x34, 0x00 }

/* Rejestr wersji: $3C0 → $FFC14D, $3D4 wymaga (v & $C0) == $80 (zagraniczna NTSC). */

/* Rozgrywka trwa – po miejscu czekania na klatkę (adres powrotu z jsr $B532, PC US_CALLERS,
   9000 klatek): rozgrywka (także CONTINUE i GAME OVER na tle poziomu) $A20E (d0 = 1: 2 VBlanki,
   logika 30 kl./s), pauza $5C74 / $5C9E / $5D7E / $5D90; tytuł i menu $1756 / $178C / $180A /
   $15C8 / $21D2 / $1440; intro bez $B532 (czeka przez $60506). Zmienna RAM-u (find_state_byte)
   nie dała czystego kandydata. */
/* Układ przycisków z OPTIONS > CONTROL (0 TYPE A, 1 B, 2 C); trwa w rozgrywce (PC 2.12.2026) */
#define RX_CTRL_TYPE   0x00FFFE07UL
#define RX_RET_GAME    0x0000A20EUL
#define RX_RET_PAUSE   { 0x00005C74UL, 0x00005C9EUL, 0x00005D7EUL, 0x00005D90UL }
/* adres powrotu z czekania na linię $E8 ($D638): tylko pętla rozgrywki */
#define RX_RET_HV2     0x0000D63EUL

#endif
