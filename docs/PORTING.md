# Ranger X – port na Amigę 68060 (sposób C)

Dziennik portu: stan, decyzje, ustalenia z ROM-u, pomiary. Ogólny plan: `AmigaGAMES\PORTING_PLAN.md`,
wiedza o Mega Drive: `AmigaGAMES\MegaDrive_PORTING.md`, zasady projektu: `CLAUDE.md`.
Kod skopiowany z Contry (`md/`, `port/pc/`, `port/amiga/`, `tools/`, stan roboczy Contry 1.12.2026);
`port/amiga/` jest jeszcze w stanie Contry (do dopasowania).

## Stan prac

| Krok | Stan |
|---|---|
| 0.1 ROM w `private/rom/`, repo (`git init`, ROM poza gitem, `find_rom_bytes.py --git`: 0 plików) | ✅ 1.12.2026 |
| 0.1a Zmiana na ROM USA (NTSC 60 Hz) – decyzja D1 | ✅ 1.12.2026 |
| 0.2 Wersja PC: ROM USA w Musashi jako konsola NTSC – intro, tytuł, poziom 1, game over | ✅ (9000 klatek, skrypt Start + marsz + ogień) |
| 0.3 Czekanie na klatkę (`$B532`, `$60506`), VBlank `$FAE` (bajt zadań `$FFC254`) | ✅ 2.12.2026 (niżej) |
| 0.4 Licznik HV – 2 miejsca, oba to czekanie na linię w VBlanku (niżej) | ✅ |
| 0.5 Tryby VDP | ✅ 2.12.2026: H32 intro / H40 gra, przewijanie co linię / 8 linii, R1 w trakcie klatki = tylko DMA (niżej) |
| 0.6 Skan wykonanego kodu: A7, uprzywilejowane, `TAS`, `MOVEP`, suma ROM-u, kod w RAM-ie | ✅ 2.12.2026: bez zapisów A7 / `TAS` / `MOVEP` / `STOP`; suma ROM-u liczona (`$354`); **kod w RAM-ie `$FF7800`** (niżej) |
| 0.7 Pad 6-przyciskowy, przyciski | ✅ 2.12.2026: gra czyta 3 przyciski (`$588`); 6 przycisków tylko intro (niżej, „Pad”) |
| 0.8 Dźwięk: skrzynka Z80 `$1FFF`, tablice muzyki i efektów | ✅ 2.12.2026 (niżej, „Dźwięk”) |
| 0.9 Rozpoznanie „trwa rozgrywka” | ✅ 2.12.2026: po miejscu czekania (niżej) |
| 0.10 Pozostałe decyzje użytkownika | ⏳ |
| 3.1 Wersja natywna Amigi: łatki, H32, obraz | ✅ 2.12.2026, WinUAE i Amiga 1 (niżej) |
| 3.2 Okno startowe (`RangerX`), sterowanie | ✅ WinUAE i Amiga 1 2.12.2026: okno, „Graj” (`ENV:RangerXAutoPlay`) → gra, okno się zamyka; drugi cykl okno+gra+Esc: pamięć Chip/Fast różnica 0 (pierwszy: biblioteki wczytane raz) |
| 3.3 Dźwięk na Amidze | ✅ WinUAE i Amiga 1 2.12.2026 (niżej, „Dźwięk”), odsłuch użytkownika ⏳ |
| 5.1 Paczka wydania 0.01 (bez publikacji) | ✅ 2.12.2026, sprawdzona na Amidze 1 (niżej) |

## ROM

| Pole | USA (używany) | Europa (porównania) |
|---|---|---|
| Plik | `private/rom/rangerx.md` | `private/rom/rangerx_eu.md` |
| Nagłówek | `SEGA GENESIS`, region `U` | `SEGA MEGA DRIVE`, region `E` |
| Wspólne | `(C)SEGA 1993.JUN`, `RANGER-X` / `EX-RANZA`, `GM MK-1076 -00`, 1 MB, I/O `J6`, bez SRAM | |
| Suma w nagłówku | `$DD55` = obliczona | `$8C8B` = obliczona |
| CRC32 | `55915915` | `B8C04804` |
| SHA-1 | `2611c818ecb53edc7d561fce1a349acad6abff4a` | `53908ee1c47f0d9d49e81fc295379552e2198948` |

Kod obu wersji jest różny (ok. 420 tys. różnych bajtów, adresy przesunięte) – wszystko ustalamy na USA.
Wektory te same: SSP `$FFFE00`, PC `$20A`, VBlank `$FAE`, HBlank `$FDE` (`RTE`), wyjątki `$200`.

## Ustalenia z ROM-u (USA)

### Region
- `$3C0`: `$A10001` → `$FFC14D`; `$3D4`: `(v & $C0) == $80`, inaczej `bne $1264` (blokada). USA wymaga
  konsoli zagranicznej NTSC (`$A0` z `md.c`), EU – zagranicznej PAL (`$C0`). `$84A`: bit 7 (zagranica) –
  wybór czegoś w VDP/`$C630` (do sprawdzenia).

### Licznik HV (PC, 9000 klatek, `[hv]` w `md.c`)
- `$9E9C` (75 846 odczytów): `move.w $C00008,d0 / andi #$FF00 / cmpi #$E000 / bne` – czekanie na linię `$E0`
  w pętli 32 kroków (`$9E78`, bufory `$FFE552`/`$FFE5D2`, najpewniej rozjaśnianie / ściemnianie palety).
- `$D638` (1 705): czekanie aż linia ≥ `$E8`, potem zapis do VDP.
- **Oba to czekanie na VBlank, nie efekty w trakcie klatki** – na Amidze łatka czekania (jak pętle klatki),
  model linii nie jest potrzebny z ich powodu.

### Tryby VDP (PC, 9000 klatek)
- R0 `$04` (HBlank wyłączony), R12 `$81` (H40) w grze; intro w **H32** (3706 klatek).
- R11: `$03` (przewijanie poziome co linię, 152 klatki), `$02` (**co 8 linii**, 4960 klatek – rozgrywka).
- Bez okna (R17/R18 = 0), bez zmian CRAM w trakcie klatki. Cień / podświetlenie: **w poziomie 1 nie ma, ale
  poziomy 2, 3 i 5 go używają** (niżej, „Droga wzorcowa – wszystkie etapy”).
