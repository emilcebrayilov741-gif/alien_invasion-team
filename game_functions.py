import sys
import random
import pygame
from bullet import Bullet, Missile, EnemyBullet
from alien import Alien, Meteor

def create_stars(ai_settings):
    stars = []
    for _ in range(ai_settings.star_count):
        x = random.randint(0, ai_settings.screen_width)
        y = random.randint(0, ai_settings.screen_height)
        speed = random.uniform(ai_settings.star_min_speed, ai_settings.star_max_speed)
        size = 1 if speed < 0.9 else 2
        stars.append([x, y, speed, size])
    return stars

def update_and_draw_stars(ai_settings, screen, stars, paused=False):
    for star in stars:
        if not paused:
            star[1] += star[2]
            if star[1] > ai_settings.screen_height:
                star[1] = 0
                star[0] = random.randint(0, ai_settings.screen_width)
        brightness = 130 if star[3] == 1 else 245
        pygame.draw.circle(screen, (brightness, brightness, 255), (int(star[0]), int(star[1])), star[3])

def setup_mission(ai_settings, screen, aliens, state):
    """Missiya hədəfini təyin edir və ilk düşmən qırıcılarını göndərir."""
    aliens.empty()
    state['kills'] = 0
    state['target_kills'] = 10 + (state['mission'] * 10)
    state['spawned'] = 0

    initial_count = 4 + state['mission']
    speed_mult = 0.85 + (state['mission'] * 0.2)
    for _ in range(initial_count):
        aliens.add(Alien(ai_settings, screen, speed_mult=speed_mult))
        state['spawned'] += 1

def draw_hud(ai_settings, screen, ship, bullets, missiles, state, clock):
    font = pygame.font.SysFont("consolas", 16, bold=True)
    active_ammo = ai_settings.bullets_allowed - len(bullets)
    active_missiles = ai_settings.missiles_allowed - len(missiles)
    hearts = "♥ " * state['hp'] + "♡ " * (ai_settings.ship_max_hp - state['hp'])

    hud_text = (f"MISSION: {state['mission']}/{ai_settings.total_missions}   |   "
                f"TARGETS: {state['kills']}/{state['target_kills']}   |   "
                f"HP: {hearts.strip()}   |   "
                f"SCORE: {state['score']:05d}   |   "
                f"PLASMA: {active_ammo}   |   "
                f"ROCKETS [E]: {active_missiles}   |   "
                f"[P] PAUSE")
    text_surface = font.render(hud_text, True, (130, 220, 255))
    screen.blit(text_surface, (18, 12))
    pygame.draw.line(screen, (30, 50, 90), (0, 38), (ai_settings.screen_width, 38), 1)

