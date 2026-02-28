import pygame
import sys
from mistralmario.scenes.title import TitleScene
from mistralmario.scenes.game import GameScene
from mistralmario.utils.assets import load_levels
from mistralmario.utils.save import SaveSystem


class Game:
    def __init__(self, seed=None):
        self.screen = pygame.display.set_mode((800, 450))
        self.internal_res = (400, 225)
        self.render_surface = pygame.Surface(self.internal_res)
        self.clock = pygame.time.Clock()
        self.running = True
        self.seed = seed
        self.save_system = SaveSystem()
        self.levels = load_levels()
        self.current_scene = TitleScene(self)

    def run(self):
        while self.running:
            self.handle_events()
            self.update()
            self.render()
            self.clock.tick(60)
        pygame.quit()
        sys.exit()

    def handle_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
            self.current_scene.handle_event(event)

    def update(self):
        self.current_scene.update()

    def render(self):
        self.render_surface.fill((0, 0, 0))
        self.current_scene.render(self.render_surface)
        scaled = pygame.transform.scale(self.render_surface, self.screen.get_size())
        self.screen.blit(scaled, (0, 0))
        pygame.display.flip()

    def change_scene(self, scene):
        self.current_scene = scene