- **R1 zmieniany w trakcie klatki w 353 klatkach** – wyjaśnione (PC `US_R1DIAG=1`, 2.12.2026): w rozgrywce tylko
  **bit 4 (DMA włączone)**, `$64`↔`$74` w liniach 4–30 – gra kończy przesyłanie DMA tuż po początku obrazu. Obraz
  nie jest wyłączany (bit 6 stały), więc bez znaczenia dla renderu. Bit 6 zmienia się tylko w klatkach startu (75–93,
  3717: włączanie ekranu). Model linii dla R1 niepotrzebny.

### Droga wzorcowa – wszystkie etapy (PC, 2.12.2026)

Pytanie koordynatora (Contra 0.04: przewijanie pionowe co 2 kolumny przy pierwszym bossie, cała klatka drogą
wzorcową, ok. 5 kl./s): które tryby VDP Ranger X wysyłają klatkę drogą wzorcową (`lines_slow`).

Narzędzia (PC): `md_lines_slow_reason()` (`md/vdp_lines.inc`, te same warunki co `md_render_frame_lines`, bez
rysowania; bity `MD_SLOW_*` w `md.h`), w `US_VDPSTATS=1` odcinki `[slow] od klatki …` i podsumowanie na etap
(`$FFCC74`); `US_RX_STAGE=n` ustawia etap przy `$329E` (indeks tablicy `$22C0`; poziom trudności z `$FFF080`,
domyślnie 1: etapy 15–28). Przebieg: `US_NTSC=1`, 9000 klatek na etap, skrypt `walk.txt` bez Startu po 608.
klatce (inaczej pauza), zrzuty co 300 klatek – każdy etap od wejścia do game over.

| Etap `$FFCC74` | Co to | Klatek wzorcowych (Amiga) | Powód |
|---|---|---|---|
| 15 | poziom 1 | 2 | obraz wyłączony |
| 16 | boss 1 | 49 | obraz wyłączony (przejścia) |
| **17** | **poziom 2** | **3404 z 8383** | **cień / podświetlenie (R12 = `$89`)** od 1697. klatki (po wstępie 3D) do game over |
| 18 | boss 2 | ok. 50 | obraz wyłączony |
| **19** | **poziom 3** | **3106** | **cień / podświetlenie** (R11 = `$03`, R12 = `$89`) od 2103. klatki do game over |
| 20 | boss 3 | ok. 40 | obraz wyłączony |
| 21 | poziom 4 | 1 | – |
| 22 | boss 4 | ok. 50 | obraz wyłączony |
| **23** | **poziom 5** | **6758** | **cień / podświetlenie** (R12 = `$89`) od 2243. klatki do końca przebiegu |
| 24 | boss 5 | ok. 50 | obraz wyłączony |
| 25 | poziom 6 | 1 | – |
| 26 | boss 6 | ok. 40 | obraz wyłączony |
| 27 | etap końcowy | ok. 100 | obraz wyłączony |
| 28 | zakończenie (napisy) | 1 | – |

- **Przewijania pionowego co 2 kolumny (R11 bit 2) Ranger X nie używa** w żadnym etapie; okna w kolumnach ani H32
  z oknem też nie. Bossowie idą szybką drogą.
- **Cień / podświetlenie (R12 bit 3) w poziomach 2, 3 i 5 przez całą rozgrywkę** – szybki renderer go nie ma, więc
  każda klatka tych poziomów idzie drogą wzorcową (na Amidze jak Contra przy bossie: kilka kl./s – nie mierzone).
  Droga wzorcowa w indeksach i tak gubi cień (`out & 63`), operator-sprite'y `$3E/$3F` dają kolor spod spodu.
- Obraz wyłączony (R1 bit 6 = 0): ok. 40–150 klatek na etap przy przejściach – bez znaczenia.
- Na PC dochodzą klatki z R1 zmienianym w trakcie klatki (bit DMA, `MD_SLOW_LINES`); Amiga bierze stan linii
  z jednej chwili, więc tego nie ma.

### Cień / podświetlenie szybką drogą bez efektu (2.12.2026, decyzja użytkownika: wariant a)

Szybki renderer rysuje klatki z R12 bit 3 tak jak inne: plany i sprite'y bez zmian, **sprite'y-operatory
(paleta 3, kolory 14 i 15) są przezroczyste** (osobne tablice sprite'ów palety 3 `s_msk_sh3`, `md/vdp_render.c`;
w `md/vdp_lines.inc` cień nie wysyła już klatki drogą wzorcową). Kolorów cienia nie ma – obraz jak droga wzorcowa
w indeksach (`& 63`), czyli jak dotąd na Amidze, tylko szybko. Porównanie: PC `US_SHSLOW=1`, Amiga `SHSLOW`
(cień drogą wzorcową jak przed zmianą). Test na Amidze: `STAGE=n` (etap startowy, tablica `$22B8`, np. 17 = poziom 2).

PC, `US_CHECK_LINES=1` (szybka droga linia po linii a wzorzec w indeksach), 9000 klatek na etap, etapy 15–28:

| Etap | Klatek z cieniem szybką drogą | Różnice bez sprite'ów | Różnice ze sprite'ami |
|---|---|---|---|
| poziomy 1, 4, 6, bossowie, etap końcowy | 0 | 0 | 0 |
| poziom 2 (17) | 6018 | 0 | 2261 px (w całym przebiegu) |
| poziom 3 (19) | 5932 | 0 | 0 |
| poziom 5 (23) | 13392 | 0 | 482 px |

Drogą wzorcową na Amidze zostają tylko klatki z wyłączonym obrazem (ok. 40–200 na etap, przejścia).

