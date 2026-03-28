"""
Night Runner – a Pygame Zero endless runner game.
Controls: SPACE or UP to jump (double-jump allowed), ESC returns to menu.
Collect coins, avoid slimes (ground) and bats (air).
Reach a score of 1000 to win!

Run with:  pgzrun main.py
"""
import math
import random
import sys

from pygame import Rect

# ── Window ───────────────────────────────────────────────────────────────────
WIDTH, HEIGHT = 800, 500
TITLE = "Night Runner"
FPS = 60

# ── World constants ───────────────────────────────────────────────────────────
GROUND_Y           = 390
GRAVITY            = 0.6
JUMP_FORCE         = -13.0
SCROLL_SPEED_START = 4.0
SCORE_TO_WIN       = 1000

HERO_W,  HERO_H   = 48, 48
HERO_RUN_FRAMES   = 6
HERO_IDLE_FRAMES  = 4

SLIME_W, SLIME_H  = 40, 40
SLIME_RUN_FRAMES  = 6
SLIME_IDLE_FRAMES = 4

BAT_W,   BAT_H    = 48, 32
BAT_FLY_FRAMES    = 6
BAT_IDLE_FRAMES   = 4

COIN_W,  COIN_H   = 24, 24
COIN_FRAMES       = 6

# ── Game-state enum ───────────────────────────────────────────────────────────
class GameState:
    MENU      = "menu"
    PLAYING   = "playing"
    GAME_OVER = "gameover"
    WIN       = "win"


# ── Module-level mutable state ────────────────────────────────────────────────
state    = GameState.MENU
score    = 0
lives    = 3
speed    = SCROLL_SPEED_START
distance = 0.0
sound_on = True

hero    = None
enemies = []
coins   = []


# ── SpriteAnimator ────────────────────────────────────────────────────────────
class SpriteAnimator:
    """Slices frames from a sprite sheet and advances through them each tick.

    Sheet layout: row 0 = movement/run/fly frames, row 1 = idle frames.
    """

    def __init__(self, sheet_name, frame_w, frame_h,
                 run_count, idle_count, anim_fps=10):
        self._sheet    = images.load(sheet_name)
        self._fw       = frame_w
        self._fh       = frame_h
        self._run_cnt  = run_count
        self._idle_cnt = idle_count
        self._anim_fps = anim_fps
        self._timer    = 0.0
        self._idx      = 0
        self._idle     = False

    def set_idle(self, idle):
        if idle != self._idle:
            self._idle  = idle
            self._timer = 0.0
            self._idx   = 0

    def update(self, dt):
        self._timer += dt * self._anim_fps
        count       = self._idle_cnt if self._idle else self._run_cnt
        self._idx   = int(self._timer) % count

    def current_surface(self):
        col  = self._idx
        row  = 1 if self._idle else 0
        rect = Rect(col * self._fw, row * self._fh, self._fw, self._fh)
        return self._sheet.subsurface(rect)


# ── Hero ──────────────────────────────────────────────────────────────────────
class Hero:
    HB_W = 28
    HB_H = 40

    def __init__(self):
        self.x           = 120.0
        self.y           = float(GROUND_Y - HERO_H)
        self.vy          = 0.0
        self.on_ground   = True
        self.jumps_left  = 2
        self.invincible  = 0.0
        self.anim = SpriteAnimator(
            "hero_sheet", HERO_W, HERO_H,
            HERO_RUN_FRAMES, HERO_IDLE_FRAMES, anim_fps=10)

    def jump(self):
        if self.jumps_left > 0:
            self.vy         = JUMP_FORCE
            self.on_ground  = False
            self.jumps_left -= 1
            if sound_on:
                sounds.jump.play()

    def update(self, dt):
        self.vy += GRAVITY
        self.y  += self.vy
        if self.y >= GROUND_Y - HERO_H:
            self.y          = float(GROUND_Y - HERO_H)
            self.vy         = 0.0
            self.on_ground  = True
            self.jumps_left = 2

        self.anim.set_idle(False)
        self.anim.update(dt)

        if self.invincible > 0:
            self.invincible -= dt

    def hitbox(self):
        ox = (HERO_W - self.HB_W) // 2
        oy = HERO_H - self.HB_H
        return Rect(int(self.x) + ox, int(self.y) + oy, self.HB_W, self.HB_H)

    def draw(self):
        if self.invincible > 0 and int(self.invincible * 8) % 2 == 1:
            return
        screen.blit(self.anim.current_surface(), (int(self.x), int(self.y)))


