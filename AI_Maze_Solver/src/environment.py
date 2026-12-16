# ============================================================
# environment.py - the maze world the agent interacts with
# State = (row, col). Actions = 0 up, 1 down, 2 left, 3 right.
# ============================================================
import settings as cfg


class MazeEnv:
    def __init__(self, grid, start, goal):
        self.grid = grid
        self.start = start
        self.goal = goal
        self.rows, self.cols = grid.shape
        self.pos = start
        self.steps = 0

    # Put the knight back on the start tile and return the first state
    def reset(self):
        self.pos = self.start
        self.steps = 0
        return self.pos

    # True if a tile is inside the map and is not a tree/rock
    def is_walkable(self, r, c):
        return 0 <= r < self.rows and 0 <= c < self.cols and self.grid[r, c] == 0

    # Do one action. Returns: next_state, reward, done, info
    def step(self, action):
        dr, dc = cfg.ACTIONS[action]
        new_r, new_c = self.pos[0] + dr, self.pos[1] + dc
        self.steps += 1
        info = {"hit": False, "reached": False, "timeout": False}

        if self.is_walkable(new_r, new_c):          # normal move
            self.pos = (new_r, new_c)
            reward = cfg.REWARD_STEP
        else:                                       # collision: stay in place
            reward = cfg.REWARD_OBSTACLE
            info["hit"] = True

        done = False
        if self.pos == self.goal:                   # found the treasure
            reward = cfg.REWARD_GOAL
            info["reached"] = True
            done = True
        elif self.steps >= cfg.MAX_STEPS:           # ran out of steps
            reward += cfg.REWARD_TIMEOUT
            info["timeout"] = True
            done = True
        return self.pos, reward, done, info
