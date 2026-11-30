import random
import math
import pygame
from pygame.sprite import Sprite

class Alien(Sprite):
    """Dağınıq manevr edən düşmən qırıcı gəmisi."""

    def __init__(self, ai_settings, screen, speed_mult=1.0):
        super().__init__()
        self.screen = screen
        self.ai_settings = ai_settings

        # Düşmən qırıcı gəmisi dizaynı (54x54 piksel)
        self.image = pygame.Surface((54, 54), pygame.SRCALPHA)
        pygame.draw.polygon(self.image, (180, 35, 45), [(27, 50), (4, 14), (27, 24), (50, 14)])
        pygame.draw.polygon(self.image, (90, 95, 110), [(27, 46), (16, 10), (27, 18), (38, 10)])
        pygame.draw.ellipse(self.image, (255, 190, 30), (22, 22, 10, 16))
        pygame.draw.rect(self.image, (255, 70, 70), (6, 12, 4, 12))
        pygame.draw.rect(self.image, (255, 70, 70), (44, 12, 4, 12))
        pygame.draw.circle(self.image, (0, 220, 255), (21, 11), 3)
        pygame.draw.circle(self.image, (0, 220, 255), (33, 11), 3)

        self.rect = self.image.get_rect()
        self.rect.x = random.randint(40, ai_settings.screen_width - 90)
        self.rect.y = random.randint(-120, -40)

        self.x = float(self.rect.x)
        self.y = float(self.rect.y)

        self.speed_y = random.uniform(0.7, 1.35) * speed_mult
        self.speed_x = random.uniform(1.0, 2.2) * random.choice([-1, 1]) * speed_mult
        self.wave_offset = random.uniform(0, 6.28)

    def update(self):
        self.y += self.speed_y
        self.wave_offset += 0.03
        self.x += self.speed_x + math.sin(self.wave_offset) * 0.8

        if self.x <= 15:
            self.x = 15
            self.speed_x = abs(self.speed_x)
        elif self.x >= self.ai_settings.screen_width - self.rect.width - 15:
            self.x = self.ai_settings.screen_width - self.rect.width - 15
            self.speed_x = -abs(self.speed_x)

        self.rect.x = int(self.x)
        self.rect.y = int(self.y)


class Meteor(Sprite):
    """Lazer keçirməyən, 2 ağır raketlə çatlayıb parçalanan qaya meteor."""

    def __init__(self, ai_settings, screen):
        super().__init__()
        self.screen = screen
        self.ai_settings = ai_settings

        self.radius = random.randint(24, 38)
        size = self.radius * 2 + 6
        self.original_image = pygame.Surface((size, size), pygame.SRCALPHA)

        cx, cy = size // 2, size // 2
        points = []
        num_vertices = 10
        for i in range(num_vertices):
            angle = (2 * math.pi / num_vertices) * i
            r = self.radius * random.uniform(0.8, 1.0)
            px = cx + int(r * math.cos(angle))
            py = cy + int(r * math.sin(angle))
            points.append((px, py))

        pygame.draw.polygon(self.original_image, (95, 82, 74), points)
        pygame.draw.polygon(self.original_image, (145, 125, 110), points, 3)
        pygame.draw.circle(self.original_image, (65, 55, 48), (cx - 6, cy - 5), max(4, self.radius // 4))
        pygame.draw.circle(self.original_image, (75, 62, 55), (cx + 7, cy + 6), max(3, self.radius // 5))

        self.image = self.original_image
        self.rect = self.image.get_rect()
        self.rect.x = random.randint(40, ai_settings.screen_width - 80)
        self.rect.y = -size

        self.x = float(self.rect.x)
        self.y = float(self.rect.y)
        self.speed_y = random.uniform(1.6, 3.0)
        self.speed_x = random.uniform(-0.6, 0.6)
        self.angle = 0
        self.rot_speed = random.uniform(-2.0, 2.0)

        # Yalnız 2 ağır raketlə qırılır
        self.hp = 2

    def add_crack_visual(self):
        """İlk raket dəydikdə meteorun üzərinə dərin çatlar çəkir və geri itələyir."""
        w, h = self.original_image.get_size()
        cx, cy = w // 2, h // 2
        pygame.draw.line(self.original_image, (30, 20, 15), (cx - 14, cy - 16), (cx + 2, cy), 5)
        pygame.draw.line(self.original_image, (30, 20, 15), (cx + 2, cy), (cx + 15, cy + 16), 5)
        pygame.draw.line(self.original_image, (255, 100, 10), (cx - 14, cy - 16), (cx + 2, cy), 2)
        pygame.draw.line(self.original_image, (255, 200, 40), (cx + 2, cy), (cx + 15, cy + 16), 2)
        pygame.draw.line(self.original_image, (255, 120, 20), (cx + 2, cy), (cx - 10, cy + 12), 2)
        self.y -= 12

    def update(self):
        self.y += self.speed_y
        self.x += self.speed_x
        self.angle = (self.angle + self.rot_speed) % 360

        old_center = (int(self.x), int(self.y))
        self.image = pygame.transform.rotate(self.original_image, self.angle)
        self.rect = self.image.get_rect(center=old_center)