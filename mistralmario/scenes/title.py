import pygame
from mistralmario.scenes.base import Scene
from mistralmario.scenes.game import GameScene
from mistralmario.utils.assets import load_levels


class TitleScene(Scene):
    def __init__(self, game):
        super().__init__(game)
        self.big_font = pygame.font.Font(None, 36)
        self.font = pygame.font.Font(None, 18)
        self.small_font = pygame.font.Font(None, 14)
        self.levels = load_levels()
        self.selected_level = 0
        self.timer = 0

    def handle_event(self, event):
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_UP:
                self.selected_level = (self.selected_level - 1) % len(self.levels)
            elif event.key == pygame.K_DOWN:
                self.selected_level = (self.selected_level + 1) % len(self.levels)
            elif event.key in (pygame.K_RETURN, pygame.K_z):
                self.game.change_scene(
                    GameScene(self.game, self.levels[self.selected_level], self.selected_level)
                )
            elif event.key == pygame.K_ESCAPE:
                self.game.running = False

    def update(self):
        self.timer += 1

    def render(self, surface):
        w, h = surface.get_size()

        # Gradient sky background
        for y in range(h):
            r = int(20 + (y / h) * 40)
            g = int(20 + (y / h) * 30)
            b = int(80 + (y / h) * 120)
            pygame.draw.line(surface, (r, g, b), (0, y), (w, y))

        # Title with shadow
        title_shadow = self.big_font.render("MistralMario", True, (30, 30, 80))
        title = self.big_font.render("MistralMario", True, (255, 220, 80))
        cx = w // 2
        surface.blit(title_shadow, (cx - title.get_width() // 2 + 2, 32))
        surface.blit(title, (cx - title.get_width() // 2, 30))

        # Subtitle
        sub = self.small_font.render("A Classic Platformer", True, (180, 180, 220))
        surface.blit(sub, (cx - sub.get_width() // 2, 56))

        # Level list
        list_y = 80
        for i, level in enumerate(self.levels):
            selected = i == self.selected_level
            if selected:
                # Selection highlight
                highlight = pygame.Surface((180, 20), pygame.SRCALPHA)
                highlight.fill((255, 255, 255, 30))
                surface.blit(highlight, (cx - 90, list_y + i * 24 - 2))

                # Blinking arrow
                if (self.timer // 20) % 2 == 0:
                    arrow = self.font.render("►", True, (255, 220, 80))
                    surface.blit(arrow, (cx - 85, list_y + i * 24))

            color = (255, 255, 100) if selected else (200, 200, 220)
            level_text = self.font.render(f"World {i + 1}: {level['name']}", True, color)
            surface.blit(level_text, (cx - level_text.get_width() // 2, list_y + i * 24))

        # Best score for selected level
        if self.levels:
            name = self.levels[self.selected_level]["name"]
            best = self.game.save_system.data.get("best_scores", {}).get(name, 0)
            if best > 0:
                best_text = self.small_font.render(f"Best: {best}", True, (150, 200, 150))
                surface.blit(best_text, (cx - best_text.get_width() // 2, list_y + len(self.levels) * 24 + 8))

        # Controls hint
        hint_y = h - 30
        controls = self.small_font.render("↑↓ Select   ENTER Start   ESC Quit", True, (130, 130, 170))
        surface.blit(controls, (cx - controls.get_width() // 2, hint_y))
