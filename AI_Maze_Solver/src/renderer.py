# ============================================================
# renderer.py - everything that is drawn on the screen
# ============================================================
import math
import random
import pygame
import settings as cfg
from assets import load_assets


class Renderer:
    def __init__(self, screen, grid, start, goal):
        self.screen = screen
        self.grid, self.start, self.goal = grid, start, goal
        self.assets = load_assets()
        self.font = pygame.font.SysFont("consolas,couriernew,monospace", 18)
        self.font_small = pygame.font.SysFont("consolas,couriernew,monospace", 14)
        self.font_title = pygame.font.SysFont("consolas,couriernew,monospace", 24, bold=True)
        self.map_surface = self.build_map()
        self.vignette = self.build_vignette()
        self.q_tile = pygame.Surface((cfg.TILE, cfg.TILE), pygame.SRCALPHA)

    # ---------- Map ----------
    # Pick a blocking image (tree, bush, rock...) for a blocked tile
    def blocked_image(self, r, c):
        rng = random.Random(r * 100 + c)
        border = r in (0, cfg.GRID_ROWS - 1) or c in (0, cfg.GRID_COLS - 1)
        x = rng.random()
        a = self.assets
        if border:
            kind = "tree" if x < 0.85 else "bush"
        elif x < 0.45:
            kind = "tree"
        elif x < 0.65:
            kind = "bush"
        elif x < 0.78:
            kind = "rock"
        elif x < 0.90:
            kind = "log"
        else:
            kind = "ruin"
        return rng.choice(a[kind])

    # Draw the whole forest once (it never changes), so each frame is fast
    def build_map(self):
        surf = pygame.Surface((cfg.MAP_WIDTH, cfg.MAP_HEIGHT))
        a = self.assets
        shadow = pygame.Surface((cfg.TILE, 8), pygame.SRCALPHA)
        shadow.fill((10, 20, 20, 90))
        for r in range(cfg.GRID_ROWS):
            for c in range(cfg.GRID_COLS):
                rng = random.Random(r * 1000 + c)
                pos = (c * cfg.TILE, r * cfg.TILE)
                if self.grid[r, c] == 1:
                    surf.blit(self.blocked_image(r, c), pos)
                    continue
                surf.blit(rng.choice(a["path"]), pos)
                if self.grid[r - 1, c] == 1:                 # soft shadow under trees
                    surf.blit(shadow, pos)
                if (r, c) not in (self.start, self.goal):
                    x = rng.random()
                    if x < 0.12:
                        surf.blit(rng.choice(a["flowers"]), pos)
                    elif x < 0.17:
                        surf.blit(a["mushroom"][0], pos)
        sr, sc = self.start
        surf.blit(a["start"], (sc * cfg.TILE, sr * cfg.TILE))
        return surf

    # Dark forest atmosphere: darker corners and a slight blue-green tint
    def build_vignette(self):
        w, h = 57, 45
        small = pygame.Surface((w, h), pygame.SRCALPHA)
        for x in range(w):
            for y in range(h):
                dx, dy = (x - w / 2) / (w / 2), (y - h / 2) / (h / 2)
                d = math.sqrt(dx * dx + dy * dy)
                alpha = 40 + int(max(0.0, d - 0.5) * 150)
                small.set_at((x, y), (8, 16, 28, min(alpha, 190)))
        return pygame.transform.smoothscale(small, (cfg.MAP_WIDTH, cfg.MAP_HEIGHT))

    # Draw the map, the treasure, the optional Q-value overlay
    def draw_map(self, agent, show_q, time):
        self.screen.blit(self.map_surface, (0, 0))
        if show_q:
            self.draw_q_overlay(agent)
        self.draw_goal(time)

    # Treasure chest with small sparkles
    def draw_goal(self, time):
        gr, gc = self.goal
        x, y = gc * cfg.TILE, gr * cfg.TILE
        bob = int(math.sin(time * 3) * 2)
        self.screen.blit(self.assets["chest"], (x, y + bob))
        for i in range(3):
            phase = (time * 1.5 + i / 3) % 1.0
            sx = x + 8 + i * 16 + int(math.sin(i * 5 + time) * 4)
            sy = y + 4 - int(phase * 8)
            size = 3 if phase < 0.5 else 2
            pygame.draw.line(self.screen, (255, 245, 170), (sx - size, sy), (sx + size, sy), 2)
            pygame.draw.line(self.screen, (255, 245, 170), (sx, sy - size), (sx, sy + size), 2)

    # Colour each path tile by its best Q-value and draw the best action as an arrow
    def draw_q_overlay(self, agent):
        best = agent.q_table.max(axis=2)
        walkable = self.grid == 0
        values = best[walkable]
        low, high = float(values.min()), float(values.max())
        if high - low < 1e-9:
            return
        for r in range(cfg.GRID_ROWS):
            for c in range(cfg.GRID_COLS):
                if not walkable[r, c] or not agent.q_table[r, c].any():
                    continue
                t = (best[r, c] - low) / (high - low)
                self.q_tile.fill((int(220 * (1 - t)), int(200 * t), 60, 110))
                x, y = c * cfg.TILE, r * cfg.TILE
                self.screen.blit(self.q_tile, (x, y))
                dr, dc = cfg.ACTIONS[int(agent.q_table[r, c].argmax())]
                cx, cy = x + cfg.TILE // 2, y + cfg.TILE // 2
                px, py = -dr, dc
                tip = (cx + dc * 12, cy + dr * 12)
                b1 = (cx - dc * 6 + px * 7, cy - dr * 6 + py * 7)
                b2 = (cx - dc * 6 - px * 7, cy - dr * 6 - py * 7)
                pygame.draw.polygon(self.screen, (255, 255, 255), [tip, b1, b2])

    # ---------- Knight ----------
    # (row, col) are floats so the knight can slide between tiles
    def draw_knight(self, row, col, direction, frame, hit):
        x, y = col * cfg.TILE, row * cfg.TILE
        shadow = pygame.Surface((30, 10), pygame.SRCALPHA)
        pygame.draw.ellipse(shadow, (0, 0, 0, 90), (0, 0, 30, 10))
        self.screen.blit(shadow, (x + 9, y + 38))
        self.screen.blit(self.assets["knight"][direction][frame], (x, y))
        if hit:                                      # red "!" when the knight hits a tree
            text = self.font_title.render("!", True, (255, 70, 70))
            self.screen.blit(text, (x + 20, y - 18))

    def draw_vignette(self):
        self.screen.blit(self.vignette, (0, 0))

    # ---------- Side panel ----------
    def draw_text(self, text, x, y, font=None, color=cfg.TEXT):
        font = font or self.font
        self.screen.blit(font.render(text, True, color), (x, y))

    def draw_panel(self, stats, agent, episode_reward, steps, mode, speed, message, buttons, active, mouse):
        x0 = cfg.MAP_WIDTH
        pygame.draw.rect(self.screen, cfg.PANEL_BG, (x0, 0, cfg.PANEL_WIDTH, cfg.WINDOW_HEIGHT))
        pygame.draw.line(self.screen, cfg.PANEL_LINE, (x0, 0), (x0, cfg.WINDOW_HEIGHT), 2)
        self.draw_text("AI MAZE SOLVER", x0 + 15, 10, self.font_title, cfg.GOLD)
        self.draw_text("Q-Learning knight  |  " + mode.upper(), x0 + 15, 40, self.font_small, cfg.TEXT_DIM)

        lines = [
            ("Episode", f"{stats.episodes + 1}"),
            ("Steps", f"{steps} / {cfg.MAX_STEPS}"),
            ("Reward", f"{episode_reward:.2f}"),
            ("Avg reward", f"{stats.average_reward():.2f}"),
            ("Success rate", f"{stats.success_rate() * 100:.0f}%"),
            ("Successes", f"{stats.total_successes}"),
            ("Epsilon", f"{agent.epsilon:.3f}"),
        ]
        y = 64
        for label, value in lines:
            self.draw_text(label, x0 + 15, y, color=cfg.TEXT_DIM)
            self.draw_text(value, x0 + 175, y)
            y += 22

        self.draw_chart(pygame.Rect(x0 + 15, 245, cfg.PANEL_WIDTH - 30, 130), stats)
        self.draw_buttons(buttons, active, mouse)
        self.draw_text(f"Speed: {speed} steps/s", x0 + 185, 568, self.font_small, cfg.TEXT_DIM)
        self.draw_text(message[:40], x0 + 15, 660, self.font_small, cfg.GOLD)
        self.draw_text(message[40:80], x0 + 15, 678, self.font_small, cfg.GOLD)

    # Learning curve: moving average of the episode reward
    def draw_chart(self, area, stats):
        pygame.draw.rect(self.screen, (14, 18, 24), area)
        pygame.draw.rect(self.screen, cfg.PANEL_LINE, area, 1)
        self.draw_text("Learning curve (avg reward)", area.x + 5, area.y - 18, self.font_small, cfg.TEXT_DIM)
        values = stats.moving_average()
        if len(values) < 2:
            self.draw_text("train to see progress", area.x + 60, area.centery - 8, self.font_small, cfg.TEXT_DIM)
            return
        low, high = min(values), max(values)
        if high - low < 1e-6:
            high = low + 1
        n = len(values)
        step = max(1, n // (area.width - 10))                # draw at most one point per pixel
        points = []
        for i in range(0, n, step):
            px = area.x + 5 + int(i / (n - 1) * (area.width - 10))
            py = area.bottom - 5 - int((values[i] - low) / (high - low) * (area.height - 10))
            points.append((px, py))
        if len(points) > 1:
            pygame.draw.lines(self.screen, (90, 200, 120), False, points, 2)
        self.draw_text(f"{high:.1f}", area.x + 4, area.y + 2, self.font_small, cfg.TEXT_DIM)
        self.draw_text(f"{low:.1f}", area.x + 4, area.bottom - 16, self.font_small, cfg.TEXT_DIM)

    def draw_buttons(self, buttons, active, mouse):
        for b in buttons:
            if b["name"] in active:
                color = cfg.BUTTON_ACTIVE
            elif b["rect"].collidepoint(mouse):
                color = cfg.BUTTON_HOVER
            else:
                color = cfg.BUTTON
            pygame.draw.rect(self.screen, color, b["rect"], border_radius=6)
            pygame.draw.rect(self.screen, cfg.PANEL_LINE, b["rect"], 1, border_radius=6)
            text = self.font.render(b["label"], True, cfg.TEXT)
            self.screen.blit(text, text.get_rect(center=b["rect"].center))
