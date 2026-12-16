# ============================================================
# settings.py - every important constant lives here
# ============================================================
import os

# ---------- Paths ----------
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ASSETS_DIR = os.path.join(BASE_DIR, "assets")
RESULTS_DIR = os.path.join(BASE_DIR, "results")
Q_TABLE_PATH = os.path.join(RESULTS_DIR, "q_table.npz")
REWARDS_CSV_PATH = os.path.join(RESULTS_DIR, "training_rewards.csv")
CURVE_PNG_PATH = os.path.join(RESULTS_DIR, "learning_curve.png")

# ---------- Window and tiles ----------
TILE_SIZE = 16                 # size of one pixel-art tile (in pixels)
SCALE = 3                      # every pixel is drawn 3x bigger (nearest neighbour)
TILE = TILE_SIZE * SCALE       # size of one tile on screen
GRID_ROWS = 15
GRID_COLS = 19
MAP_WIDTH = GRID_COLS * TILE
MAP_HEIGHT = GRID_ROWS * TILE
PANEL_WIDTH = 360              # side panel with statistics and buttons
WINDOW_WIDTH = MAP_WIDTH + PANEL_WIDTH
WINDOW_HEIGHT = MAP_HEIGHT
FPS = 60

# ---------- Q-Learning parameters (easy to modify) ----------
ALPHA = 0.1             # learning rate: how fast new information replaces old
GAMMA = 0.95            # discount factor: how much future rewards matter
EPSILON_START = 1.0     # at first the knight explores completely at random
EPSILON_MIN = 0.05      # the knight always keeps 5% exploration
EPSILON_DECAY = 0.995   # epsilon is multiplied by this after every episode
MAX_STEPS = 200         # step limit per episode
MAX_EPISODES = 3000     # training stops by itself after this many episodes

# ---------- Rewards ----------
REWARD_GOAL = 10.0
REWARD_STEP = -0.04
REWARD_OBSTACLE = -0.3
REWARD_TIMEOUT = -1.0

# ---------- Actions: (row change, column change) ----------
ACTIONS = [(-1, 0), (1, 0), (0, -1), (0, 1)]
ACTION_NAMES = ["up", "down", "left", "right"]

# ---------- Training speed (steps per second) ----------
SPEEDS = [3, 6, 12, 25, 50, 100, 250, 600, 1500, 4000]
DEFAULT_SPEED_INDEX = 2

# ---------- Statistics ----------
STATS_WINDOW = 50       # average reward / success rate use the last 50 episodes

# ---------- Panel colours ----------
PANEL_BG = (22, 26, 34)
PANEL_LINE = (60, 70, 90)
TEXT = (230, 232, 240)
TEXT_DIM = (150, 158, 176)
BUTTON = (44, 54, 76)
BUTTON_HOVER = (66, 82, 116)
BUTTON_ACTIVE = (50, 120, 80)
GOLD = (240, 196, 64)
