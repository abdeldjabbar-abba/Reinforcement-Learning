# ============================================================
# q_learning.py - tabular Q-Learning agent
# ============================================================
import os
import numpy as np
import settings as cfg


class QLearningAgent:
    def __init__(self, rows, cols, n_actions=4):
        self.rows, self.cols, self.n_actions = rows, cols, n_actions
        self.alpha = cfg.ALPHA
        self.gamma = cfg.GAMMA
        self.epsilon_min = cfg.EPSILON_MIN
        self.epsilon_decay = cfg.EPSILON_DECAY
        self.reset()

    # Initialize the Q-Table (one value per state-action pair) and epsilon
    def reset(self):
        self.q_table = np.zeros((self.rows, self.cols, self.n_actions))
        self.epsilon = cfg.EPSILON_START

    # Best action for a state (random choice if several are equally good)
    def best_action(self, state):
        q_values = self.q_table[state[0], state[1]]
        best = np.flatnonzero(q_values == q_values.max())
        return int(np.random.choice(best))

    # Choose an action using epsilon-greedy
    def choose_action(self, state):
        if np.random.random() < self.epsilon:
            return np.random.randint(self.n_actions)    # explore
        return self.best_action(state)                  # exploit

    # Q-Learning update: Q(s,a) += alpha * (target - Q(s,a))
    def update(self, state, action, reward, next_state, terminal):
        old_value = self.q_table[state[0], state[1], action]
        if terminal:
            target = reward                              # no future after the goal
        else:
            target = reward + self.gamma * self.q_table[next_state[0], next_state[1]].max()
        self.q_table[state[0], state[1], action] = old_value + self.alpha * (target - old_value)

    # Lower epsilon a little after each episode (never below the minimum)
    def decay_epsilon(self):
        self.epsilon = max(self.epsilon_min, self.epsilon * self.epsilon_decay)

    # Save the Q-Table and epsilon to a file
    def save(self, path):
        os.makedirs(os.path.dirname(path), exist_ok=True)
        np.savez(path, q_table=self.q_table, epsilon=self.epsilon)

    # Load a saved Q-Table. Returns True on success.
    def load(self, path):
        if not os.path.exists(path):
            return False
        data = np.load(path)
        if data["q_table"].shape != self.q_table.shape:
            return False
        self.q_table = data["q_table"]
        self.epsilon = float(data["epsilon"])
        return True
