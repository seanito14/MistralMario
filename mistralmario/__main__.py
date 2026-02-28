import argparse
import pygame
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from mistralmario.game import Game


def main():
    parser = argparse.ArgumentParser(description="MistralMario")
    parser.add_argument(
        "--seed", type=int, help="Random seed for deterministic behavior"
    )
    args = parser.parse_args()

    pygame.init()
    game = Game(seed=args.seed)
    game.run()


if __name__ == "__main__":
    main()
