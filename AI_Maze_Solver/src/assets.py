# ============================================================
# assets.py - draws the 16x16 pixel-art images with Pygame
# Each image is saved as a PNG in assets/ the first time the game runs.
# You can replace any PNG with your own art (same name, 16x16).
# To redraw everything, delete the PNG files in assets/.
# ============================================================
import os
import random
import pygame
import settings as cfg

# ---------- Colour palette ----------
GRASS = (62, 134, 62)
GRASS_DARK = (38, 100, 52)
GRASS_LIGHT = (98, 172, 76)
FOREST_FLOOR = (28, 74, 46)
DIRT = (160, 112, 64)
DIRT_DARK = (126, 84, 48)
DIRT_LIGHT = (196, 150, 94)
LEAF_DARK = (24, 82, 44)
LEAF = (44, 132, 60)
LEAF_LIGHT = (92, 184, 86)
TRUNK = (104, 66, 40)
TRUNK_DARK = (74, 44, 30)
STONE = (138, 142, 156)
STONE_DARK = (88, 92, 110)
STONE_LIGHT = (192, 196, 208)
MOSS = (84, 144, 72)
OUTLINE = (26, 22, 38)
RED = (206, 56, 56)
GOLD = (244, 198, 66)
GOLD_DARK = (176, 128, 40)
BLUE = (70, 100, 190)
STEEL = (170, 180, 200)
STEEL_DARK = (106, 116, 146)
STEEL_LIGHT = (226, 234, 248)
BLADE = (236, 240, 250)
CAPE = (160, 34, 48)
BELT = (112, 72, 40)


# ---------- Small drawing helpers ----------
def new_surface():
    return pygame.Surface((16, 16), pygame.SRCALPHA)


def rect(s, color, x, y, w, h):
    pygame.draw.rect(s, color, (x, y, w, h))


def dot(s, color, x, y):
    if 0 <= x < 16 and 0 <= y < 16:
        s.set_at((x, y), color)


# Add a dark outline around the opaque pixels of a sprite
def add_outline(sprite, color=OUTLINE):
    out = sprite.copy()
    for x in range(16):
        for y in range(16):
            if sprite.get_at((x, y)).a == 0:
                for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    nx, ny = x + dx, y + dy
                    if 0 <= nx < 16 and 0 <= ny < 16 and sprite.get_at((nx, ny)).a > 0:
                        out.set_at((x, y), color)
                        break
    return out


# ---------- Ground tiles ----------
def make_grass(seed):
    s = new_surface()
    s.fill(GRASS)
    rng = random.Random(seed)
    for _ in range(16):
        dot(s, rng.choice([GRASS_DARK, GRASS_LIGHT]), rng.randrange(16), rng.randrange(16))
    for _ in range(3):
        x, y = rng.randrange(1, 15), rng.randrange(2, 15)
        dot(s, GRASS_LIGHT, x, y)
        dot(s, GRASS_LIGHT, x, y - 1)
    return s


def make_path(seed):
    s = new_surface()
    s.fill(DIRT)
    rng = random.Random(seed)
    for _ in range(18):
        dot(s, rng.choice([DIRT_DARK, DIRT_LIGHT]), rng.randrange(16), rng.randrange(16))
    for _ in range(2):                       # small pebbles
        x, y = rng.randrange(1, 14), rng.randrange(1, 14)
        rect(s, STONE_DARK, x, y, 2, 1)
        dot(s, STONE_LIGHT, x, y)
    return s


