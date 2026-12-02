# Ranger X na Amigę 68060 (kod 68000 z Mega Drive, sposób C)

@C:/Workprojects/AmigaGAMES/PORTING_PLAN.md
@C:/Workprojects/AmigaGAMES/AmiAgent/AMIAGENT.md

**Przed pierwszym krokiem przeczytaj w całości `C:\Workprojects\AmigaGAMES\MegaDrive_PORTING.md`**
(sprzęt Mega Drive, sposób C pod mmu.library, renderer VDP, dźwięk, F10, wydanie; rozdział 0 „Szybki
start”, **rozdział 9 – RoboCop vs Terminator** i **rozdział 10 – Contra Hard Corps**). Potem dzienniki
poprzednich portów: `C:\Workprojects\AmigaGAMES\Contra\docs\PORTING.md` (najnowszy) i
`C:\Workprojects\AmigaGAMES\RoboCop-VS-Terminator\docs\PORTING.md` (gra PAL jak Ranger X).

To czwarty port z Mega Drive (po Urban Strike, RoboCopie i Contrze). **Kopiuj działający kod z Contry**
(`Contra\`): ma wszystkie poprawki wspólnego kodu – z RoboCopa (rejestr wersji PAL, okno VDP, pauza bez
vsync, frameskip, MOVE16) i z Contry (maska przezroczystości `v>>6`, wypełnianie VRAM przez DMA, model linii
na PC, renderer wzorcowy linia po linii `md/vdp_ref.c`, gra z logiką w VBlanku), a także wspólne zgłoszenia
przez WarpReport (`MegaDrive_REPORT.md`), okno startowe zamykające się po „Graj” i sterowanie JOY2A / JOY2B /
pad CD32. Zmieniaj tylko to, co zależy od gry. Gdy Contra i RoboCop różnią się w czymś zależnym od regionu
(PAL / NTSC), wzorem dla Ranger X jest RoboCop (gra PAL).

Ogólne zasady, sprzęt, maszyny testowe, procedury i wydanie są w `PORTING_PLAN.md`. Gdy coś tutaj różni
się od planu, obowiązuje ten plik, a różnicę trzeba zapisać w `docs/PORTING.md` (sekcja „Decyzje”).

Nazwa wydania (do potwierdzenia przez użytkownika w fazie 0): **Ranger X**, szuflada i ZIP `RangerX`,
programy `RangerX` (okno startowe) i `RangerXNative` (gra), klucz WARP HUB `rangerx`, przedrostek wersji
w zgłoszeniach `RangerX-<v>` (dopisać do `Amiga_GameSerwer/protocol.py` – zmiana serwera tylko na słowo
użytkownika), repo GitHub według wzoru `cizar-szymon/Amiga_Game_<Nazwa>`. Nazwy plików w paczce najwyżej
30 znaków razem z `.info`.

---

## Cel

- **Ranger X (Sega / Gau Entertainment, 1993)** z Mega Drive na Amigę z kartą Warp: **68060**, RTG Warpa,
  kod gry 68000 wykonywany **natywnie** (sposób C).
- Wersja ROM-u **USA (NTSC, 60 Hz)** – decyzja użytkownika 1.12.2026: obraz Warpa (HDMI) jest 60 Hz, więc jak
  Contra (D1): VBlank gry z odświeżania ekranu, vsync. Wersja europejska (`private/rom/rangerx_eu.md`) blokuje
  konsolę NTSC (`$3D4`: wymaga `$A10001 & $C0 = $C0`) – zostaje tylko do porównań. Wzorem dla regionu jest
  **Contra**, nie RoboCop.
- Cel wydajności: pełne tempo, każda klatka. RoboCop na Warp 1260 Extreme: render + wysłanie ok. 10 ms na
  klatkę; Contra cięższa. Ranger X ma bogatą grafikę (duże sprite'y, wielowarstwowe tła) – **mierzyć, nie
  zakładać**.

---

## ROM (odczytany 1.12.2026)

| Pole | Wartość |
|---|---|
| Plik | `private/rom/rangerx.md` = `Ranger X (USA).md` (zwykły BIN); EU: `private/rom/rangerx_eu.md` |
| Rozmiar | 1 048 576 B (**1 MB**), ROM `$000000–$0FFFFF`, RAM `$FF0000–$FFFFFF`, **bez SRAM** |
| Nagłówek | `SEGA GENESIS`, `(C)SEGA 1993.JUN`, japoński „EX-RANZA”, zagraniczny „RANGER-X”, `GM MK-1076 -00` |
| Region | `U` (USA, NTSC); start `$3D4`: wymaga `$A10001 & $C0 = $80` |
| I/O | **`J6` – pad 6-przyciskowy obsługiwany** (jak Contra) |
| Suma w nagłówku | `$DD55`, zgodna z obliczoną (sprawdzić, czy gra ją liczy – Urban Strike tak, RoboCop nie) |
| CRC32 | `55915915` (EU: `B8C04804`) |
| MD5 | `4e8a318ba7f70b42816fbdafd2624bef` (EU: `5f78d072f7e67972227d992d966a4879`) |
| SHA-1 | `2611c818ecb53edc7d561fce1a349acad6abff4a` (EU: `53908ee1c47f0d9d49e81fc295379552e2198948`) |
| USA a EU | kod różny (ok. 420 tys. różnych bajtów, adresy przesunięte) – adresy z przeglądu EU niżej sprawdzać na USA |

Do zrobienia: porównać z DAT-em No-Intro (wymaga logowania – użytkownik), zapisać w `docs/PORTING.md`.
**ROM jest prywatny:** `private/rom/` (w `.gitignore`), nigdy w gicie, w `releases/` ani na publicznym
GitHubie. Pełna paczka z ROM-em (i nagraniami dźwięków) tylko na prywatnym serwerze RP4 (WARP HUB z kłódką).

### Pierwsze obserwacje (przegląd bajtów 1.12.2026 – potwierdzić)

- Wektory: SSP `$00FFFE00`, PC `$20A`. Kod startowy `$20A` standardowy Segi (`tst.l $A10008`,
  `tst.w $A1000C`), **z zapisem TMSS** („SEGA” przez rejestr adresowy – HAL musi go przyjąć bez skutku).
- **Wszystkie wyjątki (bus error, adres, nielegalna instrukcja…) → `$200` = `nop; nop; bra *-4`** – pętla
  bez końca. Błąd w porcie (np. źle obsłużony fault) objawi się zawieszeniem bez komunikatu: na PC i na
  Amidze łapać wejście na `$200` i wypisywać, skąd przyszło.
- **VBlank (poziom 6) → `$FAE`**: krótki – liczniki w RAM `$FFC258` (+1), `$FFC252` (−1), potem gdy bajt
  `$FFC254` ≠ 0: odczyt statusu VDP i **skok przez tablicę** `$FDC + ($C254 & $3C)` (zadania VBlanku, np.
  DMA palety z RAM-u do CRAM: `$FFE`, `$1032`), zerowanie `$FFC254`. Pętla główna zleca zadanie przez
  `$FFC254` i najpewniej czeka na jego wyzerowanie – **kandydat na pętlę czekania na klatkę** (wzór RoboCopa:
  logika w pętli głównej, VBlank tylko krótkie zadania; inaczej niż Contra).
- **HBlank (poziom 4) → `$FDE` = samo `RTE`** – przerwania w trakcie klatki nieużywane (jak RoboCop i Urban
  Strike). Mimo to sprawdzić przełączanie palety / przewijania przez licznik HV (niżej).
- Poziom 2 i reszta → `$200`.
- **RAM adresowany abs.w** (`$C258.w` = `$FFC258`) – jak w Urban Strike; mapowanie MMU z poprzednich portów
  to obsługuje, ale potwierdzić skanem (`scan_absw.py`).
- Surowe trafienia (`rom_scan.py`): VDP dane 138, sterowanie 98 (+2 przez lustro `$C00006`), **licznik HV
  `$C00008` – 6** (`$9EB2`, `$9EF0`, `$9F3E`, `$9F88`, `$D6F6`, `$1703C` – sprawdzić, które to kod i do
  czego: czekanie na linię wiązki = efekt w trakcie klatki bez HBlanku), RAM Z80 30 (zakres 100), żądanie
  magistrali Z80 35, reset Z80 5, YM `$A04000` 0, rejestr wersji `$A10001` 2 (`$3C2`, `$84C` – region),
  pady `$A10003` 3 / `$A10005` 2, **`STOP #imm` – 3 surowe trafienia** (na adresach nieparzystych albo
  w danych – prawdopodobnie nie kod), `MOVE #imm,SR` 44, `TAS` 85.
