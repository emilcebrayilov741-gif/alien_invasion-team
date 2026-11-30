import random
import pygame

class Ship:
    """Oyunçunun idarə etdiyi kosmik gəmi."""

    def __init__(self, ai_settings, screen):
        self.screen = screen
        self.ai_settings = ai_settings

        raw_image = pygame.image.load('image/ship.png').convert_alpha()
        self.image = pygame.transform.scale(raw_image, (68, 68))
        self._remove_checkerboard_bg()

        self.rect = self.image.get_rect()
        self.screen_rect = screen.get_rect()

        self.moving_right = False
        self.moving_left = False
        self.moving_up = False
        self.moving_down = False

        self.invulnerable_timer = 0
        self.reset_position()

    def reset_position(self):
        """Gəmini başlanğıc nöqtəsinə qaytarır."""
        self.rect.centerx = self.screen_rect.centerx
        self.rect.bottom = self.screen_rect.bottom - 25
        self.center_x = float(self.rect.centerx)
        self.center_y = float(self.rect.centery)

    def _remove_checkerboard_bg(self):
        """Şəklin arxasındakı ağ-boz dama fonunu təmizləyir."""
        w, h = self.image.get_size()
        for x in range(w):
            for y in range(h):
                r, g, b, a = self.image.get_at((x, y))
                if r > 180 and g > 180 and b > 180 and abs(r - g) < 15 and abs(g - b) < 15:
                    self.image.set_at((x, y), (0, 0, 0, 0))

    def update(self):
        if self.invulnerable_timer > 0:
            self.invulnerable_timer -= 1

        if self.moving_right and self.rect.right < self.screen_rect.right:
            self.center_x += self.ai_settings.ship_speed
        if self.moving_left and self.rect.left > 0:
            self.center_x -= self.ai_settings.ship_speed
        if self.moving_up and self.rect.top > 45:
            self.center_y -= self.ai_settings.ship_speed
        if self.moving_down and self.rect.bottom < self.screen_rect.bottom - 10:
            self.center_y += self.ai_settings.ship_speed

        self.rect.centerx = self.center_x
        self.rect.centery = self.center_y

    def draw_thruster(self):
        flame_len = random.randint(14, 26) if self.moving_up else random.randint(8, 15)
        cx = self.rect.centerx
        bottom = self.rect.bottom - 4

        outer_points = [(cx - 10, bottom), (cx + 10, bottom), (cx, bottom + flame_len)]
        inner_points = [(cx - 5, bottom), (cx + 5, bottom), (cx, bottom + int(flame_len * 0.6))]
        pygame.draw.polygon(self.screen, (255, 110, 20), outer_points)
        pygame.draw.polygon(self.screen, (255, 240, 120), inner_points)

    def blitme(self):
        # Zədə aldıqdan sonra qısa müddət yanıb-sönmə effekti
        if self.invulnerable_timer > 0 and (self.invulnerable_timer // 6) % 2 == 0:
            return
        self.draw_thruster()
        self.screen.blit(self.image, self.rect)