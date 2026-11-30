import random
import pygame
from pygame.sprite import Sprite

class Bullet(Sprite):
    """Oyunçunun plazma lazer gülləsi."""

    def __init__(self, ai_settings, screen, ship, offset_x=0):
        super().__init__()
        self.screen = screen

        self.rect = pygame.Rect(0, 0, ai_settings.bullet_width,
                                ai_settings.bullet_height)
        self.rect.centerx = ship.rect.centerx + offset_x
        self.rect.top = ship.rect.top + 8

        self.y = float(self.rect.y)
        self.color = ai_settings.bullet_color
        self.core_color = ai_settings.bullet_core_color
        self.speed = ai_settings.bullet_speed

    def update(self):
        self.y -= self.speed
        self.rect.y = self.y

    def draw_bullet(self):
        pygame.draw.rect(self.screen, self.color, self.rect, border_radius=2)
        inner_rect = self.rect.inflate(-2, -4)
        pygame.draw.rect(self.screen, self.core_color, inner_rect, border_radius=1)


class Missile(Sprite):
    """Getdikcə sürətlənən ağır raket."""

    def __init__(self, ai_settings, screen, ship):
        super().__init__()
        self.screen = screen
        self.ai_settings = ai_settings

        self.rect = pygame.Rect(0, 0, 10, 28)
        self.rect.centerx = ship.rect.centerx
        self.rect.top = ship.rect.top - 5

        self.y = float(self.rect.y)
        self.speed = ai_settings.missile_speed

    def update(self):
        self.speed += self.ai_settings.missile_acceleration
        self.y -= self.speed
        self.rect.y = self.y

    def draw_missile(self):
        cx = self.rect.centerx
        top = self.rect.top
        bottom = self.rect.bottom

        flame_len = random.randint(12, 24)
        flame_points = [(cx - 4, bottom), (cx + 4, bottom), (cx, bottom + flame_len)]
        pygame.draw.polygon(self.screen, (255, 90, 0), flame_points)
        pygame.draw.circle(self.screen, (255, 240, 150), (cx, bottom + 3), 3)

        body_rect = pygame.Rect(cx - 4, top + 8, 8, 20)
        pygame.draw.rect(self.screen, (210, 215, 225), body_rect, border_radius=2)
        pygame.draw.polygon(self.screen, (220, 40, 40), [(cx - 4, bottom - 6), (cx - 8, bottom), (cx - 4, bottom)])
        pygame.draw.polygon(self.screen, (220, 40, 40), [(cx + 4, bottom - 6), (cx + 8, bottom), (cx + 4, bottom)])
        nose_points = [(cx, top), (cx - 4, top + 8), (cx + 4, top + 8)]
        pygame.draw.polygon(self.screen, (255, 45, 45), nose_points)


class EnemyBullet(Sprite):
    """Yadplanetlilərin aşağı doğru atdığı qırmızı enerji gülləsi."""

    def __init__(self, ai_settings, screen, alien):
        super().__init__()
        self.screen = screen
        self.rect = pygame.Rect(0, 0, 5, 16)
        self.rect.centerx = alien.rect.centerx
        self.rect.top = alien.rect.bottom

        self.y = float(self.rect.y)
        self.speed = ai_settings.enemy_bullet_speed

    def update(self):
        self.y += self.speed
        self.rect.y = self.y

    def draw_bullet(self):
        pygame.draw.rect(self.screen, (255, 50, 70), self.rect, border_radius=2)
        inner = self.rect.inflate(-2, -4)
        pygame.draw.rect(self.screen, (255, 210, 210), inner, border_radius=1)