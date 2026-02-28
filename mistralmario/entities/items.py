import pygame
from mistralmario.entities.base import Entity
from mistralmario.constants import EntityType


class Coin(Entity):
    def __init__(self, x, y):
        super().__init__(x, y, 12, 14, EntityType.COIN)
        self._draw_sprite()
        self.anim_timer = 0
        self.base_y = y

    def _draw_sprite(self):
        self.image = pygame.Surface((12, 14), pygame.SRCALPHA)
        pygame.draw.ellipse(self.image, (255, 215, 0), (1, 1, 10, 12))
        pygame.draw.ellipse(self.image, (255, 255, 150), (3, 3, 6, 8))
        pygame.draw.ellipse(self.image, (255, 215, 0), (1, 1, 10, 12), 1)

    def update(self, tiles, entities):
        # Gentle bobbing animation
        self.anim_timer += 1
        import math
        self.rect.y = self.base_y + int(math.sin(self.anim_timer * 0.08) * 2)


class Mushroom(Entity):
    def __init__(self, x, y):
        super().__init__(x, y, 16, 16, EntityType.MUSHROOM)
        self._draw_sprite()
        self.speed = 1
        self.direction = 1

    def _draw_sprite(self):
        self.image = pygame.Surface((16, 16), pygame.SRCALPHA)
        # Red cap
        pygame.draw.ellipse(self.image, (220, 30, 30), (0, 0, 16, 10))
        # White spots
        pygame.draw.circle(self.image, (255, 255, 255), (5, 4), 2)
        pygame.draw.circle(self.image, (255, 255, 255), (11, 4), 2)
        # Stem
        pygame.draw.rect(self.image, (255, 230, 200), (4, 8, 8, 8))
        # Eyes
        pygame.draw.circle(self.image, (0, 0, 0), (6, 11), 1)
        pygame.draw.circle(self.image, (0, 0, 0), (10, 11), 1)

    def update(self, tiles, entities):
        self.velocity.y += self.gravity
        self.rect.x += self.speed * self.direction
        self._check_wall_collision(tiles)
        self.rect.y += self.velocity.y
        self._check_ground_collision(tiles)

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
                        if self.speed > 0:
                            self.rect.right = tile_rect.left
                            self.direction = -1
                        elif self.speed < 0:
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


class FireFlower(Entity):
    def __init__(self, x, y):
        super().__init__(x, y, 14, 16, EntityType.FIRE_FLOWER)
        self._draw_sprite()
        self.anim_timer = 0

    def _draw_sprite(self):
        self.image = pygame.Surface((14, 16), pygame.SRCALPHA)
        # Stem
        pygame.draw.rect(self.image, (0, 160, 0), (6, 8, 2, 8))
        # Petals
        pygame.draw.circle(self.image, (255, 100, 0), (7, 5), 5)
        pygame.draw.circle(self.image, (255, 200, 0), (7, 5), 3)
        # Leaves
        pygame.draw.ellipse(self.image, (0, 180, 0), (1, 11, 5, 3))
        pygame.draw.ellipse(self.image, (0, 180, 0), (8, 11, 5, 3))

    def update(self, tiles, entities):
        self.anim_timer += 1


class OneUp(Entity):
    def __init__(self, x, y):
        super().__init__(x, y, 16, 16, EntityType.ONE_UP)
        self._draw_sprite()

    def _draw_sprite(self):
        self.image = pygame.Surface((16, 16), pygame.SRCALPHA)
        # Green cap
        pygame.draw.ellipse(self.image, (30, 200, 30), (0, 0, 16, 10))
        # White spots
        pygame.draw.circle(self.image, (255, 255, 255), (5, 4), 2)
        pygame.draw.circle(self.image, (255, 255, 255), (11, 4), 2)
        # Stem
        pygame.draw.rect(self.image, (255, 230, 200), (4, 8, 8, 8))
        # "1UP" text
        font = pygame.font.Font(None, 10)
        text = font.render("1UP", True, (0, 100, 0))
        self.image.blit(text, (2, 0))

    def update(self, tiles, entities):
        # Apply gravity so it falls
        self.velocity.y += self.gravity
        self.rect.y += self.velocity.y
        self._check_ground_collision(tiles)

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


class Star(Entity):
    def __init__(self, x, y):
        super().__init__(x, y, 14, 14, EntityType.STAR)
        self._draw_sprite()
        self.speed = 2
        self.direction = 1
        self.velocity = pygame.Vector2(0, 0)
        self.jump_power = -5

    def _draw_sprite(self):
        self.image = pygame.Surface((14, 14), pygame.SRCALPHA)
        # Star shape (simplified)
        t = pygame.time.get_ticks()
        colors = [(255, 255, 0), (255, 200, 0), (255, 255, 100)]
        color = colors[(t // 100) % len(colors)]
        pygame.draw.polygon(self.image, color, [
            (7, 0), (9, 5), (14, 5), (10, 8), (12, 14), (7, 10), (2, 14), (4, 8), (0, 5), (5, 5)
        ])

    def update(self, tiles, entities):
        self._draw_sprite()
        self.rect.x += self.speed * self.direction
        self.velocity.y += 0.5
        self.rect.y += self.velocity.y

        self._check_wall_collision(tiles)
        self._check_ground_collision(tiles)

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
                        if self.speed > 0:
                            self.rect.right = tile_rect.left
                            self.direction = -1
                        elif self.speed < 0:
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
                        self.velocity.y = self.jump_power
