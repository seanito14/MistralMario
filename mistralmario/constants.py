from enum import Enum, auto


class TileType(Enum):
    EMPTY = auto()
    SOLID = auto()
    BRICK = auto()
    QUESTION = auto()
    COIN = auto()
    TELEPORT = auto()
    HAZARD = auto()
    MOVING_PLATFORM = auto()
    CHECKPOINT = auto()
    GOAL = auto()


class EntityType(Enum):
    PLAYER = auto()
    WALKER = auto()
    SHELLBACK = auto()
    FLYER = auto()
    COIN = auto()
    MUSHROOM = auto()
    FIRE_FLOWER = auto()
    ONE_UP = auto()
    STAR = auto()
    FIREBALL = auto()


class PlayerState(Enum):
    SMALL = auto()
    POWERED = auto()
    FIRE = auto()


class Direction(Enum):
    LEFT = auto()
    RIGHT = auto()