**Skąd zostają różnice (sprawdzone, PC `US_CL_NOSH`, diagnostyka bez commitu):** w każdym miejscu różnicy
pierwszy sprite na liście to operator cienia (`$3E`), a pod nim leży inny sprite. W VDP (i we wzorcu) o pikselu
decyduje pierwszy nieprzezroczysty sprite – operator zasłania dalsze sprite'y i pokazuje plan (cieniowany). Szybka
droga rysuje sprite'y od końca listy i operator jest w niej tylko przezroczysty, więc dalszy sprite jest widoczny
(np. poziom 2, linie 222–223 przy prawym brzegu; poziom 5, plamka 2×4 px). To pojedyncze piksele w kilku klatkach;
dokładna obsługa wymagałaby odtworzenia planu pod operatorem – nie robione.

**Amiga 1 (A1200 + Warp 1260, 060), poziom 2:** `tools/perf_ab.sh 4200 "STAGE=17 SHSLOW" "STAGE=17"` (70 s,
`rx_walk.txt`, bez dźwięku; od okna 3, czyli ok. 750. tyknięcia, rozgrywka z cieniem):

| Wariant | Logika gry w rozgrywce (% tyknięć) | Wolne CPU w rozgrywce | Render / blit (cały przebieg) | Pominiętych klatek obrazu |
|---|---|---|---|---|
| przed (`SHSLOW`, cień drogą wzorcową) | **40–42%** (gra zwolniona do ok. 0,4 tempa) | 0% | 13,9 / 1,5 ms | 1069 z 4200 |
| po (cień szybką drogą) | **100%** (pełne tempo) | 12–19% | 7,9 / 1,5 ms | 37 z 4200 |

W rozgrywce po zmianie: plan B + A ok. 8 ms, sprite'y + plany wysokie 1,4 ms, blit 1,4 ms na klatkę. Poziomu 5
na Amidze nie mierzyłem (na PC ten sam mechanizm, 0 klatek drogą wzorcową poza wyłączonym obrazem).

### Wspólne poprawki portów MD (3.12.2026, z BattleTech / SoR2; `MegaDrive_PORTING.md` rozdz. 8)

| Punkt | Dotyczy Ranger X? | Zmiana |
|---|---|---|
| 1. `is_md_io()` maskował adres do 24 bitów | tak (ten sam `bus_fast.c`) | pierwsza linia: górny bajt adresu `$00` / `$FF`, inaczej pamięć |
| 2. Ekran RTG niższy niż tryb (pas pod obrazem) | tak (ten sam kod ekranu) | wysokość ekranu z `DTAG_DIMS` trybu (do 224 + 32), obraz na środku, pasy piórem 255 = czarny w `blit_move16` i `WriteChunkyPixels`; okno na Workbenchu bez pasów. H32 (intro) idzie w tej samej klatce 320 (`md_h32_center`), więc bez osobnego przypadku |
| 3. Rejestry sterujące portów `$A10008–$A1000D` | tak | `$A10009/B/D` = ostatni zapis (po włączeniu 0), `$A10008/A/C` = 0 (`md/md.c`) |
| 4. `lines_slow` bez `md_render_pk_forget` | **nie** – Ranger X nie ma zachowanego tła w buforze wyjściowym (`pk`); pamięci podręczne planów są osobnymi buforami i aktualizują się z VRAM | – |
| 5. Nagłówek WAV nagrań 52 781 Hz także w NTSC | tak – nagrania robione z `US_NTSC=1` (dane 53 267 Hz), konwerter brał 52 781 → dźwięki na Amidze o 0,9 % za nisko i za wolno | `md_audio.c`: `WAV_RATE` według `md.ntsc`; istniejące nagrania bez przegrywania: `tools/snd_wav_ntsc_rate.py` (nagłówek 88 plików → 53 267), konwersja od nowa z pętlami z poprzedniej konwersji przeskalowanymi `52781/53267` (`snd_convert_rx.py --loops-from … --loops-scale …`; samo szukanie pętli od nowa dawało inne pętle w 6 utworach). Stare pliki w `private/sounds/old/amiga-52781`. Długości −0,9 %, 121 MB |

Nagrywarka (`US_KREC`, pytanie agenta SoR2 3.12.2026: czy klatka nagrania nie dostaje dodatkowego czasu sterownika 68k):
Ranger X ma cały sterownik dźwięku na Z80, 68k tylko wpisuje komendę do skrzynki `$1FFF`; `gems_run_frame` liczy dokładnie
`g_cycles_per_frame` (NTSC 127 841 cykli 68k). Pomiar: `$01`, 20 s (1200 klatek) = 1 065 341 próbek = **887,8 na klatkę**
(oczekiwane 127 841 / 144 = 887,8; konsola 59,92 Hz: 888,9 – różnica 0,12 %, jak tempo gry na Amidze 60 Hz). Błędu
tempa jak w SoR2 nie ma, przegrywanie nagrań niepotrzebne – wystarczyła poprawka nagłówka.

Punkt 3 – zimny start: kod startowy `$20A tst.l $A10008 ; bne ; tst.w $A1000C ; bne $296`. Wcześniej `$A10009` = `$40`
(TH pada) → gra pomijała inicjalizację `$21A–$294` (VDP, Z80, PSG, zerowanie RAM-u). Teraz wykonana (PC, pokrycie
od `$212`). RAM porównany z MAME 0.289 (`genesis`, bez wejść): klatka 600 – 65 448 z 65 536 bajtów zgodnych (stary
kod 65 453), klatka 900 – 65 511 w obu; ustawienia (`$FFF080` poziom trudności, `$FFFE07` układ przycisków, `$FFF050/52`)
takie jak w MAME, w obu wersjach. Gra nie ma ustawień zależnych od tej ścieżki – zmiana bez widocznego skutku.

