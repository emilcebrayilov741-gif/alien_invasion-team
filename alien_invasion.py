import pygame
from pygame.sprite import Group
from settings import Settings
from ship import Ship
import game_functions as gf

def run_game():
    pygame.init()
    ai_settings = Settings()

    info = pygame.display.Info()
    ai_settings.screen_width = info.current_w
    ai_settings.screen_height = info.current_h
    screen = pygame.display.set_mode(
        (ai_settings.screen_width, ai_settings.screen_height),
        pygame.FULLSCREEN
    )
    pygame.display.set_caption("Alien Invasion - Tactical Campaign")
    clock = pygame.time.Clock()

    ship = Ship(ai_settings, screen)
    bullets = Group()
    missiles = Group()
    aliens = Group()
    enemy_bullets = Group()
    meteors = Group()
    stars = gf.create_stars(ai_settings)

    state = {
        'mission': 1,
        'score': 0,
        'hp': ai_settings.ship_max_hp,
        'kills': 0,
        'target_kills': 20,
        'spawned': 0,
        'status': 'PLAYING',
        'transition_timer': 120
    }

    gf.setup_mission(ai_settings, screen, aliens, state)

    while True:
        gf.check_events(ai_settings, screen, ship, bullets, missiles, state, aliens, enemy_bullets, meteors)

        if state['status'] == 'PLAYING':
            if state['transition_timer'] > 0:
                state['transition_timer'] -= 1
            else:
                gf.update_gameplay(ai_settings, screen, ship, aliens, bullets, missiles, enemy_bullets, meteors, state)

        gf.update_screen(ai_settings, screen, ship, aliens, bullets, missiles, enemy_bullets, meteors, stars, state, clock)
        clock.tick(120)

if __name__ == '__main__':
    run_game()