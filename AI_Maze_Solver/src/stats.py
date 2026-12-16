# ============================================================
# stats.py - records training results and draws the curve
# ============================================================
import csv
import os
import numpy as np
import settings as cfg


class Statistics:
    def __init__(self):
        self.reset()

    # Forget everything
    def reset(self):
        self.rewards = []      # total reward of each episode
        self.steps = []        # steps of each episode
        self.successes = []    # 1 if the goal was reached, else 0
        self.epsilons = []     # epsilon used in each episode
        self._ma_cache = (0, [])

    # Store the result of one finished episode
    def add_episode(self, reward, steps, success, epsilon):
        self.rewards.append(reward)
        self.steps.append(steps)
        self.successes.append(1 if success else 0)
        self.epsilons.append(epsilon)

    @property
    def episodes(self):
        return len(self.rewards)

    @property
    def total_successes(self):
        return sum(self.successes)

    # Average reward over the last N episodes
    def average_reward(self):
        if not self.rewards:
            return 0.0
        return float(np.mean(self.rewards[-cfg.STATS_WINDOW:]))

    # Fraction of successful episodes among the last N
    def success_rate(self):
        if not self.successes:
            return 0.0
        return float(np.mean(self.successes[-cfg.STATS_WINDOW:]))

    # Moving average of the reward (used by the learning curve)
    def moving_average(self, values=None, window=None):
        window = window or cfg.STATS_WINDOW
        if values is None:
            if self._ma_cache[0] == self.episodes:
                return self._ma_cache[1]
            values = self.rewards
            result = self.moving_average(values, window)
            self._ma_cache = (self.episodes, result)
            return result
        if len(values) == 0:
            return []
        csum = np.cumsum(np.insert(np.array(values, dtype=float), 0, 0.0))
        result = []
        for i in range(1, len(values) + 1):
            start = max(0, i - window)
            result.append((csum[i] - csum[start]) / (i - start))
        return result

    # Save all episodes to a CSV file
    def save_csv(self, path):
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", newline="") as f:
            writer = csv.writer(f)
            writer.writerow(["episode", "reward", "steps", "success", "epsilon"])
            for i in range(self.episodes):
                writer.writerow([i + 1, round(self.rewards[i], 3), self.steps[i],
                                 self.successes[i], round(self.epsilons[i], 4)])

    # Save the learning curve as a PNG image (uses Matplotlib)
    def save_curve(self, path):
        if self.episodes == 0:
            return
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt

        os.makedirs(os.path.dirname(path), exist_ok=True)
        x = np.arange(1, self.episodes + 1)
        fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(8, 6), sharex=True)
        ax1.plot(x, self.rewards, color="lightsteelblue", alpha=0.6, label="Episode reward")
        ax1.plot(x, self.moving_average(self.rewards), color="navy", label="Moving average")
        ax1.set_ylabel("Reward")
        ax1.set_title("Q-Learning progress")
        ax1.legend(loc="lower right")
        ax2.plot(x, self.moving_average(self.successes), color="green")
        ax2.set_ylabel("Success rate")
        ax2.set_xlabel("Episode")
        ax2.set_ylim(0, 1.05)
        fig.tight_layout()
        fig.savefig(path, dpi=110)
        plt.close(fig)