# ── Enemy base class ──────────────────────────────────────────────────────────
class Enemy:
    def __init__(self, x, y):
        self.x     = float(x)
        self.y     = float(y)
        self.alive = True
        self.anim  = None

    def update(self, dt, scroll):
        raise NotImplementedError

    def hitbox(self):
        raise NotImplementedError

    def draw(self):
        screen.blit(self.anim.current_surface(), (int(self.x), int(self.y)))


# ── Slime ─────────────────────────────────────────────────────────────────────
class Slime(Enemy):
    PATROL = 80.0
    SPEED  = 2.5
    HB_W   = 30
    HB_H   = 28

    def __init__(self, x):
        super().__init__(x, GROUND_Y - SLIME_H)
        self.spawn_x   = float(x)
        self.direction = -1
        self.anim = SpriteAnimator(
            "slime_sheet", SLIME_W, SLIME_H,
            SLIME_RUN_FRAMES, SLIME_IDLE_FRAMES, anim_fps=8)

    def update(self, dt, scroll):
        self.x       -= scroll
        self.spawn_x -= scroll
        local_x       = self.x - self.spawn_x
        if local_x >  self.PATROL:
            self.direction = -1
        elif local_x < -self.PATROL:
            self.direction =  1
        self.x += self.direction * self.SPEED
        self.anim.set_idle(False)
        self.anim.update(dt)
        if self.x + SLIME_W < 0:
            self.alive = False

    def hitbox(self):
        ox = (SLIME_W - self.HB_W) // 2
        oy = SLIME_H - self.HB_H
        return Rect(int(self.x) + ox, int(self.y) + oy, self.HB_W, self.HB_H)


# ── Bat ───────────────────────────────────────────────────────────────────────
class Bat(Enemy):
    PATROL_X = 80.0
    PATROL_Y = 60.0
    SPEED_X  = 1.5
    SPEED_Y  = 1.8
    HB_W     = 32
    HB_H     = 22

    def __init__(self, x, y):
        super().__init__(x, y)
        self.spawn_x  = float(x)
        self.center_y = float(y)
        self.dir_x    = -1
        self.dir_y    =  1
        self.anim = SpriteAnimator(
            "bat_sheet", BAT_W, BAT_H,
            BAT_FLY_FRAMES, BAT_IDLE_FRAMES, anim_fps=10)

    def update(self, dt, scroll):
        self.x       -= scroll
        self.spawn_x -= scroll
        if self.x - self.spawn_x >  self.PATROL_X:
            self.dir_x = -1
        elif self.x - self.spawn_x < -self.PATROL_X:
            self.dir_x =  1
        if self.y - self.center_y >  self.PATROL_Y:
            self.dir_y = -1
        elif self.y - self.center_y < -self.PATROL_Y:
            self.dir_y =  1
        self.x += self.dir_x * self.SPEED_X
        self.y += self.dir_y * self.SPEED_Y
        self.anim.set_idle(False)
        self.anim.update(dt)
        if self.x + BAT_W < 0:
            self.alive = False

    def hitbox(self):
        ox = (BAT_W - self.HB_W) // 2
        oy = (BAT_H - self.HB_H) // 2
        return Rect(int(self.x) + ox, int(self.y) + oy, self.HB_W, self.HB_H)


