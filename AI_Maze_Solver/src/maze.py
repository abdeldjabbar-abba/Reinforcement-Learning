# ============================================================
# maze.py - the maze layout and the solvability check
# ============================================================
from collections import deque
import numpy as np

# '#' = tree/bush/rock (blocked)   '.' = dirt path   'S' = start   'G' = goal
MAZE_LAYOUT = [
    "###################",
    "#S..#.....#.......#",
    "#.#.#.###.#.#####.#",
    "#.#...#...#.....#.#",
    "#.#####.###.###.#.#",
    "#.....#.....#...#.#",
    "###.#.#.###.#.###.#",
    "#...#...#...#.....#",
    "#.#####.#.#####.###",
    "#.#.....#.#...#...#",
    "#.#.#####.#.#.###.#",
    "#...#.....#.#.....#",
    "#.###.#####.#####.#",
    "#.....#..........G#",
    "###################",
]


# Convert the text layout into a numeric grid (0 = walkable, 1 = blocked)
def load_maze():
    rows, cols = len(MAZE_LAYOUT), len(MAZE_LAYOUT[0])
    grid = np.ones((rows, cols), dtype=int)
    start = goal = None
    for r, line in enumerate(MAZE_LAYOUT):
        for c, ch in enumerate(line):
            if ch != "#":
                grid[r, c] = 0
            if ch == "S":
                start = (r, c)
            if ch == "G":
                goal = (r, c)
    return grid, start, goal


# Breadth-first search: length of the shortest path (None if no path exists).
# This is ONLY used to check the maze is solvable, never by the agent.
def shortest_path_length(grid, start, goal):
    rows, cols = grid.shape
    queue = deque([(start, 0)])
    seen = {start}
    while queue:
        (r, c), dist = queue.popleft()
        if (r, c) == goal:
            return dist
        for dr, dc in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            nr, nc = r + dr, c + dc
            if 0 <= nr < rows and 0 <= nc < cols and grid[nr, nc] == 0 and (nr, nc) not in seen:
                seen.add((nr, nc))
                queue.append(((nr, nc), dist + 1))
    return None


# True if the goal can be reached from the start
def is_solvable(grid, start, goal):
    return shortest_path_length(grid, start, goal) is not None
