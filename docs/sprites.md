# Four Score 0.2.2 · Sprite priority

The original horizontal priority bands swap on successive game ticks. In four-player combat the ROM now uses the existing depth list consistently. The beach starts with two rows of turtles. A scanline can still display only eight hardware sprites. A lower-priority character can remain partly obscured when several characters line up.

## Measurements with the sprite limit enabled

Each pair shows 0.2.1 → 0.2.2. The first number in each comparison is the percentage of matched OAM entries whose center row switched between admitted and dropped on consecutive samples. The last column gives the percentage of center rows dropped during the boss encounter. Lower is better.

| Emulator | ROM | Combat switches | Boss switches | Boss drops |
| --- | --- | ---: | ---: | ---: |
| Mesen core | RU | 7.49 → 1.88 | 10.16 → 2.45 | 41.1 → 32.0 |
| Mesen core | USA | 6.34 → 1.87 | 12.46 → 3.49 | 27.8 → 38.4 |
| Nestopia core | RU | 5.82 → 1.87 | 5.80 → 2.24 | 36.4 → 34.2 |
| Nestopia core | USA | 6.19 → 2.30 | 7.56 → 1.68 | 37.2 → 31.1 |
| FCEUX 2.8.1 | RU | 8.43 → 3.66 | 7.97 → 1.62 | 34.0 → 37.7 |
| FCEUX 2.8.1 | USA | 10.64 → 2.97 | 10.07 → 3.06 | 32.7 → 35.8 |

The controller follows enemies, so routes differ. These are diagnostic samples, not a universal flicker percentage. Matching uses position, attributes and tile ID in the CPU sprite buffer. Identical buffers are skipped for switch counts. The calculation models priority at the center of 8×16 sprites, not visible pixel coverage. It excludes the HUD. The first boss was sampled for 1,199 frames per ROM. Mesen and Nestopia used libretro with no-sprite-limit disabled. The FCEUX boss comparison restored actor RAM from the matching build. Background state did not transfer cleanly, so it only tests sprite scheduling.

Separate FCEUmm campaigns used unlimited sprites, life refills and automatic dialogue skips. Both editions reached the credits with three and four players, including 13 encounters and 15 transitions in each run. These campaign tests do not establish visual quality on other bosses or on hardware.

## Repeating the checks

Use a separate working directory with the matching build scripts. Install NumPy for the OAM analysis. Put the Mesen and Nestopia libretro DLLs under m/ and nestopia/. Keep the current files named r29-ru.nes and r29-us.nes. For comparisons use original-ru.nes and original-us.nes from v0.2.1.

~~~sh
python sprite_test.py ru 4 m 1 r29
python sprite_test.py us 4 nestopia 257 r29
python sprite_stats.py
~~~

Repeat with the other edition and with original as the last argument. For a live FCEUX beach run enable Four Score and the eight-sprite limit, then run sprite_test.lua. The Lua script advances the game automatically and exits the emulator. Use a separate instance. It does not import the boss checkpoint.