# ── Coin ──────────────────────────────────────────────────────────────────────
class Coin:
    def __init__(self, x, y):
        self.x      = float(x)
        self.y      = float(y)
        self.alive  = True
        self._timer = 0.0
        self._idx   = 0
        self._sheet = images.load("coin_sheet")

    def update(self, dt, scroll):
        self.x      -= scroll
        self._timer += dt * 8
        self._idx    = int(self._timer) % COIN_FRAMES
        if self.x + COIN_W < 0:
            self.alive = False

    def hitbox(self):
        return Rect(int(self.x), int(self.y), COIN_W, COIN_H)

    def draw(self):
        rect = Rect(self._idx * COIN_W, 0, COIN_W, COIN_H)
        screen.blit(self._sheet.subsurface(rect), (int(self.x), int(self.y)))


# ── Button ────────────────────────────────────────────────────────────────────
class Button:
    def __init__(self, label, cx, cy, w=220, h=50):
        self.label = label
        self.rect  = Rect(cx - w // 2, cy - h // 2, w, h)

    def draw(self, hovered=False):
        fill = (100, 180, 100) if hovered else (50, 110, 50)
        screen.draw.filled_rect(self.rect, fill)
        screen.draw.rect(self.rect, (180, 255, 180))
        screen.draw.text(self.label, center=self.rect.center,
                         fontsize=28, color=(240, 255, 240))

    def contains(self, pos):
        return self.rect.collidepoint(pos)


btn_start = Button("Start Game", WIDTH // 2, 230)
btn_sound = Button("Sound: ON",  WIDTH // 2, 295)
btn_exit  = Button("Exit",       WIDTH // 2, 360)
btn_retry = Button("Retry",      WIDTH // 2, 295)
btn_menu  = Button("Main Menu",  WIDTH // 2, 360)


# ── Spawning ──────────────────────────────────────────────────────────────────
def spawn_slime():
    enemies.append(Slime(x=random.randint(900, 1100)))


def spawn_bat():
    enemies.append(Bat(
        x=random.randint(900, 1100),
        y=random.randint(150, 310)))


def spawn_coins():
    base_x = random.randint(850, 1050)
    base_y = random.choice([GROUND_Y - 60, GROUND_Y - 110, GROUND_Y - 160])
    for i in range(random.randint(3, 6)):
        coins.append(Coin(base_x + i * 32, base_y))


# ── Game reset ────────────────────────────────────────────────────────────────
def start_game():
    global hero, enemies, coins, score, lives, speed, distance, state
    hero     = Hero()
    enemies  = []
    coins    = []
    score    = 0
    lives    = 3
    speed    = SCROLL_SPEED_START
    distance = 0.0
    state    = GameState.PLAYING
    spawn_slime()
    spawn_coins()
    if sound_on:
        music.play("theme")
        music.set_volume(0.4)


# ── pgzero update ─────────────────────────────────────────────────────────────
def update(dt):
    global state, score, lives, speed, distance

    if state != GameState.PLAYING:
        return

    distance += speed
    speed     = SCROLL_SPEED_START + distance / 3000.0

    hero.update(dt)

    if int(distance) % 420 < speed + 1:
        roll = random.random()
        if roll < 0.35:
            spawn_slime()
        elif roll < 0.65:
            spawn_bat()
        else:
            spawn_coins()

    for enemy in enemies:
        enemy.update(dt, speed)
    for coin in coins:
        coin.update(dt, speed)

    if hero.invincible <= 0:
        hero_hb = hero.hitbox()
        for enemy in enemies:
            if enemy.alive and hero_hb.colliderect(enemy.hitbox()):
                lives           -= 1
                hero.invincible  = 2.0
                if sound_on:
                    sounds.hit.play()
                if lives <= 0:
                    state = GameState.GAME_OVER
                    music.stop()
                    if sound_on:
                        sounds.gameover.play()
                break

    hero_hb = hero.hitbox()
    for coin in coins:
        if coin.alive and hero_hb.colliderect(coin.hitbox()):
            coin.alive = False
            score     += 10
            if sound_on:
                sounds.coin.play()

    enemies[:] = [e for e in enemies if e.alive]
    coins[:]   = [c for c in coins   if c.alive]

    score += 1
    if score >= SCORE_TO_WIN and state == GameState.PLAYING:
        state = GameState.WIN
        music.stop()
        if sound_on:
            sounds.win.play()


# ── pgzero draw ───────────────────────────────────────────────────────────────
def draw():
    screen.blit("background", (0, 0))

    if state == GameState.MENU:
        _draw_menu()
        return

    screen.blit("ground", (0, GROUND_Y))

    for coin in coins:
        coin.draw()
    for enemy in enemies:
        enemy.draw()
    if hero:
        hero.draw()

    screen.draw.text(f"Score: {score}",
                     topleft=(10, 10), fontsize=28,
                     color="white", shadow=(1, 1))
    screen.draw.text(f"Goal: {SCORE_TO_WIN}",
                     topright=(WIDTH - 10, 10), fontsize=22,
                     color=(200, 200, 200))
    heart = images.load("heart")
    for i in range(lives):
        screen.blit(heart, (10 + i * 28, 42))

    if state == GameState.GAME_OVER:
        _draw_end_screen("GAME  OVER", (220, 60, 60))
    elif state == GameState.WIN:
        _draw_end_screen("YOU  WIN!", (80, 220, 80))


def _draw_menu():
    panel = Rect(150, 85, 500, 310)
    screen.draw.filled_rect(panel, (10, 10, 40))
    screen.draw.rect(panel, (80, 80, 160))

    screen.draw.text("NIGHT RUNNER",
                     center=(WIDTH // 2, 145),
                     fontsize=54, color=(255, 230, 80), shadow=(2, 2))
    screen.draw.text("Reach 1000 pts to win!   SPACE / UP = jump (x2)",
                     center=(WIDTH // 2, 190),
                     fontsize=17, color=(180, 200, 255))

    import pygame.mouse
    mx, my = pygame.mouse.get_pos()
    btn_start.draw(btn_start.contains((mx, my)))
    btn_sound.label = f"Sound: {'ON' if sound_on else 'OFF'}"
    btn_sound.draw(btn_sound.contains((mx, my)))
    btn_exit.draw(btn_exit.contains((mx, my)))


def _draw_end_screen(title_text, title_color):
    panel = Rect(180, 160, 440, 200)
    screen.draw.filled_rect(panel, (10, 10, 40))
    screen.draw.rect(panel, (80, 80, 160))

    screen.draw.text(title_text,
                     center=(WIDTH // 2, 215),
                     fontsize=52, color=title_color, shadow=(2, 2))
    screen.draw.text(f"Score: {score}",
                     center=(WIDTH // 2, 265),
                     fontsize=28, color="white")

    import pygame.mouse
    mx, my = pygame.mouse.get_pos()
    btn_retry.draw(btn_retry.contains((mx, my)))
    btn_menu.draw(btn_menu.contains((mx, my)))


# ── pgzero event handlers ─────────────────────────────────────────────────────
def on_mouse_down(pos, button):
    global state, sound_on

    if state == GameState.MENU:
        if btn_start.contains(pos):
            start_game()
        elif btn_sound.contains(pos):
            sound_on = not sound_on
            if not sound_on:
                music.stop()
        elif btn_exit.contains(pos):
            sys.exit()

    elif state in (GameState.GAME_OVER, GameState.WIN):
        if btn_retry.contains(pos):
            start_game()
        elif btn_menu.contains(pos):
            state = GameState.MENU
            music.stop()


def on_key_down(key):
    global state
    if state == GameState.PLAYING:
        if key in (keys.SPACE, keys.UP):
            hero.jump()
        elif key == keys.ESCAPE:
            state = GameState.MENU
            music.stop()
