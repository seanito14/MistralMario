import pygame
import random
from mistralmario.scenes.base import Scene
from mistralmario.entities.player import Player
from mistralmario.entities.enemies import Walker, Shellback, Flyer
from mistralmario.entities.items import Coin, Mushroom, FireFlower, OneUp, Star
from mistralmario.entities.projectile import Fireball
from mistralmario.utils.camera import Camera
from mistralmario.utils.collision import check_collision
from mistralmario.utils.audio import play_sound
from mistralmario.constants import TileType, EntityType, PlayerState


class GameScene(Scene):
    def __init__(self, game, level_data, level_index=0):
        super().__init__(game)
        self.level_data = level_data
        self.level_index = level_index
        self.tile_size = 16
        self.tiles = self._load_tiles()
        self.entities = pygame.sprite.Group()

        # Spawn player at level-defined position or default
        spawn = level_data.get("spawn", {"x": 3, "y": 10})
        self.player = Player(spawn["x"] * self.tile_size, spawn["y"] * self.tile_size)
        self.entities.add(self.player)
        self._spawn_entities()

        self.camera = Camera(
            self.level_data["width"] * self.tile_size,
            self.level_data["height"] * self.tile_size,
        )
        self.paused = False
        self.font = pygame.font.Font(None, 16)
        self.big_font = pygame.font.Font(None, 28)
        self.score = 0
        self.coins = 0
        self.lives = 3
        self.time = 300
        self.last_time_update = pygame.time.get_ticks()

        # Question block tracking: set of (x, y) that have been hit
        self.used_blocks = set()
        # Tile bump animation: {(x, y): frames_remaining}
        self.bumped_tiles = {}

        # Game state
        self.level_complete = False
        self.level_complete_timer = 0
        self.game_over = False
        self.game_over_timer = 0
        self.death_cooldown = 0

        # Checkpoint
        self.checkpoint = None
        self.activated_checkpoints = set()

        # Particles for visual feedback
        self.particles = []  # [(x, y, vx, vy, color, life)]

    def _load_tiles(self):
        tiles = []
        for y in range(self.level_data["height"]):
            row = []
            for x in range(self.level_data["width"]):
                tile = self.level_data["tiles"][y][x]
                row.append(tile)
            tiles.append(row)
        return tiles

    def _spawn_entities(self):
        for entity in self.level_data.get("entities", []):
            x, y = entity["x"] * self.tile_size, entity["y"] * self.tile_size
            etype = entity["type"]
            if etype == "walker":
                self.entities.add(Walker(x, y))
            elif etype == "shellback":
                self.entities.add(Shellback(x, y))
            elif etype == "flyer":
                self.entities.add(Flyer(x, y))
            elif etype == "coin":
                self.entities.add(Coin(x, y))
            elif etype == "mushroom":
                self.entities.add(Mushroom(x, y))
            elif etype == "fire_flower":
                self.entities.add(FireFlower(x, y))
            elif etype == "one_up":
                self.entities.add(OneUp(x, y))
            elif etype == "star":
                self.entities.add(Star(x, y))

    def handle_event(self, event):
        if event.type == pygame.KEYDOWN:
            if self.level_complete:
                if event.key in (pygame.K_RETURN, pygame.K_z):
                    self._return_to_title()
                return
            if self.game_over:
                if event.key in (pygame.K_RETURN, pygame.K_z):
                    self._return_to_title()
                return
            if event.key == pygame.K_ESCAPE:
                self.paused = not self.paused
            if event.key == pygame.K_r and self.paused:
                self.game.change_scene(GameScene(self.game, self.level_data, self.level_index))
            if event.key == pygame.K_q and self.paused:
                self._return_to_title()

    def update(self):
        if self.paused or self.level_complete or self.game_over:
            if self.level_complete:
                self.level_complete_timer += 1
            if self.game_over:
                self.game_over_timer += 1
            return

        # Timer
        current_time = pygame.time.get_ticks()
        if current_time - self.last_time_update > 1000:
            self.time -= 1
            self.last_time_update = current_time
            if self.time <= 0:
                self.player.die()

        # Death cooldown (for respawning)
        if self.death_cooldown > 0:
            self.death_cooldown -= 1
            return

        # Handle player death
        if self.player.dead:
            self.player.update(self.tiles, self.entities)
            if self.player.death_timer <= 0:
                self.lives -= 1
                if self.lives <= 0:
                    self.game_over = True
                    play_sound("gameover")
                else:
                    self._respawn_player()
            return

        # Update player
        self.player.update(self.tiles, self.entities)
        self.camera.update(self.player)

        # Check head bump for question/brick blocks
        if self.player.head_bump_tile:
            bx, by = self.player.head_bump_tile
            self._handle_head_bump(bx, by)

        # Update entities
        for entity in list(self.entities):
            if entity != self.player:
                entity.update(self.tiles, self.entities)

        # Check collisions
        self._handle_collisions()
        self._check_tile_collisions()
        self._check_fall_death()
        self._cleanup_entities()

        # Update particles
        self._update_particles()

        # Update bump animations
        for key in list(self.bumped_tiles.keys()):
            self.bumped_tiles[key] -= 1
            if self.bumped_tiles[key] <= 0:
                del self.bumped_tiles[key]

    def _handle_head_bump(self, bx, by):
        if by < 0 or by >= len(self.tiles) or bx < 0 or bx >= len(self.tiles[0]):
            return

        tile = self.tiles[by][bx]

        if tile == 3 and (bx, by) not in self.used_blocks:
            # Question block - spawn item
            self.used_blocks.add((bx, by))
            self.tiles[by][bx] = 1  # Turn into solid block
            self.bumped_tiles[(bx, by)] = 8

            # Determine what to spawn based on level data or default
            item_type = self._get_question_block_item(bx, by)
            spawn_x = bx * self.tile_size
            spawn_y = (by - 1) * self.tile_size

            if item_type == "coin":
                self.score += 100
                self.coins += 1
                play_sound("coin")
                self._spawn_particles(spawn_x + 8, spawn_y + 8, (255, 255, 0), 4)
            elif item_type == "mushroom":
                self.entities.add(Mushroom(spawn_x, spawn_y))
                play_sound("powerup")
            elif item_type == "fire_flower":
                if self.player.state == PlayerState.SMALL:
                    self.entities.add(Mushroom(spawn_x, spawn_y))
                else:
                    self.entities.add(FireFlower(spawn_x, spawn_y))
                play_sound("powerup")
            elif item_type == "star":
                self.entities.add(Star(spawn_x, spawn_y))
                play_sound("powerup")
            elif item_type == "one_up":
                self.entities.add(OneUp(spawn_x, spawn_y))
                play_sound("powerup")
            else:
                # Default: coin
                self.score += 100
                self.coins += 1
                play_sound("coin")
                self._spawn_particles(spawn_x + 8, spawn_y + 8, (255, 255, 0), 4)

        elif tile == 2:
            # Brick block
            if self.player.state != PlayerState.SMALL:
                # Break the brick
                self.tiles[by][bx] = 0
                play_sound("break")
                # Spawn break particles
                px, py = bx * self.tile_size + 8, by * self.tile_size + 8
                self._spawn_particles(px, py, (150, 75, 0), 8)
            else:
                # Bump effect only
                self.bumped_tiles[(bx, by)] = 8
                play_sound("bump")

    def _get_question_block_item(self, bx, by):
        """Determine what a question block contains based on level data."""
        for qblock in self.level_data.get("question_blocks", []):
            if qblock["x"] == bx and qblock["y"] == by:
                return qblock.get("item", "coin")
        return "coin"

    def _check_tile_collisions(self):
        """Check player collision with special tiles (hazard, checkpoint, goal)."""
        px1 = max(0, int(self.player.rect.left // 16))
        px2 = min(len(self.tiles[0]) - 1, int(self.player.rect.right // 16))
        py1 = max(0, int(self.player.rect.top // 16))
        py2 = min(len(self.tiles) - 1, int(self.player.rect.bottom // 16))

        for y in range(py1, py2 + 1):
            for x in range(px1, px2 + 1):
                tile = self.tiles[y][x]

                if tile == 6:  # Hazard
                    if not self.player.invincible:
                        self.player.die()
                        return

                elif tile == 8:  # Checkpoint
                    if (x, y) not in self.activated_checkpoints:
                        self.activated_checkpoints.add((x, y))
                        self.player.set_checkpoint(
                            x * self.tile_size, (y - 1) * self.tile_size
                        )
                        play_sound("powerup")
                        self._spawn_particles(
                            x * self.tile_size + 8, y * self.tile_size, (0, 255, 0), 6
                        )

                elif tile == 9:  # Goal
                    self._complete_level()
                    return

    def _check_fall_death(self):
        """Kill player if they fall below the level."""
        level_bottom = self.level_data["height"] * self.tile_size + 32
        if self.player.rect.top > level_bottom:
            if not self.player.dead:
                self.player.die()

    def _handle_collisions(self):
        for entity in list(self.entities):
            if entity == self.player or self.player.dead:
                continue

            if not check_collision(self.player, entity):
                continue

            if entity.type == EntityType.COIN:
                self.score += 100
                self.coins += 1
                play_sound("coin")
                entity.kill()

            elif entity.type == EntityType.MUSHROOM:
                if self.player.state == PlayerState.SMALL:
                    self.player.state = PlayerState.POWERED
                    play_sound("powerup")
                self.score += 200
                entity.kill()

            elif entity.type == EntityType.FIRE_FLOWER:
                if self.player.state != PlayerState.FIRE:
                    self.player.state = PlayerState.FIRE
                    play_sound("powerup")
                self.score += 300
                entity.kill()

            elif entity.type == EntityType.ONE_UP:
                self.lives += 1
                play_sound("one_up")
                entity.kill()

            elif entity.type == EntityType.STAR:
                self.player.activate_star()
                play_sound("star")
                self.score += 500
                entity.kill()

            elif entity.type in (EntityType.WALKER, EntityType.SHELLBACK, EntityType.FLYER):
                if self.player.invincible:
                    self.score += 200
                    entity.kill()
                    self._spawn_particles(
                        entity.rect.centerx, entity.rect.centery, (255, 255, 255), 4
                    )
                elif self.player.velocity.y > 0 and self.player.rect.bottom < entity.rect.centery:
                    # Stomp from above
                    self.player.velocity.y = -5  # Bounce up
                    self.score += 100
                    if entity.type == EntityType.SHELLBACK:
                        if entity.retracted:
                            direction = 1 if self.player.rect.centerx < entity.rect.centerx else -1
                            entity.kick(direction)
                        else:
                            entity.retract()
                    else:
                        entity.kill()
                        self._spawn_particles(
                            entity.rect.centerx, entity.rect.centery, (200, 50, 50), 4
                        )
                    play_sound("stomp")
                else:
                    if not self.player.invincible:
                        self.player.hit()
                        play_sound("hit")

            elif entity.type == EntityType.FIREBALL:
                pass  # Fireballs don't hurt the player

        # Check fireball vs enemy collisions
        for entity in list(self.entities):
            if entity.type != EntityType.FIREBALL:
                continue
            for other in list(self.entities):
                if other.type in (EntityType.WALKER, EntityType.SHELLBACK, EntityType.FLYER):
                    if check_collision(entity, other):
                        self.score += 100
                        other.kill()
                        entity.kill()
                        self._spawn_particles(
                            other.rect.centerx, other.rect.centery, (255, 150, 0), 4
                        )

    def _cleanup_entities(self):
        """Remove entities that are far off-screen."""
        margin = 200
        for entity in list(self.entities):
            if entity == self.player:
                continue
            if (entity.rect.right < self.camera.rect.left - margin
                    or entity.rect.left > self.camera.rect.right + margin
                    or entity.rect.top > self.camera.rect.bottom + margin):
                entity.kill()

    def _respawn_player(self):
        """Respawn player at checkpoint or start."""
        self.player.kill()
        spawn = self.level_data.get("spawn", {"x": 3, "y": 10})
        rx = self.player.spawn_x if self.checkpoint else spawn["x"] * self.tile_size
        ry = self.player.spawn_y if self.checkpoint else spawn["y"] * self.tile_size
        self.player = Player(rx, ry)
        self.entities.add(self.player)
        self.death_cooldown = 30
        self.time = 300

        # Re-spawn entities
        self._spawn_entities()

    def _complete_level(self):
        """Handle level completion."""
        self.level_complete = True
        self.level_complete_timer = 0
        play_sound("goal")

        # Calculate time bonus
        time_bonus = self.time * 10
        self.score += time_bonus

        # Save progress
        self.game.save_system.unlock_level(self.level_index + 2)
        self.game.save_system.update_score(
            self.level_data["name"], self.score
        )

    def _return_to_title(self):
        from mistralmario.scenes.title import TitleScene
        self.game.change_scene(TitleScene(self.game))

    # --- Particles ---
    def _spawn_particles(self, x, y, color, count):
        for _ in range(count):
            vx = random.uniform(-2, 2)
            vy = random.uniform(-3, -0.5)
            life = random.randint(15, 30)
            self.particles.append([x, y, vx, vy, color, life])

    def _update_particles(self):
        new_particles = []
        for p in self.particles:
            p[0] += p[2]  # x += vx
            p[1] += p[3]  # y += vy
            p[3] += 0.15  # gravity
            p[5] -= 1     # life
            if p[5] > 0:
                new_particles.append(p)
        self.particles = new_particles

    # --- Rendering ---
    def render(self, surface):
        surface.fill((107, 140, 255))

        self._render_tiles(surface)

        # Render particles
        for p in self.particles:
            px = int(p[0] - self.camera.rect.x)
            py = int(p[1] - self.camera.rect.y)
            pygame.draw.rect(surface, p[4], (px, py, 3, 3))

        for entity in self.entities:
            entity.render(surface, self.camera)

        self._render_hud(surface)

        if self.paused:
            self._render_pause(surface)
        elif self.level_complete:
            self._render_level_complete(surface)
        elif self.game_over:
            self._render_game_over(surface)

    def _render_tiles(self, surface):
        # Only render visible tiles
        start_x = max(0, int(self.camera.rect.left // 16))
        end_x = min(len(self.tiles[0]) if self.tiles else 0, int(self.camera.rect.right // 16) + 1)
        start_y = max(0, int(self.camera.rect.top // 16))
        end_y = min(len(self.tiles), int(self.camera.rect.bottom // 16) + 1)

        for y in range(start_y, end_y):
            for x in range(start_x, end_x):
                tile = self.tiles[y][x]
                if tile == 0:
                    continue

                tx = x * self.tile_size - self.camera.rect.x
                ty = y * self.tile_size - self.camera.rect.y

                # Bump animation offset
                bump_offset = 0
                if (x, y) in self.bumped_tiles:
                    frames = self.bumped_tiles[(x, y)]
                    if frames > 4:
                        bump_offset = -(8 - frames) * 2
                    else:
                        bump_offset = -frames * 2

                ty += bump_offset

                if tile == 1:  # Solid
                    pygame.draw.rect(surface, (100, 100, 100), (tx, ty, 16, 16))
                    pygame.draw.rect(surface, (80, 80, 80), (tx, ty, 16, 16), 1)
                    # brick pattern
                    pygame.draw.line(surface, (80, 80, 80), (tx + 8, ty), (tx + 8, ty + 8))
                    pygame.draw.line(surface, (80, 80, 80), (tx, ty + 8), (tx + 16, ty + 8))

                elif tile == 2:  # Brick
                    pygame.draw.rect(surface, (180, 100, 40), (tx, ty, 16, 16))
                    pygame.draw.rect(surface, (140, 75, 25), (tx, ty, 16, 16), 1)
                    # Brick lines
                    pygame.draw.line(surface, (140, 75, 25), (tx, ty + 8), (tx + 16, ty + 8))
                    pygame.draw.line(surface, (140, 75, 25), (tx + 8, ty), (tx + 8, ty + 8))
                    pygame.draw.line(surface, (140, 75, 25), (tx + 4, ty + 8), (tx + 4, ty + 16))
                    pygame.draw.line(surface, (140, 75, 25), (tx + 12, ty + 8), (tx + 12, ty + 16))

                elif tile == 3:  # Question block
                    if (x, y) in self.used_blocks:
                        pygame.draw.rect(surface, (130, 100, 50), (tx, ty, 16, 16))
                        pygame.draw.rect(surface, (100, 75, 35), (tx, ty, 16, 16), 1)
                    else:
                        pygame.draw.rect(surface, (255, 200, 50), (tx, ty, 16, 16))
                        pygame.draw.rect(surface, (200, 150, 30), (tx, ty, 16, 16), 1)
                        # "?" mark
                        qfont = pygame.font.Font(None, 14)
                        q = qfont.render("?", True, (255, 255, 255))
                        surface.blit(q, (tx + 5, ty + 2))

                elif tile == 4:  # Coin block
                    pygame.draw.rect(surface, (255, 230, 80), (tx, ty, 16, 16))
                    pygame.draw.circle(surface, (255, 200, 0), (int(tx + 8), int(ty + 8)), 5)
                    pygame.draw.circle(surface, (255, 255, 150), (int(tx + 8), int(ty + 8)), 3)

                elif tile == 6:  # Hazard
                    pygame.draw.rect(surface, (255, 60, 0), (tx, ty, 16, 16))
                    # Lava/spike pattern
                    for i in range(0, 16, 4):
                        pygame.draw.polygon(surface, (255, 150, 0), [
                            (tx + i, ty), (tx + i + 2, ty - 3), (tx + i + 4, ty)
                        ])

                elif tile == 7:  # Moving platform
                    pygame.draw.rect(surface, (80, 180, 80), (tx, ty, 16, 16))
                    pygame.draw.rect(surface, (60, 140, 60), (tx, ty, 16, 16), 1)
                    pygame.draw.line(surface, (60, 140, 60), (tx + 4, ty + 4), (tx + 12, ty + 4))
                    pygame.draw.line(surface, (60, 140, 60), (tx + 4, ty + 12), (tx + 12, ty + 12))

                elif tile == 8:  # Checkpoint
                    # Flag pole
                    pygame.draw.rect(surface, (180, 180, 180), (tx + 7, ty, 2, 16))
                    if (x, y) in self.activated_checkpoints:
                        pygame.draw.rect(surface, (0, 255, 0), (tx + 9, ty + 1, 6, 5))
                    else:
                        pygame.draw.rect(surface, (255, 255, 255), (tx + 9, ty + 1, 6, 5))

                elif tile == 9:  # Goal
                    # Flag pole with star
                    pygame.draw.rect(surface, (200, 200, 200), (tx + 7, ty, 2, 16))
                    # Animated flag
                    t = pygame.time.get_ticks() // 200
                    flag_color = (255, 215, 0) if t % 2 == 0 else (255, 180, 0)
                    pygame.draw.polygon(surface, flag_color, [
                        (tx + 9, ty + 1), (tx + 15, ty + 4), (tx + 9, ty + 7)
                    ])

    def _render_hud(self, surface):
        w = surface.get_width()

        # Semi-transparent HUD background
        hud_bg = pygame.Surface((w, 18), pygame.SRCALPHA)
        hud_bg.fill((0, 0, 0, 100))
        surface.blit(hud_bg, (0, 0))

        score_text = self.font.render(f"SCORE {self.score:06d}", True, (255, 255, 255))
        coins_text = self.font.render(f"x{self.coins:02d}", True, (255, 255, 0))
        lives_text = self.font.render(f"♥{self.lives}", True, (255, 100, 100))
        time_text = self.font.render(f"TIME {self.time:03d}", True, (255, 255, 255))

        surface.blit(score_text, (4, 3))
        surface.blit(coins_text, (130, 3))
        surface.blit(lives_text, (180, 3))
        surface.blit(time_text, (w - time_text.get_width() - 4, 3))

    def _render_pause(self, surface):
        overlay = pygame.Surface(surface.get_size(), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 150))
        surface.blit(overlay, (0, 0))

        cx, cy = surface.get_width() // 2, surface.get_height() // 2
        pause_text = self.big_font.render("PAUSED", True, (255, 255, 255))
        surface.blit(pause_text, (cx - pause_text.get_width() // 2, cy - 30))

        for i, (text, color) in enumerate([
            ("R → Restart", (200, 200, 200)),
            ("Q → Quit", (200, 200, 200)),
            ("ESC → Resume", (200, 200, 200)),
        ]):
            t = self.font.render(text, True, color)
            surface.blit(t, (cx - t.get_width() // 2, cy + 5 + i * 16))

    def _render_level_complete(self, surface):
        overlay = pygame.Surface(surface.get_size(), pygame.SRCALPHA)
        alpha = min(180, self.level_complete_timer * 6)
        overlay.fill((0, 0, 0, alpha))
        surface.blit(overlay, (0, 0))

        if self.level_complete_timer > 15:
            cx, cy = surface.get_width() // 2, surface.get_height() // 2

            title = self.big_font.render("LEVEL CLEAR!", True, (255, 215, 0))
            surface.blit(title, (cx - title.get_width() // 2, cy - 40))

            time_bonus = self.time * 10
            lines = [
                f"Score: {self.score - time_bonus}",
                f"Time Bonus: +{time_bonus}",
                f"Total: {self.score}",
                f"Coins: {self.coins}",
            ]
            for i, line in enumerate(lines):
                t = self.font.render(line, True, (255, 255, 255))
                surface.blit(t, (cx - t.get_width() // 2, cy - 10 + i * 16))

            if self.level_complete_timer > 60:
                prompt = self.font.render("Press ENTER to continue", True, (200, 200, 200))
                if (self.level_complete_timer // 30) % 2 == 0:
                    surface.blit(prompt, (cx - prompt.get_width() // 2, cy + 60))

    def _render_game_over(self, surface):
        overlay = pygame.Surface(surface.get_size(), pygame.SRCALPHA)
        alpha = min(200, self.game_over_timer * 8)
        overlay.fill((80, 0, 0, alpha))
        surface.blit(overlay, (0, 0))

        if self.game_over_timer > 15:
            cx, cy = surface.get_width() // 2, surface.get_height() // 2

            title = self.big_font.render("GAME OVER", True, (255, 50, 50))
            surface.blit(title, (cx - title.get_width() // 2, cy - 20))

            score_line = self.font.render(f"Final Score: {self.score}", True, (255, 255, 255))
            surface.blit(score_line, (cx - score_line.get_width() // 2, cy + 10))

            if self.game_over_timer > 60:
                prompt = self.font.render("Press ENTER to continue", True, (200, 200, 200))
                if (self.game_over_timer // 30) % 2 == 0:
                    surface.blit(prompt, (cx - prompt.get_width() // 2, cy + 35))
