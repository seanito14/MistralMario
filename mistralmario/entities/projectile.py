import pygame
from mistralmario.entities.base import Entity
from mistralmario.constants import EntityType


class Fireball(Entity):
    def __init__(self, x, y, direction):
        super().__init__(x, y, 8, 8, EntityType.FIREBALL)
        self.image.fill((255, 150, 0))
        self.speed = 5 * direction
        self.velocity = pygame.Vector2(0, 0)
        self.bounce_count = 0

    def update(self, tiles, entities):
        self.rect.x += self.speed
        self.velocity.y += 0.2
        self.rect.y += self.velocity.y

        self._check_wall_collision(tiles)
        self._check_ground_collision(tiles)

    def _check_wall_collision(self, tiles):
        for y in range(len(tiles)):
            for x in range(len(tiles[y])):
                tile = tiles[y][x]
                if tile in (1, 2, 3, 4, 7):
                    tile_rect = pygame.Rect(x * 16, y * 16, 16, 16)
                    if self.rect.colliderect(tile_rect):
                        if self.speed > 0:
                            self.rect.right = tile_rect.left
                            self.speed = -5
                        elif self.speed < 0:
                            self.rect.left = tile_rect.right
                            self.speed = 5
                        self.bounce_count += 1
                        if self.bounce_count >= 3:
                            self.kill()

    def _check_ground_collision(self, tiles):
        for y in range(len(tiles)):
            for x in range(len(tiles[y])):
                tile = tiles[y][x]
                if tile in (1, 2, 3, 4, 7):
                    tile_rect = pygame.Rect(x * 16, y * 16, 16, 16)
                    if self.rect.colliderect(tile_rect) and self.velocity.y > 0:
                        self.rect.bottom = tile_rect.top
                        self.velocity.y = -3
