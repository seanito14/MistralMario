import json
import os
from mistralmario.constants import TileType


def load_levels():
    levels = []
    level_dir = os.path.join(os.path.dirname(__file__), "../../assets/levels")
    for filename in sorted(os.listdir(level_dir)):
        if filename.endswith(".json"):
            with open(os.path.join(level_dir, filename), "r") as f:
                level = json.load(f)
                levels.append(level)
    return levels


def load_level(level_name):
    level_dir = os.path.join(os.path.dirname(__file__), "../../assets/levels")
    with open(os.path.join(level_dir, f"{level_name}.json"), "r") as f:
        return json.load(f)


def tile_from_int(tile_int):
    tile_map = {
        0: TileType.EMPTY,
        1: TileType.SOLID,
        2: TileType.BRICK,
        3: TileType.QUESTION,
        4: TileType.COIN,
        5: TileType.TELEPORT,
        6: TileType.HAZARD,
        7: TileType.MOVING_PLATFORM,
        8: TileType.CHECKPOINT,
        9: TileType.GOAL,
    }
    return tile_map.get(tile_int, TileType.EMPTY)
