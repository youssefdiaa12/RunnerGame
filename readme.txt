Night Runner
============

A Pygame Zero endless runner game.

HOW TO RUN
----------
1. Install Python 3.10+ (https://www.python.org/)
2. Install Pygame Zero:
       pip install pgzero
3. Run the game from the project folder:
       python -m pgzero main.py

CONTROLS
--------
SPACE or UP ARROW   – Jump (double-jump is allowed)
ESC                 – Return to main menu
Mouse click         – Navigate menus

HOW TO PLAY
-----------
- Your hero runs automatically. Collect coins and survive.
- Avoid the GREEN SLIMES on the ground and the PURPLE BATS in the air.
- After a collision you have 2 seconds of invincibility (hero blinks).
- You have 3 lives (hearts shown top-left).
- The game speeds up over time.
- Reach a score of 1000 to WIN.

LIBRARIES USED
--------------
  pgzero      – Pygame Zero (game framework, replaces raw pygame)
  math        – Standard library (sine waves for physics & animation)
  random      – Standard library (enemy and coin spawning)
  pygame.Rect – Only the Rect class is imported from pygame (allowed exception)
  pillow      – Used ONLY during asset generation (generate_assets.py), NOT in
                the game itself. All generated assets are pre-built .png/.wav
                files that ship with the project.

PROJECT STRUCTURE
-----------------
  main.py               – Game source code (only file you need to run)
  images/               – Sprite sheets and backgrounds (PNG)
      hero_sheet.png    – 6 run frames + 4 idle frames (48×48 each)
      slime_sheet.png   – Ground enemy sprite sheet
      bat_sheet.png     – Flying enemy sprite sheet
      coin_sheet.png    – Rotating coin animation (6 frames)
      background.png    – Night sky background
      ground.png        – Ground platform strip
      heart.png         – Life / HUD icon
  sounds/               – Sound effects (WAV)
      jump.wav          – Jump sound
      hit.wav           – Collision / damage sound
      coin.wav          – Coin collection chime
      gameover.wav      – Game over sting
      win.wav           – Victory sound
  music/                – Background music (WAV)
      theme.wav         – Looping background music
  generate_assets.py    – Helper script that regenerated all assets (optional)
  readme.txt            – This file

NOTES
-----
- All code is original and written for this project.
- OOP is used throughout: Hero, Slime, Bat, Coin, Button, SpriteAnimator classes.
- SpriteAnimator handles all sprite-sheet slicing and frame cycling.
- Enemies patrol within a defined area (Slime: ground patrol ±80 px,
  Bat: horizontal ±80 px + vertical ±60 px sine-wave flight).
- Variable names follow PEP 8 conventions.