Amiga 1 (A1200 + Warp 1260, 3.12.2026): tryb RTG „csgfx:320x240 8bit” – ekran 240 linii, obraz na środku, pasy czarne
(zrzut). 40 s z `rx_walk.txt`: render 9,9 ms, blit 1,6 ms, pominiętych 41, wolne CPU 21%. Wyjście Esc (pytanie, drugie
Esc). 30 s z `SOUND=` (stare nagrania 52 781 na Amidze): 88 nagrań, 149 zagranych, przerw Pauli 0, mikser 0,31 ms;
użytkownik potwierdził dźwięk. Pamięć po trzech przebiegach: Chip 0, Fast −8448 B (pliki logu w `RAM:`, usunięte);
w `Status` brak procesów gry. Sprawdzenie tej różnicy (3.12.2026, Amiga 1, bez WARP HUB i innych programów, bez
klawiszy – `AUTOQUIT=900`, log w `RAM:` skasowany przed pomiarem): 4 przebiegi (bez dźwięku, z `SOUND=`, bez, z),
`Avail FLUSH` przed i po każdym – **Chip 0, Fast 0 w każdym**. Gra nie gubi pamięci; wcześniejsze −8448 B to nie gra
(wtedy na Workbenchu działał WARP HUB użytkownika, a pomiar „przed” był przed pierwszym przebiegiem). Nowych nagrań (53 267) na Amidze jeszcze nie ma – trafią do pełnej paczki przy wydaniu.

