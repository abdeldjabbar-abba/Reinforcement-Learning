# ============================================================
# game.py - main loop, buttons and the training logic
# ============================================================
import os
import sys
import numpy as np
import pygame
import settings as cfg
from maze import load_maze, is_solvable
from environment import MazeEnv
from q_learning import QLearningAgent
from stats import Statistics
from renderer import Renderer


# Create the list of buttons (two columns) for the side panel
def build_buttons():
    layout = [
        ("train", "Train", 0, 0), ("pause", "Pause", 1, 0),
        ("step", "Step", 0, 1), ("restart", "Restart Episode", 1, 1),
        ("reset", "Reset Learning", 0, 2), ("play", "Play Best Route", 1, 2),
        ("save", "Save Q-Table", 0, 3), ("load", "Load Q-Table", 1, 3),
        ("showq", "Show Q-Values", 0, 4),
        ("speed_down", "Speed -", 0, 5), ("speed_up", "Speed +", 1, 5),
    ]
    buttons = []
    for name, label, col, row in layout:
        rect = pygame.Rect(cfg.MAP_WIDTH + 15 + col * 170, 392 + row * 42, 160, 36)
        buttons.append({"name": name, "label": label, "rect": rect})
    return buttons


class Game:
    def __init__(self):
        pygame.init()
        pygame.display.set_caption("AI Maze Solver - Q-Learning")
        self.screen = pygame.display.set_mode((cfg.WINDOW_WIDTH, cfg.WINDOW_HEIGHT))
        self.clock = pygame.time.Clock()

        # Maze, environment, agent, statistics
        self.grid, self.start, self.goal = load_maze()
        if not is_solvable(self.grid, self.start, self.goal):
            raise RuntimeError("The maze has no path from the start to the goal!")
        self.env = MazeEnv(self.grid, self.start, self.goal)
        self.agent = QLearningAgent(*self.grid.shape)
        self.stats = Statistics()
        self.renderer = Renderer(self.screen, self.grid, self.start, self.goal)
        self.buttons = build_buttons()

        # Game state
        self.mode = "idle"              # idle, training, paused, playing
        self.resume_mode = "training"   # what "Resume" continues
        self.speed_index = cfg.DEFAULT_SPEED_INDEX
        self.step_carry = 0.0           # fractional steps left over between frames
        self.show_q = False
        self.message = "Press Train to start learning"
        self.time = 0.0

        # Current episode
        self.state = self.env.reset()
        self.episode_reward = 0.0
        self.episode_over = False
        self.hit_timer = 0.0

        # Knight drawing (float row/col so it can slide)
        self.knight_pos = [float(self.start[0]), float(self.start[1])]
        self.direction = "down"
        self.walk_time = 0.0
        self.walking = False

    # ---------- Learning logic ----------
    # Start a new episode from the start tile (the Q-Table is kept)
    def new_episode(self):
        self.state = self.env.reset()
        self.episode_reward = 0.0
        self.episode_over = False

    # One training step: observe, act, get reward, update the Q-Table
    def training_step(self):
        if self.episode_over:
            self.new_episode()
        state = self.state
        action = self.agent.choose_action(state)
        next_state, reward, done, info = self.env.step(action)
        self.agent.update(state, action, reward, next_state, info["reached"])
        self.after_step(next_state, reward, action, info)
        if done:
            self.finish_episode(info["reached"])

    # One step of the best route: always pick the greedy action, no learning
    def play_step(self):
        action = self.agent.best_action(self.state)
        next_state, reward, done, info = self.env.step(action)
        self.after_step(next_state, reward, action, info)
        if done:
            self.episode_over = True
            self.mode = "idle"
            if info["reached"]:
                self.message = f"Reached the treasure in {self.env.steps} steps!"
            else:
                self.message = "The route does not reach the goal yet. Train more."

    # Things that happen after every step (training or playing)
    def after_step(self, next_state, reward, action, info):
        self.state = next_state
        self.episode_reward += reward
        self.direction = cfg.ACTION_NAMES[action]
        if info["hit"]:
            self.hit_timer = 0.25

    # Save the episode result, lower epsilon, prepare the next episode
    def finish_episode(self, success):
        self.stats.add_episode(self.episode_reward, self.env.steps, success, self.agent.epsilon)
        self.agent.decay_epsilon()
        self.new_episode()
        if self.stats.episodes >= cfg.MAX_EPISODES:
            self.mode = "idle"
            self.message = "Reached the maximum number of episodes."

    # ---------- Button actions ----------
    def do_action(self, name):
        if name == "train":
            if self.episode_over:
                self.new_episode()
            self.mode = "training"
            self.message = "Training..."
        elif name == "pause":
            if self.mode in ("training", "playing"):
                self.resume_mode = self.mode
                self.mode = "paused"
            elif self.mode == "paused":
                self.mode = self.resume_mode
        elif name == "step":
            if self.mode in ("training", "playing"):
                self.resume_mode = self.mode
                self.mode = "paused"
            self.training_step()
        elif name == "restart":
            self.new_episode()
            self.snap_knight()
            if self.mode == "playing":
                self.mode = "idle"
            self.message = "Episode restarted (learning kept)"
        elif name == "reset":
            self.agent.reset()
            self.stats.reset()
            self.new_episode()
            self.snap_knight()
            self.mode = "idle"
            self.message = "Learning reset. Q-Table is empty."
        elif name == "play":
            self.new_episode()
            self.snap_knight()
            self.mode = "playing"
            self.message = "Following the best route..."
        elif name == "save":
            self.save_progress()
        elif name == "load":
            self.load_progress()
        elif name == "showq":
            self.show_q = not self.show_q
        elif name == "speed_down":
            self.speed_index = max(0, self.speed_index - 1)
        elif name == "speed_up":
            self.speed_index = min(len(cfg.SPEEDS) - 1, self.speed_index + 1)

    # Save Q-Table, rewards CSV and learning curve
    def save_progress(self):
        self.agent.save(cfg.Q_TABLE_PATH)
        self.stats.save_csv(cfg.REWARDS_CSV_PATH)
        self.stats.save_curve(cfg.CURVE_PNG_PATH)
        self.message = "Saved Q-Table and results to results/"

    # Load a saved Q-Table
    def load_progress(self):
        if self.agent.load(cfg.Q_TABLE_PATH):
            self.message = "Q-Table loaded. Try Play Best Route!"
        else:
            self.message = "No saved Q-Table found."

    # Put the drawn knight directly on the current tile
    def snap_knight(self):
        self.knight_pos = [float(self.state[0]), float(self.state[1])]

    # ---------- Update and draw ----------
    # Run as many steps as the chosen speed asks for during this frame
    def update(self, dt):
        self.time += dt
        self.hit_timer = max(0.0, self.hit_timer - dt)
        steps_per_second = cfg.SPEEDS[self.speed_index]

        if self.mode in ("training", "playing"):
            self.step_carry += steps_per_second * dt
            n = min(int(self.step_carry), 400)
            self.step_carry -= int(self.step_carry)
            for _ in range(n):
                if self.mode == "training":
                    self.training_step()
                elif self.mode == "playing":
                    self.play_step()
                else:
                    break

        # Move the drawn knight towards its tile (instantly at high speed)
        target = self.state
        moving = False
        if steps_per_second > 30:
            self.snap_knight()
            moving = self.mode in ("training", "playing")
        else:
            speed = max(8.0, steps_per_second * 1.2) * dt
            for i in range(2):
                diff = target[i] - self.knight_pos[i]
                if abs(diff) > 0.001:
                    moving = True
                    self.knight_pos[i] += max(-speed, min(speed, diff))
        self.walk_time += dt * (12 if moving else 0)

    def draw(self):
        r = self.renderer
        r.draw_map(self.agent, self.show_q, self.time)
        frame = int(self.walk_time) % 4 if self.walk_time > 0 and self.is_walking() else 0
        r.draw_knight(self.knight_pos[0], self.knight_pos[1], self.direction, frame, self.hit_timer > 0)
        r.draw_vignette()
        active = set()
        if self.mode == "training":
            active.add("train")
        if self.mode == "playing":
            active.add("play")
        if self.show_q:
            active.add("showq")
        for b in self.buttons:                      # the Pause button changes its label
            if b["name"] == "pause":
                b["label"] = "Resume" if self.mode == "paused" else "Pause"
        r.draw_panel(self.stats, self.agent, self.episode_reward, self.env.steps, self.mode,
                     cfg.SPEEDS[self.speed_index], self.message, self.buttons, active,
                     pygame.mouse.get_pos())
        pygame.display.flip()

    # True if the knight sprite should show the walking animation
    def is_walking(self):
        if cfg.SPEEDS[self.speed_index] > 30:
            return self.mode in ("training", "playing")
        return any(abs(self.state[i] - self.knight_pos[i]) > 0.001 for i in range(2))

    # ---------- Main loop ----------
    def run(self):
        running = True
        while running:
            dt = self.clock.tick(cfg.FPS) / 1000.0
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
                elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                    for b in self.buttons:
                        if b["rect"].collidepoint(event.pos):
                            self.do_action(b["name"])
                elif event.type == pygame.KEYDOWN and event.key == pygame.K_SPACE:
                    self.do_action("pause")
            self.update(dt)
            self.draw()
        if self.stats.episodes > 0:                 # keep progress when closing the window
            self.save_progress()
        pygame.quit()


# ---------- Training without a window (fast) ----------
# Used for quick experiments:  python main.py --train 1000
def train_headless(episodes):
    grid, start, goal = load_maze()
    env = MazeEnv(grid, start, goal)
    agent = QLearningAgent(*grid.shape)
    stats = Statistics()
    for _ in range(episodes):
        state = env.reset()
        total, done = 0.0, False
        while not done:
            action = agent.choose_action(state)
            next_state, reward, done, info = env.step(action)
            agent.update(state, action, reward, next_state, info["reached"])
            state = next_state
            total += reward
        stats.add_episode(total, env.steps, info["reached"], agent.epsilon)
        agent.decay_epsilon()
    agent.save(cfg.Q_TABLE_PATH)
    stats.save_csv(cfg.REWARDS_CSV_PATH)
    stats.save_curve(cfg.CURVE_PNG_PATH)
    print(f"Trained {episodes} episodes.")
    print(f"Success rate (last {cfg.STATS_WINDOW}): {stats.success_rate() * 100:.0f}%")
    print(f"Average reward (last {cfg.STATS_WINDOW}): {stats.average_reward():.2f}")
    print("Saved to results/")
