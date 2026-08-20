# Python Chess

A full Pygame chess game with vs Computer / vs Player modes, timers, save/load, and a minimax AI.

## Requirements

- Python 3.10+ (tested on 3.13)
- pygame

## Setup

```bash
cd "Chess Game"
python -m pip install -r requirements.txt
```

## Run

```bash
python main.py
```

### Windows `.exe`

A packaged build is in `dist/PythonChess.exe` (double-click to play; no Python install needed).

To rebuild it:

```bash
python -m pip install pyinstaller
python -m PyInstaller --noconfirm --clean --windowed --onefile --name "PythonChess" --add-data "assets;assets" --hidden-import actions --hidden-import audio --hidden-import constants --hidden-import rules --hidden-import state --hidden-import ui --hidden-import ai main.py
```

The exe appears at `dist/PythonChess.exe`. Saves still go to `saved_game.json` next to the exe.

## Features

- Full rules: castling, en passant, promotion picker, check / checkmate / stalemate
- Play vs AI (Easy / Medium / Hard) or local 2-player
- Chess clock: Off / 5 / 10 / 15 minutes
- Undo, resign, rematch, flip board
- Move list + last-move highlight
- Piece move animation
- Image-based chess pieces (`assets/pieces`)
- Board themes (Wood / Blue / Green)
- Sound effects (toggle in Settings)
- Save / load game (`saved_game.json`)
- Export game as PGN (`game.pgn`)

## Controls

| Action | How |
|--------|-----|
| Select / move | Click a piece, then a highlighted square |
| Promote | Choose Queen, Rook, Bishop, or Knight |
| Undo / Flip / Resign / Rematch | Side panel buttons |
| Save / Load / Export PGN | Side panel buttons |
| Settings | Themes, sound, time control, difficulty |

## Project layout

| File | Purpose |
|------|---------|
| `main.py` | App entry, event loop |
| `constants.py` | Colors, sizes, themes, screens |
| `state.py` | Mutable game state |
| `rules.py` | Chess rules and legal moves |
| `ai.py` | Bot evaluation and search |
| `actions.py` | Moves, undo, clocks, save/load |
| `ui.py` | Drawing and menus |
| `audio.py` | Sound helpers |
| `assets/pieces/` | Chess piece images |

## Notes

- Hard AI searches deeper and may take a moment to move.
- Saved games are stored as `saved_game.json` in this folder.
- PGN exports are written to `game.pgn` in this folder (or next to the `.exe`).
