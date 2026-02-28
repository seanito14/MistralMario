import pygame
import math
from mistralmario.entities.base import Entity
from mistralmario.constants import EntityType


class Walker(Entity):
    def __init__(self, x, y):
        super().__init__(x, y, 16, 16, EntityType.WALKER)
        self._draw_sprite()
        self.speed = 1
        self.direction = -1
        self.anim_timer = 0

    def _draw_sprite(self):
        self.image = pygame.Surface((16, 16), pygame.SRCALPHA)
        # Brown mushroom-like enemy body
        pygame.draw.ellipse(self.image, (160, 80, 40), (1, 0, 14, 10))
        pygame.draw.ellipse(self.image, (120, 55, 25), (1, 0, 14, 10), 1)
        # Feet
        pygame.draw.ellipse(self.image, (100, 50, 20), (1, 10, 6, 6))
        pygame.draw.ellipse(self.image, (100, 50, 20), (9, 10, 6, 6))
        # Eyes
        pygame.draw.circle(self.image, (255, 255, 255), (5, 5), 2)
        pygame.draw.circle(self.image, (255, 255, 255), (11, 5), 2)
        pygame.draw.circle(self.image, (0, 0, 0), (5, 6), 1)
        pygame.draw.circle(self.image, (0, 0, 0), (11, 6), 1)

    def update(self, tiles, entities):
        self.anim_timer += 1
        self.velocity.x = self.speed * self.direction
        self.velocity.y += self.gravity
        self.rect.x += self.velocity.x
        self._check_wall_collision(tiles)

        self.rect.y += self.velocity.y
        self._check_ground_collision(tiles)
        self._check_cliff(tiles)

    def _check_wall_collision(self, tiles):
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
                        if self.velocity.x > 0:
                            self.rect.right = tile_rect.left
                            self.direction = -1
                        elif self.velocity.x < 0:
                            self.rect.left = tile_rect.right
                            self.direction = 1

    def _check_ground_collision(self, tiles):
        start_y = max(0, int(self.rect.top // 16))
        end_y = min(len(tiles), int(self.rect.bottom // 16) + 2)
        start_x = max(0, int(self.rect.left // 16))
        end_x = min(len(tiles[0]) if tiles else 0, int(self.rect.right // 16) + 2)

        for y in range(start_y, end_y):
            for x in range(start_x, end_x):
                tile = tiles[y][x]
                if tile in (1, 2, 3, 4, 7):
                    tile_rect = pygame.Rect(x * 16, y * 16, 16, 16)
                    if self.rect.colliderect(tile_rect) and self.velocity.y > 0:
                        self.rect.bottom = tile_rect.top
                        self.velocity.y = 0

    def _check_cliff(self, tiles):
        # Check tile below and in front
        check_x = int((self.rect.centerx + self.direction * 10) // 16)
        check_y = int(self.rect.bottom // 16) + 1

        if check_y >= len(tiles) or check_x < 0 or check_x >= len(tiles[0]):
            self.direction *= -1
            return

        tile_below = tiles[check_y][check_x] if check_y < len(tiles) else 0
        if tile_below not in (1, 2, 3, 4, 7):
            self.direction *= -1


class Shellback(Entity):
    def __init__(self, x, y):
        super().__init__(x, y, 16, 16, EntityType.SHELLBACK)
        self._draw_sprite(False)
        self.speed = 0
        self.retracted = False
        self.kick_timer = 0
        self.patrol_speed = 0.8
        self.patrol_dir = -1

    def _draw_sprite(self, retracted):
        self.image = pygame.Surface((16, 16), pygame.SRCALPHA)
        if retracted:
            # Shell only
            pygame.draw.ellipse(self.image, (0, 140, 50), (1, 4, 14, 12))
            pygame.draw.ellipse(self.image, (0, 100, 30), (1, 4, 14, 12), 1)
            # Shell pattern
            pygame.draw.line(self.image, (0, 100, 30), (4, 6), (4, 14))
            pygame.draw.line(self.image, (0, 100, 30), (8, 6), (8, 14))
            pygame.draw.line(self.image, (0, 100, 30), (12, 6), (12, 14))
        else:
            # Green shell with head
            pygame.draw.ellipse(self.image, (0, 160, 60), (1, 4, 14, 12))
            pygame.draw.ellipse(self.image, (0, 120, 40), (1, 4, 14, 12), 1)
            # Head
            pygame.draw.circle(self.image, (100, 180, 60), (4, 5), 4)
            # Eyes
            pygame.draw.circle(self.image, (255, 255, 255), (3, 4), 2)
            pygame.draw.circle(self.image, (0, 0, 0), (3, 4), 1)
            # Feet
            pygame.draw.ellipse(self.image, (100, 60, 20), (2, 14, 5, 3))
            pygame.draw.ellipse(self.image, (100, 60, 20), (9, 14, 5, 3))

    def update(self, tiles, entities):
        if self.kick_timer > 0:
            self.kick_timer -= 1
            self.rect.x += self.speed

            for entity in list(entities):
                if entity != self and entity.type in (
                    EntityType.WALKER, EntityType.SHELLBACK, EntityType.FLYER,
                ):
                    if self.rect.colliderect(entity.rect):
                        entity.kill()

            self._check_wall_collision(tiles)
        elif not self.retracted:
            # Patrol
            self.velocity.x = self.patrol_speed * self.patrol_dir
            self.velocity.y += self.gravity
            self.rect.x += self.velocity.x
            self._check_wall_patrol(tiles)
            self.rect.y += self.velocity.y
            self._check_ground(tiles)
        else:
            self.speed = 0

    def _check_wall_collision(self, tiles):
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
                        if self.speed > 0:
                            self.rect.right = tile_rect.left
                            self.speed = -abs(self.speed)
                        elif self.speed < 0:
                            self.rect.left = tile_rect.right
                            self.speed = abs(self.speed)

    def _check_wall_patrol(self, tiles):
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
                        if self.velocity.x > 0:
                            self.rect.right = tile_rect.left
                            self.patrol_dir = -1
                        elif self.velocity.x < 0:
                            self.rect.left = tile_rect.right
                            self.patrol_dir = 1

    def _check_ground(self, tiles):
        start_y = max(0, int(self.rect.top // 16))
        end_y = min(len(tiles), int(self.rect.bottom // 16) + 2)
        start_x = max(0, int(self.rect.left // 16))
        end_x = min(len(tiles[0]) if tiles else 0, int(self.rect.right // 16) + 2)

        for y in range(start_y, end_y):
            for x in range(start_x, end_x):
                tile = tiles[y][x]
                if tile in (1, 2, 3, 4, 7):
                    tile_rect = pygame.Rect(x * 16, y * 16, 16, 16)
                    if self.rect.colliderect(tile_rect) and self.velocity.y > 0:
                        self.rect.bottom = tile_rect.top
                        self.velocity.y = 0

    def retract(self):
        self.retracted = True
        self._draw_sprite(True)

    def kick(self, direction):
        self.speed = 5 * direction
        self.kick_timer = 300
        self.retracted = False
        self._draw_sprite(False)


class Flyer(Entity):
    def __init__(self, x, y):
        super().__init__(x, y, 16, 16, EntityType.FLYER)
        self._draw_sprite()
        self.speed = 0.5
        self.amplitude = 20
        self.frequency = 0.03
        self.start_y = y
        self.start_x = x
        self.direction = -1

    def _draw_sprite(self):
        self.image = pygame.Surface((16, 16), pygame.SRCALPHA)
        # Body
        pygame.draw.ellipse(self.image, (120, 120, 220), (3, 4, 10, 10))
        # Wings
        t = pygame.time.get_ticks()
        wing_y = 2 + int(math.sin(t * 0.01) * 2)
        pygame.draw.ellipse(self.image, (180, 180, 255), (0, wing_y, 6, 4))
        pygame.draw.ellipse(self.image, (180, 180, 255), (10, wing_y, 6, 4))
        # Eyes
        pygame.draw.circle(self.image, (255, 255, 255), (6, 7), 2)
        pygame.draw.circle(self.image, (255, 255, 255), (10, 7), 2)
        pygame.draw.circle(self.image, (0, 0, 0), (6, 7), 1)
        pygame.draw.circle(self.image, (0, 0, 0), (10, 7), 1)

    def update(self, tiles, entities):
        self._draw_sprite()  # Animate wings
        t = pygame.time.get_ticks()
        self.rect.y = self.start_y + math.sin(t * self.frequency) * self.amplitude
        self.rect.x += self.speed * self.direction

        # Reverse at edges
        if self.rect.x < self.start_x - 40:
            self.direction = 1
        elif self.rect.x > self.start_x + 40:
            self.direction = -1
