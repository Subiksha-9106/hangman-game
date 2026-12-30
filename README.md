# Hangman: Ultimate Word Guessing Game
Python 3 + Pygame. 12 categories, 3 difficulties, hints, scoring, timer, leaderboard, statistics.

## Run in VS Code (Windows)
1. Install Python 3 (tick "Add to PATH") and the VS Code Python extension.
2. Extract the zip, then File > Open Folder > `hangman_game`.
3. Terminal > New Terminal:

       python -m venv .venv
       .venv\Scripts\activate
       pip install -r requirements.txt
       python main.py

If PowerShell blocks activation: `Set-ExecutionPolicy -Scope Process Bypass`.
If pygame fails to install on a very new Python: `pip install pygame-ce`.

## Controls
Click or type A-Z to guess. Esc returns to the menu. Set your name in Settings.

## Notes
Sounds and music are generated in code, so no asset files are needed.
Save files are created in `data/`. Unfinished rounds are not recorded.
