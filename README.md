<div align="center">

# TMNT III · The Manhattan Project
**NES  /  FOUR SCORE  /  1–4 PLAYERS**

[**Download ROMs**](https://github.com/Carter54git/TMNT3-The-Manhattan-Project-4-Players-Mod/releases/latest)　•　[Play online](https://tmnt3.rgc.zone/)　•　[Telegram](https://t.me/gamebase54)

<img src="docs/team.png" width="780" alt="All four turtles on the opening beach with the two-row HUD">

*Web version · Веб-версия*

[Русский](#ru)　•　[Build & test](#build)

</div>

## Couch co-op on NES

[FCEUX · 0.2.3 · Скриншоты](docs/fceux.md) · [Sprite tests · Проверка спрайтов](docs/sprites.md) — v0.2.2 reduces priority flicker. Crowded scanlines can still hide parts of a character.

Pick **3 PLAYERS** or **4 PLAYERS** from the title screen. All four turtles share the original playfield. Each player gets a portrait, name, health bar and life counter in the bottom panel. The mod keeps each turtle assigned to the same player after a respawn.

| Edition | Language | Download |
| --- | --- | --- |
| USA | English | [USA ROM](https://github.com/Carter54git/TMNT3-The-Manhattan-Project-4-Players-Mod/releases/latest/download/TMNT-III-4P-USA-alpha2.nes) |
| New Shedevr | Русский | [RU ROM](https://github.com/Carter54git/TMNT3-The-Manhattan-Project-4-Players-Mod/releases/latest/download/TMNT-III-4P-RU-alpha2.nes) |

1. For 3–4 players, enable **NES Four Score** in your emulator or use compatible hardware. One or two players can use standard controllers.
2. Map each pad separately. Power on the game, press **Select** to choose the player count and **Start** to confirm. Avoid loading states from older builds.
3. Choose the first two turtles. The remaining turtles join automatically.

### <a id="ru"></a>Игра на одном экране

Скачайте [русскую версию](https://github.com/Carter54git/TMNT3-The-Manhattan-Project-4-Players-Mod/releases/latest/download/TMNT-III-4P-RU-alpha2.nes). Для троих и четверых включите **NES Four Score** и назначьте каждому игроку отдельный геймпад. Вдвоём можно играть без адаптера.

Запустите ROM с начала. Кнопкой **Select** выберите число игроков и нажмите **Start**. Первые два игрока выбирают черепашек, остальные получают свободных героев. После потери жизни каждый возвращается своим персонажем.

В [архиве релиза](https://github.com/Carter54git/TMNT3-The-Manhattan-Project-4-Players-Mod/releases/latest) есть обе ROM, исходники мода, журнал прохождений и HTML-отчёт со скриншотами. На обычной NES при пересечении персонажей часть спрайтов может исчезать из-за аппаратного ограничения.

### <a id="build"></a>Build & test

Use Python 3 and a clean checkout. Place one original .nes file per directory. The builder expects these exact inputs (SHA-256).

| Directory | Source | SHA-256 |
| --- | --- | --- |
| roms/us | USA | 58631128884e7d5066c84eb2e1b9aa18d84c00ff562f8c38a6a0708a1a92b3da |
| roms/ru | New Shedevr 04.08.2004 | be4bd46d9ed34d011c7bc7a68e825233c04383800e8f85d0c2aa51f4ef126a93 |

~~~sh
python -m pip install -r requirements.txt
python build.py
~~~

[build.py](build.py) assembles the 6502 routines and writes r29-us.nes and r29-ru.nes. The campaign runner uses Windows x64 Python and an external FCEUmm core at fce21/fceumm_libretro.dll. Run these commands in order from the repository root with assertions enabled.

~~~sh
python campaign.py
python validate.py
python battle.py
python endings.py
python roster.py
python hudcheck.py
python pack.py
~~~

The four parallel runs use separate save-state directories (run29ru3, run29ru4, run29us3, run29us4). Use a fresh directory for each campaign. The bot refills lives and skips dialogue. It samples the roster every 12 active frames and checks all 15 section exits and 13 boss encounters, including a rematch. FCEUmm runs with the sprite limit disabled. Real NES hardware can still show sprite dropout.

---

Unofficial fan modification. Original game by Konami. Russian translation by New Shedevr. All original characters and artwork belong to their respective owners.
