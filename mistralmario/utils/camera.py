import pygame


class Camera:
    def __init__(self, width, height):
        self.rect = pygame.Rect(0, 0, 400, 225)
        self.width = width
        self.height = height
        self.smoothing = 0.1

    def update(self, target):
        target_x = target.rect.centerx - self.rect.width // 2
        target_y = target.rect.centery - self.rect.height // 2

        self.rect.x += (target_x - self.rect.x) * self.smoothing
        self.rect.y += (target_y - self.rect.y) * self.smoothing

        self.rect.x = max(0, min(self.rect.x, self.width - self.rect.width))
        self.rect.y = max(0, min(self.rect.y, self.height - self.rect.height))