def draw_center_banner(ai_settings, screen, title, subtitle, color=(0, 255, 200)):
    overlay = pygame.Surface((ai_settings.screen_width, ai_settings.screen_height), pygame.SRCALPHA)
    overlay.fill((5, 8, 20, 175))
    screen.blit(overlay, (0, 0))

    title_font = pygame.font.SysFont("consolas", 48, bold=True)
    sub_font = pygame.font.SysFont("consolas", 22, bold=True)

    t_surf = title_font.render(title, True, color)
    s_surf = sub_font.render(subtitle, True, (220, 230, 255))

    screen.blit(t_surf, t_surf.get_rect(center=(ai_settings.screen_width // 2, ai_settings.screen_height // 2 - 25)))
    screen.blit(s_surf, s_surf.get_rect(center=(ai_settings.screen_width // 2, ai_settings.screen_height // 2 + 30)))

def check_keydown_events(event, ai_settings, screen, ship, bullets, missiles, state, aliens, enemy_bullets, meteors):
    if event.key == pygame.K_q:
        sys.exit()

    # Pauza (P və ya ESC düyməsi)
    if event.key in (pygame.K_p, pygame.K_ESCAPE):
        if state['status'] == 'PLAYING':
            state['status'] = 'PAUSED'
            # Pauza zamanı gəminin ilişib qalmaması üçün hərəkət bayraqlarını sıfırla
            ship.moving_right = False
            ship.moving_left = False
            ship.moving_up = False
            ship.moving_down = False
        elif state['status'] == 'PAUSED':
            state['status'] = 'PLAYING'
        return

    # Oyun bitibsə R ilə yenidən başlat
    if state['status'] in ('GAME_OVER', 'VICTORY'):
        if event.key == pygame.K_r:
            state['mission'] = 1
            state['score'] = 0
            state['hp'] = ai_settings.ship_max_hp
            state['status'] = 'PLAYING'
            bullets.empty()
            missiles.empty()
            enemy_bullets.empty()
            meteors.empty()
            ship.reset_position()
            setup_mission(ai_settings, screen, aliens, state)
        return

    # Pauza rejimində digər düymələri blokla
    if state['status'] == 'PAUSED':
        return

    if event.key in (pygame.K_RIGHT, pygame.K_d):
        ship.moving_right = True
    elif event.key in (pygame.K_LEFT, pygame.K_a):
        ship.moving_left = True
    elif event.key in (pygame.K_UP, pygame.K_w):
        ship.moving_up = True
    elif event.key in (pygame.K_DOWN, pygame.K_s):
        ship.moving_down = True
    elif event.key == pygame.K_SPACE:
        if len(bullets) <= ai_settings.bullets_allowed - 2:
            bullets.add(
                Bullet(ai_settings, screen, ship, offset_x=-16),
                Bullet(ai_settings, screen, ship, offset_x=16)
            )
    elif event.key in (pygame.K_e, pygame.K_RETURN):
        if len(missiles) < ai_settings.missiles_allowed:
            missiles.add(Missile(ai_settings, screen, ship))

def check_keyup_events(event, ship):
    if event.key in (pygame.K_RIGHT, pygame.K_d):
        ship.moving_right = False
    elif event.key in (pygame.K_LEFT, pygame.K_a):
        ship.moving_left = False
    elif event.key in (pygame.K_UP, pygame.K_w):
        ship.moving_up = False
    elif event.key in (pygame.K_DOWN, pygame.K_s):
        ship.moving_down = False

def check_events(ai_settings, screen, ship, bullets, missiles, state, aliens, enemy_bullets, meteors):
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            sys.exit()
        elif event.type == pygame.KEYDOWN:
            check_keydown_events(event, ai_settings, screen, ship, bullets, missiles, state, aliens, enemy_bullets, meteors)
        elif event.type == pygame.KEYUP:
            check_keyup_events(event, ship)

def damage_ship(ship, state):
    if ship.invulnerable_timer == 0:
        state['hp'] -= 1
        ship.invulnerable_timer = 110
        if state['hp'] <= 0:
            state['status'] = 'GAME_OVER'

def update_gameplay(ai_settings, screen, ship, aliens, bullets, missiles, enemy_bullets, meteors, state):
    ship.update()

    # 1. Oyunçu lazerləri və raketləri
    bullets.update()
    for b in bullets.copy():
        if b.rect.bottom <= 40:
            bullets.remove(b)

    missiles.update()
    for m in missiles.copy():
        if m.rect.bottom <= 40:
            missiles.remove(m)

    # 2. Dağınıq düşmən gəmilərinin hərəkəti və yuxarıdan yenilərinin gəlməsi
    aliens.update()
    for a in aliens.copy():
        if a.rect.top > ai_settings.screen_height:
            a.y = random.randint(-90, -45)
            a.x = random.randint(40, ai_settings.screen_width - 90)
            a.rect.y = int(a.y)
            a.rect.x = int(a.x)

    max_active_enemies = 5 + (state['mission'] * 2)
    remaining_to_kill = state['target_kills'] - state['kills']
    if len(aliens) < min(max_active_enemies, remaining_to_kill):
        if random.random() < 0.04:
            speed_mult = 0.85 + (state['mission'] * 0.2)
            aliens.add(Alien(ai_settings, screen, speed_mult=speed_mult))

    # Düşmən gəmilərinin atəş açması
    fire_chance = 0.015 + (state['mission'] * 0.008)
    visible_aliens = [a for a in aliens.sprites() if 45 < a.rect.top < ai_settings.screen_height - 180]
    if visible_aliens and random.random() < fire_chance and len(enemy_bullets) < 5 + state['mission']:
        shooter = random.choice(visible_aliens)
        enemy_bullets.add(EnemyBullet(ai_settings, screen, shooter))

    enemy_bullets.update()
    for eb in enemy_bullets.copy():
        if eb.rect.top > ai_settings.screen_height:
            enemy_bullets.remove(eb)

    # 3. Meteorlar
    meteor_chance = 0.008 * state['mission']
    if random.random() < meteor_chance and len(meteors) < 3 + state['mission']:
        meteors.add(Meteor(ai_settings, screen))

    meteors.update()
    for met in meteors.copy():
        if met.rect.top > ai_settings.screen_height:
            meteors.remove(met)

    # 4. Lazer və Raketlərin düşmən gəmilərini vurması
    b_hits = pygame.sprite.groupcollide(bullets, aliens, True, True)
    if b_hits:
        for hit_list in b_hits.values():
            count = len(hit_list)
            state['kills'] += count
            state['score'] += 50 * count

    m_hits = pygame.sprite.groupcollide(missiles, aliens, True, True)
    if m_hits:
        for missile, hit_list in m_hits.items():
            state['kills'] += len(hit_list)
            state['score'] += 150 * len(hit_list)
            for alien in aliens.copy():
                if abs(alien.rect.centerx - missile.rect.centerx) < 120 and abs(alien.rect.centery - missile.rect.centery) < 120:
                    aliens.remove(alien)
                    state['kills'] += 1
                    state['score'] += 150

    # 5. Toqquşmalar: Lazer & Raket -> Meteorlar
    pygame.sprite.groupcollide(bullets, meteors, True, False)

    met_m_hits = pygame.sprite.groupcollide(missiles, meteors, True, False)
    for met_list in met_m_hits.values():
        for met in met_list:
            met.hp -= 1
            if met.hp <= 0:
                meteors.remove(met)
                state['score'] += 200
            else:
                met.add_crack_visual()

    # 6. Oyunçu gəmisinin zədə alması
    ship_hitbox = ship.rect.inflate(-18, -18)
    for eb in enemy_bullets.copy():
        if ship_hitbox.colliderect(eb.rect):
            enemy_bullets.remove(eb)
            damage_ship(ship, state)

    for met in meteors.copy():
        if ship_hitbox.colliderect(met.rect.inflate(-10, -10)):
            meteors.remove(met)
            damage_ship(ship, state)

    for alien in aliens.copy():
        if ship_hitbox.colliderect(alien.rect.inflate(-10, -10)):
            aliens.remove(alien)
            state['kills'] += 1
            damage_ship(ship, state)

    # 7. Missiyanın hədəf sayına çatdıqda tamamlanması
    if state['kills'] >= state['target_kills'] and state['status'] == 'PLAYING':
        if state['mission'] < ai_settings.total_missions:
            state['mission'] += 1
            state['transition_timer'] = 140
            bullets.empty()
            missiles.empty()
            enemy_bullets.empty()
            meteors.empty()
            setup_mission(ai_settings, screen, aliens, state)
        else:
            state['status'] = 'VICTORY'

def update_screen(ai_settings, screen, ship, aliens, bullets, missiles, enemy_bullets, meteors, stars, state, clock):
    screen.fill(ai_settings.bg_color)
    is_paused = (state['status'] == 'PAUSED')
    update_and_draw_stars(ai_settings, screen, stars, paused=is_paused)

    for bullet in bullets.sprites():
        bullet.draw_bullet()
    for missile in missiles.sprites():
        missile.draw_missile()
    for eb in enemy_bullets.sprites():
        eb.draw_bullet()

    meteors.draw(screen)
    aliens.draw(screen)
    ship.blitme()
    draw_hud(ai_settings, screen, ship, bullets, missiles, state, clock)

    if state['status'] == 'PAUSED':
        draw_center_banner(
            ai_settings, screen,
            "GAME PAUSED",
            "PRESS [P] OR [ESC] TO RESUME   |   PRESS [Q] TO QUIT",
            color=(130, 220, 255)
        )
    elif state['transition_timer'] > 0:
        draw_center_banner(
            ai_settings, screen,
            f"MISSION {state['mission']}",
            f"DESTROY {10 + state['mission'] * 10} ENEMY FIGHTERS!",
            color=(255, 215, 0)
        )
    elif state['status'] == 'GAME_OVER':
        draw_center_banner(
            ai_settings, screen,
            "MISSION FAILED",
            f"FINAL SCORE: {state['score']}   |   PRESS [R] TO RESTART",
            color=(255, 65, 65)
        )
    elif state['status'] == 'VICTORY':
        draw_center_banner(
            ai_settings, screen,
            "ALL MISSIONS COMPLETED!",
            f"VICTORY SCORE: {state['score']}   |   PRESS [R] TO PLAY AGAIN",
            color=(0, 255, 180)
        )

    pygame.display.flip()