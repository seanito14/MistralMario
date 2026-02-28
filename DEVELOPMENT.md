# MistralMario: Development Documentation

## Overview

MistralMario is a classic-inspired platformer game built with Python and Pygame. It features:

- 3 original levels with unique challenges
- Multiple enemy types (Walker, Shellback, Flyer)
- Power-ups (Mushroom, Fire Flower, Star, 1UP)
- Physics-based movement (gravity, acceleration, friction)
- Save system for tracking progress
- Procedural sound effects

## Project Structure

```
MistralMario/
├── assets/
│   └── levels/
│       ├── level1.json
│       ├── level2.json
│       ├── level3.json
│       └── schema.md
├── mistralmario/
│   ├── __init__.py
│   ├── __main__.py
│   ├── game.py
│   ├── constants.py
│   ├── entities/
│   │   ├── __init__.py
│   │   ├── base.py
│   │   ├── player.py
│   │   ├── enemies.py
│   │   ├── items.py
│   │   └── projectile.py
│   ├── scenes/
│   │   ├── __init__.py
│   │   ├── base.py
│   │   ├── title.py
│   │   └── game.py
│   └── utils/
│       ├── __init__.py
│       ├── assets.py
│       ├── audio.py
│       ├── camera.py
│       ├── collision.py
│       └── save.py
├── tests/
│   ├── __init__.py
│   └── test_levels.py
├── requirements.txt
├── run.sh
├── README.md
└── DEVELOPMENT.md
```

## Core Systems

### Physics Engine

- **Gravity**: Constant downward acceleration
- **Friction**: Horizontal deceleration
- **Coyote Time**: Grace period for jumps after leaving platforms
- **Jump Buffer**: Input buffer for jumps before landing
- **Variable Jump Height**: Jump force reduces when releasing jump button

### Entity System

All entities inherit from `Entity` base class:

- **Player**: Controllable character with 3 states (Small, Powered, Fire) and Star invincibility
- **Enemies**: Walker (patrols/gravity), Shellback (patrols/retracts), Flyer (floating sine wave)
- **Items**: Coin, Mushroom, Fire Flower, Star, 1UP
- **Projectiles**: Fireball (bounces 3 times)

### Level System

- JSON-based level format
- Tile types: Solid, Brick, Question, Coin, Teleport, Hazard, Moving Platform, Checkpoint, Goal
- Level-specific player spawn positions
- Entity spawning with position and type

### Save System

- Tracks unlocked levels
- Records best scores per level
- Persists to `save.json`

## Controls

| Key | Action |
|-----|--------|
| Left/Right Arrow | Move |
| Shift | Run |
| Z / ENTER | Jump (hold for higher jump) / Start Level |
| X | Shoot (when Fire powered) |
| Esc | Pause/Back |

## Running the Game

```bash
# Clone the repository (if not already present)
git clone <repository-url> MistralMario
cd MistralMario

# Run the game
chmod +x run.sh
./run.sh
```

## Testing

```bash
python -m unittest discover tests
```

## Level Editing

Levels are stored in `assets/levels/` as JSON files. See `assets/levels/schema.md` for format details.

### Tile Types

| ID | Type | Description |
|----|------|-------------|
| 0 | Empty | No collision |
| 1 | Solid | Unbreakable, drawn with brick pattern |
| 2 | Brick | Breakable from below when powered |
| 3 | Question | Spawns item (coin/powerup) from below, then turns solid |
| 4 | Coin | Collectible coin block |
| 5 | Teleport | Teleports to another level |
| 6 | Hazard | Instant death (Lava/Spikes) |
| 7 | Moving Platform | Horizontal movement |
| 8 | Checkpoint | Sets respawn point when touched |
| 9 | Goal | Level completion flag |

### Entity Types

| Type | Description |
|------|-------------|
| walker | Patrols platforms, obeys gravity, detects cliffs |
| shellback | Patrols, retracts into invulnerable shell when stomped, can be kicked |
| flyer | Flies horizontally in a sine wave pattern |
| coin | Collectible for score |
| mushroom | Power-up (small → powered) |
| fire_flower | Power-up (powered → fire) |
| one_up | Extra life |
| star | Temporary invincibility (10 seconds) |

## ✅ Recently Completed (MVP Update)

- Fully implemented missing tile mechanics (Checkpoints, Goals, Hazards, Brick Breaking, Question Blocks)
- Rewrote Player mechanics to support death animations, spawn points, and Star power-up timers
- Redesigned Audio system to use custom-generated raw byte buffers for reliable procedural sound
- Completed 3 full levels: "Green Plains", "Underground Caverns", and "Sky Fortress"
- Overhauled rendering to improve performance (only drawing on-screen tiles) and visual aesthetic
- Implemented core game flow: Title → Level → Death/Respawn/Game Over / Level Complete

## Known Issues

1. **Physics Edge Cases**: High-speed corner collisions can occasionally snag the player.
2. **Audio Volume**: Procedural sounds are loud and have no master volume control.
3. **Gamepad Support**: Currently keyboard-only.

## Future Improvements

### Core Gameplay

- [ ] Add more enemy types (e.g., spiky, shooter)
- [ ] Implement wall-jumping
- [ ] Add swimming mechanics
- [ ] Implement sliding

### Technical Improvements

- [ ] Add particle effects for jumps and runs
- [ ] Implement fully animated sprite sheets (replacing current pixel geometry)
- [ ] Add gamepad/controller support
- [ ] Implement screen shake effects
- [ ] Add parallax scrolling backgrounds

### Content Improvements

- [ ] Add more levels
- [ ] Create a world map
- [ ] Add secret areas and hidden blocks
- [ ] Implement collectible star coins
- [ ] Add boss battles

### Audio Improvements

- [ ] Add background music tracks
- [ ] Implement volume controls

### Multiplayer

- [ ] Add local co-op mode
- [ ] Add online leaderboards