Sprawdzenie PC (`US_CHECK_LINES=1`, 6000 klatek, etapy 15, 16, 17, 19, 21, 23, 25, 27): plany 0 różnic; sprite'y
jak przed zmianą (tylko operatory cienia nad innym sprite'em: poziom 2 2261 px, poziom 5 36 px).

## Decyzje

- D1 (1.12.2026, użytkownik): **ROM USA, NTSC 60 Hz** – obraz Warpa 1260 (HDMI) jest 60 Hz, więc jak
  Contra: VBlank gry z odświeżania ekranu (vsync), bez powtarzania klatek. ROM EU tylko do porównań.

## Amiga: wersja natywna (2.12.2026)

### Łatki (`game/rx_game.h`, `port/amiga/native/main_native.c`)

| Miejsce | Co | Łatka |
|---|---|---|
| `$354` | suma ROM-u (`bne.w $41C`) | 2 × `nop` (także w stronie-cieniu `$0–$FFF`) |
| `$B538` (28 B) | czekanie na klatkę: bit VBlank statusu VDP, `dbra d0` (d0 + 1 VBlanków); woła ok. 20 miejsc | `jsr rx_hal_wait_asm` (HAL: sen do VBlanku, VBlank gry z pętli czekania, render) |
| `$60508` (24 B) | to samo raz (intro 3D) | `jsr rx_hal_wait1_asm` |
| `$9E1A`, `$9E58`, `$9E9C`, `$9EDE` (16 B), `$D638` (14 B) | czekanie na linię `$E0` / `$E8` (licznik HV) = początek VBlanku | `jsr rx_hal_wait1_asm` (1 VBlank) |
| `$66E8E` (6 B) | koniec składania kodu w RAM-ie `$FF7800` | `jsr rx_codegen_asm`: nadpisane `move.w #$4E75,(a2)` + `move.w d0,d2`, potem `CacheClearU()` |

Stub `rx_hal_wait_asm` podaje HAL adres powrotu *wywołującego* `$B532` (`68(sp)`: nad `movem` i zapisanym
`d1`). Czekania pomocnicze (`rx_hal_wait1_asm`) mają w adresie znacznik bit 31 i nie zmieniają miejsca
czekania gry.

### Kod w RAM-ie – przyczyna restartów Amigi 1

Pierwsze testy na Amidze 1: restart bez Guru 15–25 s po starcie, zawsze po naciśnięciu Start na tytule
(AUTOSTART). W WinUAE ten sam program działał. Na PC `[ramexec]`: gra wykonuje 34 944 instrukcje
z `$FF7800–$FF7A3F`. Procedura skalowania `$66E00` składa tam pętlę (`move.b (a0)+,d0`, `lsl.b`, `or.b`,
`move.b d0,(a1)+` …), zamyka `rts` (`$66E8E`) i woła ją 128 razy (`$66EAE`) – ekran „EX-CP INITIALIZE”.
RAM gry w kontekście MMU jest COPYBACK, więc kod zostaje w cache danych 68060, a cache instrukcji czyta
stare bajty. Po łatce `CacheClearU`: kod składany 1–2 razy na przebieg, restartów brak.
Narzędzia PC: `[ramexec]`, `US_WWATCH=1` (kto zapisuje `$FF7800–$FF7FFF`), `US_CALLERS=0xADR`.

### Rozpoznanie rozgrywki (`rc_in_game`)

Miejsca czekania (adres powrotu z `jsr $B532`, PC `US_CALLERS=0xB532`, 9000 klatek):

| Ekran | Adres powrotu |
|---|---|
| intro 3D | bez `$B532` (czeka przez `$60506`) |
| tytuł, menu, EX-CP | `$1756`, `$178C`, `$180A`, `$15C8`, `$21D2`, `$1440` |
| rozgrywka (także CONTINUE, GAME OVER) | `$A20E` (d0 = 1: 2 VBlanki, logika 30 kl./s) |
| pauza | `$5C74`, `$5C9E`, `$5D7E`, `$5D90` |

Rozgrywka = ostatnie czekanie w `$A20E` / pauzie w ciągu 30 tyknięć **albo** czekanie na linię `$E8`
(`$D638`, tylko pętla rozgrywki) w ciągu 30 tyknięć. Bez tego drugiego AUTOSTART w scenie poziomu (gra
nie czeka wtedy w `$A20E`) wciskał Start = pauza. Zmienna RAM-u (`find_state_byte.py`) nie dała czystego
kandydata.

Pauza gry (`$5C5A`) ma kod z przycisków (tablica `$5DBC`, porównanie z `$FFC256`, potem komenda dźwięku
`$63` przez `$75A`).

### Renderer: H32

Intro i tytuł są w H32 (256 pikseli). Szybki renderer linia po linii miał szerokość 320 na sztywno, więc
H32 szło drogą wzorcową (WinUAE ~140 ms na klatkę). Teraz bez okna (R17 = R18 = 0) linie udają H40 na
czas renderu, kolumny 256–319 tłem, na Amidze obraz na środek (`md_h32_center`). PC `US_CHECK_LINES=1`:
9000 klatek, 0 różnych pikseli (z sprite'ami i bez); drogą wzorcową zostało 890 klatek (wyłączony obraz).

### Testy

| Gdzie | Przebieg | Wynik |
|---|---|---|
| WinUAE | 3600 tyknięć, AUTOSTART + skrypt `tools/autopad/rx_walk.txt` (prawo, B, A) | intro → tytuł → poziom 1 → śmierć → CONTINUE → GAME OVER → tytuł, obraz poprawny |
| Amiga 1 (A1200, Warp 1260, 060) | 2400 tyknięć | bez błędów; render 9,7 ms, wysłanie 1,5 ms, wolne CPU 20 % |
| Amiga 1 | 7200 tyknięć (2 min), zrzuty `DUMPEVERY=600` | dwie rozgrywki, obraz poprawny; render 11,6 ms, wysłanie 1,5 ms, wolne CPU 11 %, pominiętych klatek obrazu 469 z 7200 |
| Amiga 1 | `Avail FLUSH` przed pierwszym startem i po trzech przebiegach | Fast 217 681 832 = 217 681 832 (różnica 0) |

### Pułapki testów

- Puls (`HEARTBEAT=`) co 25 tyknięć zakłócał grę w WinUAE (zapis na wolumin hosta) – zostaje co 250
  (`HBEVERY=`). Na prawdziwej Amidze nowy plik zapisany tuż przed restartem ginie – pisać do pliku
  istniejącego (`MODE_OLDFILE`).
- `Assign` w testach zdalnych: po restarcie Amiga pokazuje okienko „Please insert volume” – tylko pełne
  ścieżki.

## Dźwięk (2.12.2026)

- **Protokół:** procedura `$75A`: BUSREQ Z80, `d0.b` → RAM Z80 `$1FFF` (numer), `d1.b` → `$1FFE` (parametr),
  zwolnienie Z80. Sterownik Z80 zeruje `$1FFF` po odebraniu. 75 wywołań `jsr $75A` w ROM-ie
  (`tools/analysis/rx_snd_calls.py`). Parametr nie zmienia nagrania (PC: `$58` z `$88`/`$00`/`$F0`, `$01` z
  `$01`/`$02`/`$06` – nagrania identyczne bajt w bajt), więc wystarcza sam numer.
- **Komendy sterujące** (PC, `US_KSEQ`): **`$FF` z parametrem `$00` = cisza od razu** (pauza gry `$5C6C`/`$5DAC`,
  przejścia ekranów; gra wysyła `$FF` tylko z `$00`). **W nagrywarce `$FF` nie zawsze zatrzymuje zapętlony `$79`** (także z `$00`;
  w krótkiej sekwencji `US_KSEQ` zatrzymuje) – nagrania kolejnych numerów w jednym procesie miały go w tle
  (`$7A–$7D` wyglądały na pętle, same mają 1,9–5,8 s). **Dlatego każde nagranie robione jest w osobnym procesie**
  (`tools/krec_solo.sh`, czysty stan Z80); stare nagrania w `private/sounds/old/`. Prawdziwe pętle:
  `$55`, `$59`, `$5C`, `$79`, `$7F`. **`$83` = cisza od razu**, **`$FD` = wyciszanie ok. 3,5 s** (`$C63A`), **`$54` = koniec
  zapętlonych efektów** `$59 $5C $79 $7F` (PC `US_KSEQ`, 2.12.2026: zatrzymuje je, muzyki i `$55` nie rusza; gra wysyła go np.
  `$1E636` po `$7F` z `$1E516`). Inny efekt nie przerywa pętli; `$55` gaśnie tylko od `$FF`/`$83`. Do 2.12.2026 Amiga `$54`
  ignorowała i pętle grały do końca poziomu (zgłoszenie użytkownika po grze na Amidze 1). `$59`/`$5C` to uderzenie ok. 1,5 s
  i cichy stały ogon do `$54` – w paczce 4 s z pętlą na ciszy od 3 s (wcześniej 20 s w kółko od początku: uderzenie co 20 s).
- **Co jeszcze przerywa pętle (PC, `tools/snd_loop_stops.sh` + `.py`, 2.12.2026):** dla pętli L i każdej komendy E
  używanej w kodzie gry: `FF@0, L@30, E@200`, rozpiętość w klatkach 450–570 wobec samej pętli. **Ciągły szum `$55`
  gaśnie od `$56`** (gra: `$591C` wysyła `$55` na początku sekwencji, `$58BC` / `$B05C` – `$56` na jej końcu) **i od
  `$2A`**; ogony `$59` / `$5C` od `$2A`, `$54`, `$57`, `$6F`. Inne komendy pętli nie ruszają. Amiga ignorowała `$56`
  i szum grał do game over (drugie zgłoszenie użytkownika po grze). Dla `$79` / `$7F` przebieg nie skończył się
  (Claude Code przerwał go przy braku pamięci na PC, 14 procesów naraz) – do powtórzenia mniejszą liczbą naraz.
- **Tablice testu dźwięku w ROM-ie:** muzyka `$1322` (`$01–$0E`, `$21–$28`, koniec `$FFFF`; indeks z `$FFF050`,
  wywołanie `$1ADC`), efekty `$1352` (`$41–$82` bez `$54`, `$64`, `$74`, plus `$2A`; indeks `$FFF052`, `$1B9C`).
  Muzyka poziomu: `$3356` bierze numer z nagłówka poziomu (`$38(a6)`).
- Przegląd wszystkich numerów `$01–$FE` (PC, 12 s): `$0F–$20`, `$2B–$40`, `$54`, `$83`, `$84` – cisza; numery
  `$84+` to odczyty poza tablicą sterownika (nieużywane w kodzie). Zapętlone efekty: `$55` (stały szum), `$59`,
  `$5C`, `$79–$7D`, `$7F` (np. `$7D` – warkot, wysyłany co kilkadziesiąt klatek z `$1A1B4`/`$1A206`).
- W 9000 klatkach rozgrywki (PC, `US_SNDCMD=2`) 270 komend: najczęściej `$48` (80), `$58` (60), `$46` (42), `$7D` (21).
- Nagrania: `US_KREC=private/sounds/raw US_KREC_AT=3700 US_KREC_STOP=FF US_KREC_LIST=…` (`port/pc/build/krec_all.sh`,
  5 procesów), konwersja `tools/snd_convert_rx.py` (z Contry, muzyka = tablica `$1322`).
- **Amiga:** tykacz `snd_rx_poll` czyta i zeruje `$1FFF` (zamiast Z80) → mikser Pauli; `$FF`/`$83` = zatrzymanie
  wszystkiego, `$FD` = wyciszanie 175 tyknięć, `$54` = zatrzymanie zapętlonych efektów oprócz `$55` (`OP_STOPLOOPFX`).
- **WinUAE (2.12.2026, pierwsze nagrania), 60 s z `rx_walk.txt`:** 88 nagrań (efekty 3887 KB w pamięci, muzyka 22 utwory
  na żądanie, razem 118 MB), 287 zagranych, przerw Pauli 0, mikser średnio 0,26 ms / maks. 1,5 ms na tyknięcie,
  wczytań muzyki 2; brak w paczce: `$FD`, `$54` (komendy, teraz obsłużone). Pamięć Fast po wyjściu −10 424 B = log
  w `RAM:` (9293 B).
- Pętle muzyki (korelacja): dobre (≥ 0,93) `$02 $03 $07 $0A $0C $0D $21 $23 $24 $27`; słabsze `$01` 0,83, `$04` 0,85,
  `$05` 0,70, `$06` 0,78, `$09` 0,80, `$0B` 0,78, `$22` 0,87, `$25` 0,90; `$08` bez pętli – **do odsłuchu**.

## Pad (2.12.2026)

- **Rozgrywka i menu: `$588`** (co klatkę) – zwykły odczyt 3 przycisków (TH 0: Start/A, TH 1: C/B/kierunki), oba
  porty: `$FFC11C` trzymane / `$FFC11D` nowe naciśnięcia (port 1), `$FFC11E/F` (port 2); **pad 2 jest dopisywany
  (OR) do pada 1** (`$5C4`), więc oba sterują tym samym graczem.
- **Pełny odczyt 6 przycisków `$6054A`** (sekwencja TH, X/Y/Z/Mode → `$FFF603`) jest tylko w module intra
  `$60000` (PC: wołany z `$60540` w klatkach ~200–3500, potem już nie). W grze X/Y/Z nic nie robią – na Amidze
  wystarcza mapowanie 3 przycisków + Start (jak RoboCop). Znaczenie A/B/C (gra ma ekran ustawień przycisków)
  – do sprawdzenia na zrzutach i decyzji użytkownika.
- **Nagrania ostateczne (2.12.2026): każde w osobnym procesie** (`tools/krec_solo.sh`), 88 nagrań, 121 MB (efekty
  3,2 MB w pamięci). `$7A–$7D` to krótkie efekty (`$7D` 0,32 s – gra powtarza go co kilkadziesiąt klatek). Pętle
  muzyki o słabszej korelacji (do odsłuchu): `$01` 0,83, `$05` 0,65, `$08` 0,64, `$0B` 0,77, `$23` 0,79.
- **Amiga 1 (A1200 + Warp 1260, 2.12.2026), 120 s z `rx_walk.txt`, Paula:** 501 zagranych, przerw Pauli 0, mikser
  średnio 0,31 ms / maks. 0,99 ms na tyknięcie, najdłuższe wczytanie utworu 300 ms; render 11,5 ms, blit 1,5 ms na
  klatkę, pominiętych klatek obrazu 134 z 7200, wolne CPU 14%. Pamięć po wyjściu (bez logu) – różnica 0.
- Na Amidze 1 do odsłuchu: `Work:Games/RangerX-test` – `RangerX` (okno startowe), `RangerXNative`, `rangerx.md`,
  `sounds/` (komplet).

### Okno startowe: funkcje gry zamiast „Przycisk A/B/C” (2.12.2026, decyzja użytkownika)

- Ekran **OPTIONS > CONTROL** (PC, zrzuty): pad 3-przyciskowy wybiera **TYPE A–C** (napisy TYPE D–F w ROM-ie
  nieosiągalne strzałkami). Funkcje: dwa SHOOT po bokach robota i SPECIAL WEAPON:

  | Układ | A | B | C |
  |---|---|---|---|
  | TYPE A (domyślny) | strzał w lewo | broń specjalna | strzał w prawo |
  | TYPE B | strzał w lewo | strzał w prawo | broń specjalna |
  | TYPE C | broń specjalna | strzał w lewo | strzał w prawo |

  Próba na PC (TYPE A, robot na środku): A obraca robota w lewo i strzela w lewo, C w prawo. Osobnego
  „odwracania” nie ma – kierunek wybiera przycisk strzału.
- **Bajt układu `$FFFE07`** (0/1/2 = TYPE A/B/C; porównanie RAM przy A→B→C→B→A, jedyny pasujący bajt; w
  rozgrywce po wyborze TYPE B dalej 1). `RX_CTRL_TYPE` w `game/rx_game.h`.
- **Decyzja użytkownika: okno ustala funkcje.** Działania 4–6 to „Strzał w lewo / Strzał w prawo / Broń
  specjalna” (EN „Shoot left / Shoot right / Special weapon”); gra (`rx_pad_buttons`) co tyknięcie przelicza je
  na A/B/C według `$FFFE07`, więc działają tak samo przy każdym układzie z gry. AUTOPAD i klawisze A/B/C przy
  joysticku zostają przyciskami pada wprost.
- Domyślnie: Z lewo, X prawo, A broń; joystick układ 1: przycisk 1 lewo, 2 prawo, Spacja broń; układ 2:
  1 lewo, 2 broń, Spacja prawo; CD32: czerwony lewo, niebieski prawo, zielony broń, Play Start, żółty pauza.
  Pole obok działania pokazuje klawisz / „Button 1/2”, „Space” / kolor przycisku CD32 dla wybranego trybu
  (przy joysticku pola 4–6 bez „Zmień”). `RangerX.prefs` ma `LAYOUT=2`; starsze ustawienia wracają do
  domyślnych klawiszy działań 4–6.
- **Amiga 2 (A4000 + Warp 7060):** zrzuty okna w czterech trybach (okno 400 × ok. 410 px, mieści się w 640 × 480;
  na Amidze 2 locale angielskie). W grze (klawiatura, TYPE A) Z → robot w lewo i strzał w lewo, X → w prawo
  (zrzuty F10, pliki w `Work:Games/RangerX-test/old/user-keytest`). Pamięć po teście Chip −1464 B, Fast −56 B
  (pierwsze w tym uruchomieniu Amigi użycie WarpReport, jak na Amidze 1 – drugi przebieg tam dał 0).
- Nie sprawdzone na Amidze: układy TYPE B / C wybrane w grze (tabela z ekranu gry) i polski tekst okna.
- Teksty dla graczy (`docs/release/amiga/RangerX*.txt`) i README opisują nowe sterowanie; paczka w `releases/`
  jest jeszcze 0.01 (stare sterowanie) – nowa dopiero z kolejnym numerem wydania.
- **Kafelek WARP HUB od użytkownika:** `private/RangerX_kafelek.jpeg` (obrazek do katalogu przy publikacji).

## Wydanie 0.05 (3.12.2026)

- Zmiany: wspólne poprawki portów MD (sekcja „Wspólne poprawki portów MD”): `is_md_io` 24 bity, ekran o wysokości trybu RTG
  z pasami, zimny start (rejestry sterujące portów), nagrania 53 267 Hz (nowa konwersja w pełnej paczce).
- `make_release.sh` → `releases/amiga/RangerX-0.05.zip` (175 KB, 0 plików z bajtami ROM-u), `private/RangerX-0.05-full.zip`
  (92 MB, nowe nagrania); GitHub `push_public.sh`, RP4 koordynator.

## Wydanie 0.04 (2.12.2026)

- Zmiana: cień / podświetlenie szybką drogą bez efektu (sekcja „Cień / podświetlenie szybką drogą”) – poziomy 2, 3, 5
  w pełnym tempie (Amiga 1, poziom 2: logika gry 40% → 100%).
- `make_release.sh` → `releases/amiga/RangerX-0.04.zip` (174 KB, 0 plików z bajtami ROM-u), `private/RangerX-0.04-full.zip`
  (92 MB); GitHub `push_public.sh`, RP4 koordynator.

## Wydanie 0.03 (2.12.2026)

- Zmiana: `$56` / `$2A` wyłączają szum `$55`, `$2A` / `$57` / `$6F` ogony `$59` / `$5C` (sekcja „Dźwięk”). Gra
  sprawdzona przez użytkownika na Amidze 2 (`Work:Games/RangerX-test`); pamięć po wyjściu: Chip 0, Fast +1056 B wolnej.
- `make_release.sh` → `releases/amiga/RangerX-0.03.zip` (173 KB, 0 plików z bajtami ROM-u), `private/RangerX-0.03-full.zip`
  (92 MB); GitHub `push_public.sh`, RP4 agent WARP HUB.

## Wydanie 0.02 (2.12.2026): GitHub i RP4

- Na słowo użytkownika („możesz robić commit i pełne wydanie razem z RP4”, adres repo
  `cizar-szymon/Amiga_Game_RangerX`): `make_release.sh` → `releases/amiga/RangerX-0.02.zip` (172 KB, 0 plików
  z bajtami ROM-u z 22) i `private/RangerX-0.02-full.zip` (92 MB: ROM + `sounds/`). 0.01 w `private/old/`.
- Zmiany od 0.01: okno startowe z funkcjami gry, przeliczanie według `$FFFE07`, `$54` zatrzymuje zapętlone efekty
  (sekcje wyżej). Historia wydań PL/EN/DE opisuje obecne działanie.
- Publiczny GitHub: `tools/push_public.sh` (jak w Contrze: jeden commit z drzewem mastera bez plików z
  `tools/public_exclude.txt` – narzędzia analizy ROM-u, zgrywania dźwięków, MAME). Lista i ścieżka ROM-u w skrypcie
  były z Urban Strike – dopasowane do Ranger X.
- RP4: gra w prywatnym źródle WARP HUB (`WarpHub-private/games/rangerx.txt`, kafelek `images/rangerx.png` 224×140
  z `private/RangerX_kafelek.jpeg`); `make_private.sh` / `push_private.sh` robi agent WARP HUB (`warphub-50`).
- Binarki 0.02 różnią się od testowanych na Amidze 2 (`da8552d`) tylko numerem wersji; testu rozpakowanego ZIP-a
  na Amidze przy tym wydaniu nie było (Amiga 2 zajęta przez WARP HUB, Amiga 1 tylko na życzenie użytkownika).

## Wydanie 0.01 (przygotowane 2.12.2026)

- `tools/make_release.sh --no-full` → `releases/amiga/RangerX-0.01.zip` (171 KB) + rozpakowana szuflada `RangerX/`
  (`RangerX` okno startowe, `RangerX.info` ikona z ekranu tytułowego, `RangerXNative`, `WarpReport`, `doc/` PL/EN +
  historia PL/EN/DE + Install + COPYING, puste `rom/` i `sounds/` z ReadMe), `releases/amiga/RangerX.info` (szuflada WARP).
  Teksty: `docs/release/amiga`. Pełnej paczki (ROM + nagrania) nie zbudowano – tylko na prośbę.
- **Bajty ROM-u w programie:** wzorzec łatki `$E0` (16 B ciągu z ROM-u) zatrzymał kontrolę wydania – sprawdzane jest
  teraz 14 pierwszych bajtów. `find_rom_bytes.py`: wydanie 0 plików z 22, `--git` 0 z 273.
- `make_zip.py`: programy z bitem E to `RangerX`, `RangerXNative`, `WarpReport` (było z Contry – na Amidze bez E).
- **Amiga 1:** ZIP rozpakowany `UnZip` w `RAM:`, ROM dokopiowany, start przez okno startowe → gra; z logiem: wszystkie
  9 łatek (`$354`, `$B538`, `$60508`, 4 × `$E0`, `$D638`, `$66E8E`); `Version`: `RangerX 0.01`, `RangerXNative 0.01`.
  Pamięć po wyjściu: różnica = domyślny log `RAM:rangerx_native.log` (7674 B), po jego usunięciu 0.
- Do decyzji użytkownika przed publikacją: licencja (w paczce GPL 2 jak w poprzednich portach), nagrania poza
  paczką publiczną (jak RoboCop / Contra), przedrostek `RangerX-` na serwerze gier (`Amiga_GameSerwer/protocol.py`
  – zmiana tylko na słowo użytkownika; bez niego wysłanie zgłoszenia F10 może zostać odrzucone), repo GitHub,
  WARP HUB, RP4.
- **AHI na Amidze 1 (2.12.2026), 60 s:** 283 dźwięki, 3483 bufory oddane, mikser średnio 0,2 ms / maks. 2,2 ms,
  wolne CPU 22%; licznik „przerw” 530 z 6545 tyknięć (w trybie AHI liczy tyknięcia, w których pierścień miał zapas
  tylko na bieżący bufor – nie musi być słyszalne; **do odsłuchu**). Pamięć: pierwsze uruchomienie −5512 B (sterownik
  AHI wczytany raz), drugie 0.

## Zgłoszenia błędów (F10) na serwerze gier (2.12.2026)

- Na słowo użytkownika agent WARP HUB dopisał `RangerX-` do `Amiga_GameSerwer/protocol.py` (GAMES, tylko zgłoszenia,
  strona `/rangerx`) i wdrożył serwer (07:28).
- Amiga 1: F10 w grze → `user/bug001/` (`bug001.txt` 304 B, `bug001-screen.bmp` 72 758 B, `bug001.bin` 139 504 B), okno
  WarpReport „Ranger X: report a bug” na Workbenchu, po zamknięciu kod 5 i powrót gry. Wysyłka tych plików
  `WarpReport … VERSION=RangerX-0.01 TEXT="TEST Ranger X" SEND`: **REPORTED 40** (zgłoszenie testowe, do usunięcia na
  słowo użytkownika). Pliki testu w `Work:Games/RangerX-test/old/user-f10test`.
- Pamięć po teście (z siecią i oknem ReAction pierwszy raz): Chip −1464 B, Fast −56 B – zostaje po pierwszym użyciu
  bibliotek WarpReport (jak przy pierwszym starcie AHI). **Drugi przebieg** (F10, okno, `SEND` „TEST Ranger X 2”:
  **REPORTED 41**): różnica pamięci **0** w Chip i Fast. Pliki w `old/user-f10test2`.

## Wydajność (faza 4) – pomiary

Amiga 1 (A1200 + Warp 1260), `tools/perf_ab.sh 3600` (60 s, `rx_walk.txt`, bez dźwięku, ta sama scena):

| Wariant | Render (średnio) | Blit | Pominiętych klatek | Wolne CPU |
|---|---|---|---|---|
| domyślny | 9,1 / 9,4 ms (2 przebiegi) | 1,5 ms | 45 / 47 | 25% / 23% |
| `HIBIT` (plany wysokie w przebiegu 1) | 11,0 ms | 1,5 ms | 111 | 15% |
| `BAND=16` (pasy 16 linii) | 12,7 ms | 1,5 ms | 363 | 10% |

Domyślny zostaje (jak w Contrze). W najcięższych oknach rozgrywki (`[rwin]`, 120 s z dźwiękiem): plan B + A
8–9 ms, sprite'y + plany wysokie 5–6 ms, blit 1,5 ms – wolne CPU 0%, frameskip pomija ~2% klatek obrazu (134 z 7200),
logika gry w pełnym tempie. Dalsze możliwości: sprite'y (duże, wiele na linię), praca na VRAM karty
(PORTING_PLAN faza 4 p. 1), pomiar na Amidze 2.

## Pełne sprawdzenie według poprawek z Gunstar Heroes (21.12.2026, wydanie 0.06 – przygotowane)

Przeniesione poprawki (MegaDrive_PORTING.md 14.1): A1, A2, C1, C2, filtr pada CD32, sprawdzenie pamięci (mem_check z SoR2), trzeci bufor klatki (Gunstar).
- A1 dziennik odkładany (bufor 64 KB, zapis co 8 tyknięć przez tykacz), A2 osobna etykieta `.Lus_trap_old`
  w `_us_trap_entry` i zapis pułapek oddanych systemowi (`[trap]` przy wyjściu);
- C1 okno ustawień nie robi `SJA_Reinitialize` po starcie gry; C2 gra ustawia typ portu ponownie (najwyżej raz
  na 50 tyknięć); pad CD32: odczyt bez typu pada albo ze wszystkimi 7 przyciskami – przyciski z poprzedniego
  odczytu, Start i pauza z dwóch odczytów z rzędu; w dzienniku `[pad]` i `[exit] pad CD32`;
- okno ustawień: „Klawiatura USB” / „USB keyboard”, linia T_NOTE3, przycisk „Pad CD32...” (MultiView,
  `doc/<P>_pad_<pl|en>.iff`, `tools/make_pad_picture.py`, `docs/pad/pad.html`); `make_release.sh` wymaga
  obrazków; opisy bez Warp 1240 (gra wymaga 68060), wymaganie klawiatury USB.

Test na Amidze 1 (A1200 + Warp 1260, 21.12.2026), katalog `WorkSD:Games/RangerX-test` (kopia gry + nowe programy):
start przez AutoPlay, dziennik: `[mem]` w porządku, `[trap] pułapki oddane systemowi: 0`, bez `tykacz FAIL`;
Ctrl-C kończy grę, różnica `Avail` = rozmiar dziennika w RAM:; okno ustawień mieści się, przycisk „Pad CD32...”
widoczny. Do zrobienia: test pada CD32 przez użytkownika, potem wydanie (GitHub + pełna paczka na RP4).

Test pada przez użytkownika (21.12.2026): w porządku, wydanie 0.06 zatwierdzone.
