# ============================================================
# main.py - start the game
#   python main.py              -> open the game window
#   python main.py --train 1000 -> train without a window
# ============================================================
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "src"))

from game import Game, train_headless


def main():
    if len(sys.argv) >= 3 and sys.argv[1] == "--train":
        train_headless(int(sys.argv[2]))
    else:
        Game().run()


if __name__ == "__main__":
    main()