- Dźwięk: w napisach końcowych „SOUND DRIVER”, „SOUND EFFECTS”, „MUSIC COMPOSER”; brak napisów GEMS / SMPS /
  Konami – **sterownik nieznany** (Sega / Gau). Ustalić jak w poprzednich portach.

---

## Jak pracować – w skrócie

1. **Faza 0** według `MegaDrive_PORTING.md` rozdział 7, 9 i 10. Narzędzia **skopiować z `Contra\tools\`**
   (`rom_header.py` z `PYTHONIOENCODING=utf-8`, `rom_scan.py`, `scan_full.py`, `scan_absw.py`, `analysis/`:
   `disasm_start.py`, `find_refs.py`, `scan_cov.py`, `find_state_byte.py`, `scan_sp_writes.py`,
   `scan_060_unimpl.py`; `mame_lua/`, `compare_ram.py`, `find_rom_bytes.py`). **Mapa kodu z pokrycia wersji
   PC (`US_PCCOV`)**, nie z Ghidry (headless Ghidra zawiesiła się przy RoboCopie).
2. **Faza 2 (PC)**: skopiować `Contra\md\` i `Contra\port\pc\` (Musashi + SDL2, `build.ps1` – zmienia
   katalog roboczy, wołać pełną ścieżką). Gra PAL: konsola PAL (rejestr wersji `$E0`, 50 Hz, cykle na klatkę
   jak RoboCop). Wzorzec obrazu i RAM-u: **MAME** (`tools/mame_lua/`, `compare_ram.py`) i renderer wzorcowy
   linia po linii (`md/vdp_ref.c`). Opcje PC jak w Contrze: `US_CHECK_RENDER`, `US_VDPSTATS`, `US_PCCOV`,
   `US_DUMP_FRAMES`, `US_VDPDUMP`/`US_VDPLOAD`, `US_SNDLOG`, `US_AUDIO`/`US_WAV`, `US_SCRIPT_FILE`,
   `US_SHOT_EVERY`.
3. **Faza 3 (Amiga)**: skopiować `Contra\port\amiga\` (`native/`, `launcher/`, `version.h`) i dopasować
   punkty zależne od gry (tabela niżej, `MegaDrive_PORTING.md` rozdział 0). Skrypty przeróbki z poprzednich
   portów (`tools/analysis/patch_native_rc*.py`) pokazują, co zmieniano – nie kopiować ich w ciemno.
   **Najpierw WinUAE** (łatwiej zresetować po zawieszeniu), prawdziwe Amigi potem (Amiga 2 – główna).
4. **Faza 4–5**: optymalizacja według pomiarów na prawdziwej Amidze, wydanie jak RoboCop / Contra
   (`tools/make_release.sh`, `make_zip.py` – programy z bitem E, `docs/release/amiga` PL/EN/DE, ikona z kadru
   `make_icon.py`, szuflada WARP, WARP HUB, RP4). Kopia `WarpReport` w szufladzie gry
   (`MegaDrive_common/WarpReport/build`).

Każdy krok kończyć sprawdzeniem i wpisem w `docs/PORTING.md`. Na Amigach: blokady (`lock.py`, agent
`rangerx`), przed startem `titles`/`Status` (nie zatrzymywać programu użytkownika), po testach sprzątanie
(`Avail FLUSH` przed i po, różnica 0). Commity lokalne; push, WARP HUB i RP4 tylko na prośbę użytkownika.

---

## Faza 0 – rzeczy do ustalenia w tej grze

1. ROM do `private/rom/rangerx.md`, `.gitignore` (`private/`, `build/`, `__pycache__/`, `/*.md` poza
   `CLAUDE.md` i `README.md`), `.gitattributes` (`releases/** -text`), `git init`, pierwszy commit
   (**bez ROM-u** – sprawdzić `git status` przed commitem).
2. Na PC: ROM w Musashi jako konsola PAL, zrzuty co 100 klatek, przejście logo → tytuł → gra. Sprawdzić
   odczyty `$A10001` (`$3C2`, `$84C`): co gra robi przy NTSC (blokada? inna prędkość?).
3. **Czekanie na klatkę:** pętla główna i bajt zadań VBlanku `$FFC254` (kto go ustawia, kto czeka na zero),
   liczniki `$FFC258` / `$FFC252`. Próbkowanie PC (`[pcsample]`) na Amidze potwierdzi miejsca. Łatka:
   `jsr` do HAL (sen do VBlanku) w miejscach czekania – bez niej gra zjada 100 % CPU.
4. **Licznik HV (6 odwołań):** kod czy dane; jeśli gra czeka na konkretną linię wiązki i wtedy zmienia
   przewijanie / paletę / rejestry, to efekt w trakcie klatki bez HBlanku – trzeba model linii (Contra:
   `md.line_mode`, `vdp_ref.c`) i zapis zmian na linię. Zmierzyć koszt, zdecydować z użytkownikiem.
5. **Tryby VDP** (`US_VDPSTATS=1` w długim przebiegu, wszystkie poziomy): H40/H32, **V28/V30** (gra PAL może
   używać 240 linii – sprawdzić, czy renderer z Contry to obsługuje), przewijanie co linię / 8 linii /
   2 kolumny, **okno (plan W, np. na pasek stanu)**, cień/podświetlenie, rozmiar planów, liczba sprite'ów na
   linię. Czego brakuje w `md/vdp_render.c`, dopisać z kontrolą `US_CHECK_RENDER` (0 różnic) i z MAME.
6. **DMA i paleta:** gra przesyła paletę przez DMA w VBlanku (zadania `$FFE`, `$1032`). Sprawdzić, czy zmienia
   paletę w trakcie klatki (więcej kolorów na ekranie) – wtedy punkt 4.
7. **Zapisy stałej do A7** (`scan_sp_writes.py`), instrukcje uprzywilejowane w wykonanym kodzie
   (`MOVE #imm,SR` 44, `MOVE USP`, `RTE`), `TAS`, `MOVEP`, kod wykonywany z RAM-u, pętle opóźniające,
   suma kontrolna ROM-u (odwołania do `$18E`). Instrukcje, których 060 nie ma (`scan_060_unimpl.py`).
8. **Pad 6-przyciskowy:** gra ma `J6`. Sprawdzić sekwencję 4 × TH w procedurze odczytu i co robią przyciski
   (w ROM-ie napis sterowania: „(R)-V.RIGHT (B)-BACK (C)-DOWN” – menu konfiguracji przycisków gry).
   W Urban Strike ustawienie przycisków w grze usunięto, bo ustawia je okno startowe – zapytać użytkownika.
   Zobaczyć, czy `md.c` z Contry ma już pad 6-przyciskowy.
9. **Dźwięk – sterownik nieznany:** znaleźć ładowanie sterownika Z80 (kopia do `$A00000`, reset Z80), sposób
   wysyłania komend z 68k (adres w RAM Z80, kolejka / pojedynczy bajt, numery), czy Z80 czyta próbki z ROM-u
   przez bank (`$6000`), uścisk dłoni (bajt gotowości). Narzędzia z RoboCopa / Contry: log zapisów 68k → RAM
   Z80 w `md.c`, nagrania sekwencji na PC, konwersja (`snd_convert_ct.py` jako wzór: muzyka mono gdy L−R ≈ 0,
   pętle, `--music-ids` – które numery to muzyka, a które efekty), na Amidze odczyt komend w tykaczu.
10. **Rozpoznanie „trwa rozgrywka”** (zmienne RAM, `find_state_byte.py`, zrzuty w grze i poza nią) – dla
    Esc, F10, nakładek. W RoboCopie pierwsza zmienna działała tylko na części poziomów – sprawdzić na
    **wszystkich** misjach.
11. **Decyzje użytkownika** (zapisać w `docs/PORTING.md`):
    - nazwa wydania (Ranger X), PAL na ekranie 60 Hz;
    - dźwięk: nagrania + Paula (jak poprzednie porty) czy wierny;
    - klawisze i joystick (wzór okna startowego Contry: Klawiatura / Joystick 2 przyciski w dwóch układach /
      pad CD32), menu przycisków gry;
    - efekty w trakcie klatki (jeśli są) – koszt;
    - licencja (poprzednie porty: GPL 2), czy nagrania dźwięków w paczce publicznej (RoboCop, Contra: nie).

**Wyjście z fazy 0:** decyzje zaakceptowane, lista kroków w `docs/PORTING.md`.

---

## Punkty zależne od gry w `port/amiga/native` (do znalezienia na nowo)

| Co | Contra / RoboCop (wzór) | Ranger X |
|---|---|---|
| wektor resetu | `$200` / `$21E` | `$20A` |
| stos startowy | `$FFFF00` / `$FFF080` | `$FFFE00` |
| obsługa wyjątków gry | – | `$200` pętla bez końca – łapać wejście |
| zapisy stałej do A7 | znalezione `scan_sp_writes.py` | znaleźć |
| czekanie na klatkę | Contra: pusta pętla, logika w VBlanku; RoboCop: `tst.b $FF0072 / beq` | prawdopodobnie czekanie na `$FFC254 = 0` (punkt 3) |
| migawka obrazu | Contra: po handlerze VBlank; RoboCop: przy wejściu do czekania | ustalić (logika w pętli głównej → jak RoboCop) |
| suma kontrolna ROM-u | sprawdzić | sprawdzić |
| rozpoznanie „trwa rozgrywka” | RoboCop `$FFF0E0 ≠ 0` | znaleźć (punkt 10) |
| zapisy RAM gry w `main_native.c` | **żadnych** z innych gier | usunąć wszystkie z Contry (`grep 0x00FF`, `gram_base[`) |
| dźwięk | Contra: skrzynka Z80 `$A01E00`; RoboCop: GEMS | punkt 9 |
| teksty (okno, F10, Esc, `$VER`, nazwy plików, WarpReport `GAME=`/`VERSION=`) | `Contra`, `ContraNative` | `RangerX`, `RangerXNative` |
| przełączniki testowe | `ENV:ContraAutoPlay` | `ENV:RangerXAutoPlay` |
| WinUAE | `C:\amiga-dev\winuae\Contra_*_net.uae` | skopiować (`tools/make_uae.py`) i zmienić wolumeny |

---

## Pułapki z poprzednich portów (nie powtarzać)

- **`shot` AmiAgenta na ekranie gry (8 bit) pokazuje błędną zawartość.** Obraz oceniać `clutshot`
  (`Diablo\tools\amiga\bin\clutshot`), a przy vsync (potrójny bufor) zrzutem klatki w chwili wysłania
  (`DUMPEVERY`).
- Gra może przyjmować Start tylko bez innych przycisków; Start w grze = pauza. Do pomiarów `AUTOSTART`
  + `AUTOPAD` bez Startów.
- Nie wychodzić `longjmp` z wyjątku zadania Exec (zawiesza Amigę); pauza nie może wstrzymywać sygnału
  VBlank; kolory 17–19 na pióra 64–66; nakładki w stałych piórach 67/68.
- Każda zmiana bajtów ROM-u na PC wymaga wyłączenia sumy kontrolnej (jeśli gra ją liczy).
- Zmiany kodu C przez Edit albo skrypty `.py` zapisane do pliku (heredoc psuje `\n`); szukając końca
  fragmentu – od jego początku (`s.index(end, start)`).
- Testowa gra uruchamiana skryptem – **jedna kopia naraz** (RoboCop: dwie kopie na Amidze 1, błąd
  grafiki i brak dźwięku). Po teście zamknąć grę i usunąć przełączniki `ENV:` (`UnSetEnv`).
- Muzyka a efekty: lista numerów muzyki z tablicy w ROM-ie, nie z nagrań (Contra: jeden numer wyglądał na
  muzykę, a był efektem z pętlą).
- Zmiana RP4: `make_private.sh` bierze najnowszy pełny ZIP **każdej** gry – pełny ZIP w `private/` budować
  tylko na prośbę i mówić koordynatorowi.

---

## Układ katalogów (jak Contra)

```
RangerX\
  CLAUDE.md, README.md, COPYING, .gitignore, .gitattributes (releases/** -text)
  docs/PORTING.md, docs/release/amiga/    stan, decyzje, pomiary; teksty dla graczy PL/EN/DE
  md/                                     kopia z Contry (warstwa Mega Drive) + dopisane tryby VDP
  game/                                   wiedza o kodzie gry (bez bajtów ROM): adresy, łatki (rx_game.h)
  port/pc/, port/amiga/native/, port/amiga/launcher/, port/amiga/version.h
  tools/                                  narzędzia z Contry
  private/                                rom/, analysis/, sounds/, pełne ZIP-y – nigdy w gicie
  releases/amiga/                         wydanie (faza 5)
```

---

## Ryzyka (mierzyć, nie zgadywać)

- **Nieznany sterownik dźwięku** – największa niewiadoma.
- **Licznik HV (6 odwołań)** – możliwe efekty w trakcie klatki mimo pustego HBlanku.
- Bogata grafika (duże sprite'y, kilka warstw, możliwy V30 i plan W) – render może być droższy niż
  w RoboCopie.
- Wyjątki gry kończą się w pętli bez końca – błędy portu bez komunikatu (łapać `$200`).
- Pad 6-przyciskowy i menu przycisków gry.
- Prawo: żadnych bajtów ROM-u w repo publicznym ani w wydaniu (`tools/find_rom_bytes.py --git`,
  `make_release.sh` sprawdza paczkę, `push_public.sh` z `public_exclude.txt`).
