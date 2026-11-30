class Settings:
    """Oyun üçün bütün tənzimləmələri saxlayan sinif."""

    def __init__(self):
        # Ekran parametrləri
        self.screen_width = 1200
        self.screen_height = 800
        self.bg_color = (8, 10, 24)

        # Ulduz fonu
        self.star_count = 90
        self.star_min_speed = 0.3
        self.star_max_speed = 1.8

        # Gəmi parametrləri
        self.ship_speed = 2.8
        self.ship_max_hp = 3

        # Oyunçu Lazer parametrləri (Space)
        self.bullet_speed = 5.5
        self.bullet_width = 4
        self.bullet_height = 22
        self.bullet_color = (0, 255, 220)
        self.bullet_core_color = (255, 255, 255)
        self.bullets_allowed = 8

        # Ağır Raket parametrləri (E və ya Enter)
        self.missile_speed = 1.6
        self.missile_acceleration = 0.09
        self.missiles_allowed = 3

        # Düşmən atəşi və meteor parametrləri
        self.enemy_bullet_speed = 3.2
        self.total_missions = 3