# ---------- Blocking tiles (the knight cannot walk through these) ----------
def make_tree(variant):
    s = new_surface()
    s.fill(FOREST_FLOOR)
    rng = random.Random(variant)
    for _ in range(8):
        dot(s, GRASS_DARK, rng.randrange(16), rng.randrange(16))
    rect(s, TRUNK, 7, 11, 2, 5)
    rect(s, TRUNK_DARK, 8, 11, 1, 5)
    if variant % 2 == 0:                     # round oak tree
        pygame.draw.circle(s, LEAF_DARK, (8, 7), 7)
        pygame.draw.circle(s, LEAF, (8, 6), 6)
        pygame.draw.circle(s, LEAF_LIGHT, (6, 4), 3)
        for _ in range(7):
            dot(s, LEAF_DARK, rng.randrange(3, 13), rng.randrange(6, 12))
        dot(s, STEEL_LIGHT, 5, 3)
    else:                                    # pine tree
        for i, w in enumerate((6, 10, 14)):
            y = 1 + i * 4
            pygame.draw.polygon(s, LEAF_DARK, [(8, y), (8 - w // 2, y + 6), (8 + w // 2, y + 6)])
            pygame.draw.polygon(s, LEAF, [(8, y + 1), (8 - w // 2 + 1, y + 5), (8, y + 5)])
    return s


def make_bush(variant):
    s = new_surface()
    s.fill(FOREST_FLOOR)
    rng = random.Random(variant)
    for _ in range(6):
        dot(s, GRASS_DARK, rng.randrange(16), rng.randrange(16))
    pygame.draw.circle(s, LEAF_DARK, (5, 10), 5)
    pygame.draw.circle(s, LEAF_DARK, (11, 10), 5)
    pygame.draw.circle(s, LEAF, (8, 8), 5)
    pygame.draw.circle(s, LEAF_LIGHT, (6, 6), 2)
    for _ in range(4):
        dot(s, RED, rng.randrange(4, 12), rng.randrange(6, 13))
    return s


def make_rock(variant):
    s = new_surface()
    s.fill(FOREST_FLOOR)
    rng = random.Random(variant)
    for _ in range(6):
        dot(s, GRASS_DARK, rng.randrange(16), rng.randrange(16))
    pygame.draw.ellipse(s, STONE_DARK, (1, 5, 14, 10))
    pygame.draw.ellipse(s, STONE, (2, 4, 11, 9))
    pygame.draw.ellipse(s, STONE_LIGHT, (4, 5, 4, 3))
    rect(s, MOSS, 9, 11, 4, 2)
    return s


def make_log(variant):
    s = new_surface()
    s.fill(FOREST_FLOOR)
    rect(s, TRUNK_DARK, 1, 7, 14, 7)
    rect(s, TRUNK, 1, 6, 14, 6)
    for x in (4, 8, 12):
        rect(s, TRUNK_DARK, x, 7, 1, 4)
    pygame.draw.circle(s, DIRT_LIGHT, (2, 9), 3)
    pygame.draw.circle(s, DIRT_DARK, (2, 9), 1)
    rect(s, MOSS, 7, 5, 5, 2)
    return s


def make_ruin(variant):
    s = new_surface()
    s.fill(FOREST_FLOOR)
    rect(s, STONE_DARK, 3, 4, 10, 11)
    rect(s, STONE, 3, 4, 9, 10)
    rect(s, STONE_LIGHT, 2, 2, 12, 3)
    for y in (7, 10, 13):                    # brick lines
        rect(s, STONE_DARK, 3, y, 10, 1)
    rect(s, STONE_DARK, 7, 5, 1, 2)
    rect(s, STONE_DARK, 5, 8, 1, 2)
    rect(s, STONE_DARK, 10, 11, 1, 2)
    rect(s, MOSS, 3, 11, 4, 3)
    rect(s, MOSS, 10, 4, 3, 2)
    return s


# ---------- Decorations (drawn on top of path tiles, not blocking) ----------
def make_flowers(variant):
    s = new_surface()
    rng = random.Random(variant)
    colors = [(240, 90, 120), (250, 220, 80), (240, 240, 250), (150, 120, 240)]
    for _ in range(3):
        x, y = rng.randrange(1, 14), rng.randrange(2, 13)
        color = rng.choice(colors)
        dot(s, GRASS_DARK, x, y + 1)
        dot(s, GRASS_DARK, x, y + 2)
        dot(s, color, x, y)
        dot(s, color, x + 1, y)
        dot(s, GOLD, x, y)
    return add_outline(s, (60, 80, 40))


def make_mushroom(variant):
    s = new_surface()
    rect(s, STEEL_LIGHT, 7, 10, 2, 3)
    rect(s, RED, 5, 8, 6, 3)
    dot(s, STEEL_LIGHT, 6, 9)
    dot(s, STEEL_LIGHT, 9, 8)
    return add_outline(s)


# ---------- Start marker and treasure chest ----------
def make_start():
    s = new_surface()
    pygame.draw.circle(s, STONE_DARK, (8, 8), 7, 2)
    pygame.draw.circle(s, (120, 190, 255), (8, 8), 5, 1)
    for x, y in ((8, 5), (6, 8), (10, 8), (8, 11), (8, 8)):
        dot(s, (190, 230, 255), x, y)
    return s


def make_chest():
    s = new_surface()
    rect(s, BELT, 2, 7, 12, 8)                     # body
    rect(s, TRUNK, 3, 8, 10, 6)
    rect(s, TRUNK, 2, 4, 12, 4)                    # lid
    rect(s, (140, 90, 50), 3, 4, 10, 2)
    rect(s, GOLD, 2, 7, 12, 1)                     # gold bands
    rect(s, GOLD, 4, 4, 2, 10)
    rect(s, GOLD, 10, 4, 2, 10)
    rect(s, GOLD_DARK, 7, 8, 2, 3)                 # lock
    dot(s, STEEL_LIGHT, 7, 9)
    dot(s, GOLD, 3, 5)
    return add_outline(s)


# ---------- The knight (4 directions x 4 walking frames) ----------
def make_knight(direction, frame):
    s = new_surface()
    leg_lift = {0: 0, 1: 1, 2: 0, 3: -1}[frame]    # which leg is raised
    oy = -1 if frame in (1, 3) else 0              # body bobs up while walking

    if direction in ("down", "up"):
        # legs
        left_len = 3 if leg_lift == 1 else 4
        right_len = 3 if leg_lift == -1 else 4
        rect(s, STEEL_DARK, 5, 11, 2, left_len)
        rect(s, STEEL_DARK, 9, 11, 2, right_len)
        rect(s, BELT, 5, 11 + left_len - 1, 2, 1)
        rect(s, BELT, 9, 11 + right_len - 1, 2, 1)
        # body
        if direction == "down":
            rect(s, STEEL, 4, 7 + oy, 8, 5)
            rect(s, STEEL_DARK, 4, 10 + oy, 8, 2)
            rect(s, GOLD, 7, 8 + oy, 2, 2)
        else:                                      # back view: red cape
            rect(s, CAPE, 4, 7 + oy, 8, 6)
            rect(s, (120, 24, 36), 4, 11 + oy, 8, 2)
        rect(s, BELT, 4, 11 + oy, 8, 1)
        rect(s, STEEL_LIGHT, 3, 7 + oy, 2, 3)      # shoulders
        rect(s, STEEL_LIGHT, 11, 7 + oy, 2, 3)
        # helmet
        rect(s, STEEL, 5, 2 + oy, 6, 5)
        rect(s, STEEL_LIGHT, 5, 2 + oy, 6, 1)
        rect(s, STEEL_DARK, 5, 6 + oy, 6, 1)
        if direction == "down":
            rect(s, OUTLINE, 6, 4 + oy, 4, 2)      # visor
            dot(s, (255, 230, 120), 7, 5 + oy)
            dot(s, (255, 230, 120), 9, 5 + oy)
        else:
            rect(s, STEEL_LIGHT, 7, 2 + oy, 2, 4)
        rect(s, RED, 7, 0 + oy, 2, 2)              # plume
        # sword (left side) and shield (right side)
        rect(s, GOLD, 1, 9 + oy, 3, 1)
        rect(s, BLADE, 2, 10 + oy, 1, 5)
        dot(s, GOLD, 2, 8 + oy)
        rect(s, BLUE, 12, 9 + oy, 3, 4)
        rect(s, GOLD, 13, 10 + oy, 1, 2)
        if direction == "up":
            s = pygame.transform.flip(s, True, False)
    else:
        # side view facing right
        xa, xb = 6 + leg_lift, 7 - leg_lift
        rect(s, STEEL_DARK, xa, 11, 2, 4)
        rect(s, STEEL, xb, 11, 2, 4)
        rect(s, BELT, xa, 14, 3, 1)
        rect(s, BELT, xb, 14, 3, 1)
        rect(s, CAPE, 3, 7 + oy, 3, 6)             # cape trailing behind
        rect(s, STEEL, 5, 7 + oy, 6, 5)
        rect(s, STEEL_DARK, 5, 10 + oy, 6, 2)
        rect(s, BELT, 5, 11 + oy, 6, 1)
        rect(s, GOLD, 8, 8 + oy, 2, 2)
        rect(s, STEEL, 5, 2 + oy, 6, 5)            # helmet
        rect(s, STEEL_LIGHT, 5, 2 + oy, 6, 1)
        rect(s, STEEL_DARK, 5, 6 + oy, 6, 1)
        rect(s, OUTLINE, 9, 4 + oy, 2, 2)          # visor
        dot(s, (255, 230, 120), 10, 5 + oy)
        rect(s, RED, 4, 1 + oy, 3, 2)              # plume
        rect(s, STEEL_LIGHT, 10, 8 + oy, 2, 2)     # arm
        rect(s, GOLD, 11, 9 + oy, 3, 1)            # sword
        rect(s, BLADE, 13, 3 + oy, 1, 6)
        if direction == "left":
            s = pygame.transform.flip(s, True, False)
    return add_outline(s)


# ---------- Loading ----------
# Load a PNG from assets/. If it does not exist, draw it and save it first.
def get_image(folder, name, maker):
    path = os.path.join(cfg.ASSETS_DIR, folder, name + ".png")
    if os.path.exists(path):
        return pygame.image.load(path).convert_alpha()
    image = maker()
    os.makedirs(os.path.dirname(path), exist_ok=True)
    pygame.image.save(image, path)
    return image.convert_alpha()


# Nearest-neighbour scaling keeps the pixels sharp
def scale(image):
    return pygame.transform.scale(image, (cfg.TILE, cfg.TILE))


# Load every image the game needs. Needs the display to be created first.
def load_assets():
    a = {"path": [], "tree": [], "bush": [], "rock": [], "log": [], "ruin": [],
         "flowers": [], "mushroom": [], "knight": {}}
    for i in range(3):
        a["path"].append(scale(get_image("tiles", f"path_{i}", lambda i=i: make_path(i))))
    for i in range(2):
        a["tree"].append(scale(get_image("tiles", f"tree_{i}", lambda i=i: make_tree(i))))
        a["bush"].append(scale(get_image("tiles", f"bush_{i}", lambda i=i: make_bush(i))))
        a["rock"].append(scale(get_image("tiles", f"rock_{i}", lambda i=i: make_rock(i))))
    a["log"].append(scale(get_image("tiles", "log_0", lambda: make_log(0))))
    a["ruin"].append(scale(get_image("tiles", "ruin_0", lambda: make_ruin(0))))
    a["grass"] = scale(get_image("tiles", "grass_0", lambda: make_grass(0)))
    for i in range(3):
        a["flowers"].append(scale(get_image("environment", f"flowers_{i}", lambda i=i: make_flowers(i))))
    a["mushroom"].append(scale(get_image("environment", "mushroom_0", lambda: make_mushroom(0))))
    a["start"] = scale(get_image("environment", "start", make_start))
    a["chest"] = scale(get_image("environment", "chest", make_chest))
    for d in cfg.ACTION_NAMES:
        a["knight"][d] = [
            scale(get_image("characters", f"knight_{d}_{f}", lambda d=d, f=f: make_knight(d, f)))
            for f in range(4)
        ]
    return a
