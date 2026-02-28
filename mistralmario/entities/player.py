import pygame
from mistralmario.entities.base import Entity
from mistralmario.constants import EntityType, PlayerState, Direction
from mistralmario.entities.projectile import Fireball
from mistralmario.utils.audio import play_sound


class Player(Entity):
    def __init__(self, x, y):
        super().__init__(x, y, 14, 16, EntityType.PLAYER)
        self.state = PlayerState.SMALL
        self.direction = Direction.RIGHT
        self.jump_power = -7.5
        self.speed = 2
        self.run_speed = 3.5
        self.on_ground = False
        self.coyote_time = 0
        self.jump_buffer = 0
        self.invincible = False
        self.invincible_timer = 0
        self.star_power = False
        self.star_timer = 0
        self.dead = False
        self.death_timer = 0
        self.death_bounce = False
        self.spawn_x = x
        self.spawn_y = y
        self.head_bump_tile = None  # set by _check_vertical_collision
        self.shoot_cooldown = 0
        self._update_sprite()

    def _update_sprite(self):
        if self.dead:
            self.image = pygame.Surface((14, 16), pygame.SRCALPHA)
            self.image.fill((255, 0, 0))
            return

        self.image = pygame.Surface((14, 16), pygame.SRCALPHA)
        if self.star_power:
            # Flashing rainbow during star power
            colors = [(255, 0, 0), (255, 255, 0), (0, 255, 0), (0, 0, 255)]
            color = colors[(pygame.time.get_ticks() // 80) % len(colors)]
            self.image.fill(color)
        elif self.state == PlayerState.SMALL:
            # Blue body with skin face
            self.image.fill((60, 60, 220))
            pygame.draw.rect(self.image, (255, 200, 150), (3, 2, 8, 6))  # face
            pygame.draw.rect(self.image, (180, 0, 0), (2, 0, 10, 3))  # hat
        elif self.state == PlayerState.POWERED:
            # Green body
            self.image.fill((0, 180, 60))
            pygame.draw.rect(self.image, (255, 200, 150), (3, 2, 8, 6))
            pygame.draw.rect(self.image, (180, 0, 0), (2, 0, 10, 3))
        elif self.state == PlayerState.FIRE:
            # White body with red hat
            self.image.fill((240, 240, 240))
            pygame.draw.rect(self.image, (255, 200, 150), (3, 2, 8, 6))
            pygame.draw.rect(self.image, (255, 50, 0), (2, 0, 10, 3))

        if self.invincible and not self.star_power:
            # Blink when invincible from hit
            if (pygame.time.get_ticks() // 100) % 2 == 0:
                self.image.set_alpha(100)
            else:
                self.image.set_alpha(255)

    def update(self, tiles, entities):
        self.head_bump_tile = None

        if self.dead:
            self.death_timer -= 1
            if not self.death_bounce:
                self.velocity.y = -6
                self.death_bounce = True
            self.velocity.y += self.gravity
            self.rect.y += self.velocity.y
            self._update_sprite()
            return

        self._handle_input()
        self._apply_physics(tiles)
        self._handle_invincibility()
        self._handle_star()
        if self.shoot_cooldown > 0:
            self.shoot_cooldown -= 1
        self._update_sprite()

    def _handle_input(self):
        keys = pygame.key.get_pressed()
        speed = self.run_speed if keys[pygame.K_LSHIFT] else self.speed

        if keys[pygame.K_LEFT]:
            self.velocity.x = -speed
            self.direction = Direction.LEFT
        elif keys[pygame.K_RIGHT]:
            self.velocity.x = speed
            self.direction = Direction.RIGHT
        else:
            self.velocity.x *= self.friction

        if keys[pygame.K_z]:
            if self.on_ground or self.coyote_time > 0:
                self.velocity.y = self.jump_power
                self.on_ground = False
                self.coyote_time = 0
                play_sound("jump")
            elif self.jump_buffer > 0:
                self.velocity.y = self.jump_power
                self.jump_buffer = 0
        else:
            if self.velocity.y < 0:
                self.velocity.y *= 0.6

        if keys[pygame.K_x] and self.state == PlayerState.FIRE and self.shoot_cooldown <= 0:
            self._shoot()
            self.shoot_cooldown = 15

    def _apply_physics(self, tiles):
        self.velocity.y += self.gravity

        # Clamp vertical velocity
        if self.velocity.y > 10:
            self.velocity.y = 10

        self.rect.x += self.velocity.x
        if self.velocity.x != 0:
            self._check_horizontal_collision(tiles)

        self.rect.y += self.velocity.y
        self._check_vertical_collision(tiles)

        if self.on_ground:
            self.coyote_time = 6  # ~100ms at 60fps
        elif self.coyote_time > 0:
            self.coyote_time -= 1

        if not self.on_ground:
            self.jump_buffer = (
                6
                if pygame.key.get_pressed()[pygame.K_z]
                else max(0, self.jump_buffer - 1)
            )

    def _check_horizontal_collision(self, tiles):
        # Only check nearby tiles for performance
        start_y = max(0, int(self.rect.top // 16) - 1)
        end_y = min(len(tiles), int(self.rect.bottom // 16) + 2)
        start_x = max(0, int(self.rect.left // 16) - 2)
        end_x = min(len(tiles[0]) if tiles else 0, int(self.rect.right // 16) + 3)

        for y in range(start_y, end_y):
            for x in range(start_x, end_x):
                tile = tiles[y][x]
                if tile in (1, 2, 3, 4, 7):
                    tile_rect = pygame.Rect(x * 16, y * 16, 16, 16)
                    if self.rect.colliderect(tile_rect):
                        if self.velocity.x > 0:
                            self.rect.right = tile_rect.left
                        elif self.velocity.x < 0:
                            self.rect.left = tile_rect.right

    def _check_vertical_collision(self, tiles):
        self.on_ground = False
        start_y = max(0, int(self.rect.top // 16) - 1)
        end_y = min(len(tiles), int(self.rect.bottom // 16) + 2)
        start_x = max(0, int(self.rect.left // 16) - 1)
        end_x = min(len(tiles[0]) if tiles else 0, int(self.rect.right // 16) + 2)

        for y in range(start_y, end_y):
            for x in range(start_x, end_x):
                tile = tiles[y][x]
                if tile in (1, 2, 3, 4, 7):
                    tile_rect = pygame.Rect(x * 16, y * 16, 16, 16)
                    if self.rect.colliderect(tile_rect):
                        if self.velocity.y > 0:
                            self.rect.bottom = tile_rect.top
                            self.velocity.y = 0
                            self.on_ground = True
                        elif self.velocity.y < 0:
                            self.rect.top = tile_rect.bottom
                            self.velocity.y = 0
                            # Record which tile was hit from below
                            self.head_bump_tile = (x, y)

    def _handle_invincibility(self):
        if self.invincible:
            self.invincible_timer -= 1
            if self.invincible_timer <= 0:
                self.invincible = False
                if self.star_power:
                    self.star_power = False

    def _handle_star(self):
        if self.star_power:
            self.star_timer -= 1
            if self.star_timer <= 0:
                self.star_power = False
                self.invincible = False

    def activate_star(self):
        self.star_power = True
        self.star_timer = 600  # 10 seconds at 60fps
        self.invincible = True
        self.invincible_timer = 600

    def _shoot(self):
        groups = self.groups()
        if not groups:
            return
        if len([e for e in groups[0] if e.type == EntityType.FIREBALL]) < 2:
            direction = -1 if self.direction == Direction.LEFT else 1
            fireball = Fireball(self.rect.centerx, self.rect.centery, direction)
            groups[0].add(fireball)

    def hit(self):
        if self.invincible or self.dead:
            return

        if self.state == PlayerState.FIRE:
            self.state = PlayerState.POWERED
        elif self.state == PlayerState.POWERED:
            self.state = PlayerState.SMALL
        else:
            self.die()
            return

        self.invincible = True
        self.invincible_timer = 120
        self._update_sprite()

    def die(self):
        if self.dead:
            return
        self.dead = True
        self.death_timer = 60  # 1 second death animation
        self.velocity.x = 0
        self.velocity.y = 0
        self.death_bounce = False
        play_sound("death")

    def set_checkpoint(self, x, y):
        self.spawn_x = x
        self.spawn_y = y
