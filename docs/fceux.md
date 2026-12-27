# Four Score 0.2.3 · FCEUX 2.8.1

В игре вчетвером спрайты P1 и P2 теперь попадают в очередь отрисовки вместе с P3 и P4 перед обычными врагами. Порядок приоритета стабилен. На одной строке NES отображает до восьми аппаратных спрайтов. Когда несколько героев оказываются на одной высоте, часть изображения всё ещё теряется. Приоритет игроков может скрывать части врагов.

| Этап проверки | RU · Shedevr | USA |
| --- | --- | --- |
| Старт | ![RU beach](fceux/ru-start.png) | ![USA beach](fceux/us-start.png) |
| Бой | ![RU fight](fceux/ru-fight.png) | ![USA fight](fceux/us-fight.png) |
| Рокстеди | ![RU Rocksteady](fceux/ru-boss.png) | ![USA Rocksteady](fceux/us-boss.png) |

Both runs start at power-on and select four players using controller inputs. Four Score is enabled, with the normal sprite limit. No save states or imported RAM. The bot replenishes lives when a player's reserve drops below two. The screenshots are unedited 256×240 captures. The first boss was observed for 1,200 frames. The test stops during the encounter.

To reproduce, start a separate FCEUX instance with Four Score enabled and the 8-sprite limit active. Launch a ROM with [fceux23.lua](../fceux23.lua). The script writes a progress log, a sprite trace and GD screenshots into the working directory, then exits FCEUX.

Separate FCEUmm regression runs reached credits in RU and USA in both 3P and 4P. They use unlimited sprites and automated life refills. Each run checks 13 encounters and 15 section exits. See the release archive for those logs and the offline gallery.
