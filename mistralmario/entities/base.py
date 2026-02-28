import pygame
from mistralmario.constants import EntityType


class Entity(pygame.sprite.Sprite):
    def __init__(self, x, y, width, height, type):
        super().__init__()
        self.image = pygame.Surface((width, height))
        self.rect = self.image.get_rect(topleft=(x, y))
        self.type = type
        self.velocity = pygame.Vector2(0, 0)
        self.gravity = 0.5
        self.friction = 0.8
        self.max_speed = 3

    def update(self, tiles, entities):
        pass

    def render(self, surface, camera):
        surface.blit(
            self.image, (self.rect.x - camera.rect.x, self.rect.y - camera.rect.y)
        )
