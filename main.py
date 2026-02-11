import pygame
import sys

from src.settings import *
from src.player import Player
from src.enemy import spawn_enemy
from src.combat.attack_controller import AttackController

pygame.init()
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Dodge Game")
clock = pygame.time.Clock()
font = pygame.font.Font(None, 48)
small_font = pygame.font.Font(None, 32)

bounds = pygame.Rect(0, 0, WIDTH, HEIGHT)

player = Player(
    WIDTH // 2 - PLAYER_SIZE // 2,
    HEIGHT - 100,
    PLAYER_SIZE,
    PLAYER_SPEED,
    PLAYER_MAX_HP,
    knockback_duration=PLAYER_KNOCKBACK_DURATION,
    knockback_speed=PLAYER_KNOCKBACK_SPEED,
    invincible_duration=PLAYER_INVINCIBLE_DURATION,
    blink_interval=PLAYER_INVINCIBLE_BLINK_INTERVAL,
)
enemies = []
projectiles = []
player_attack = AttackController("player_basic_shot", owner_faction="player")

spawn_timer = 0.0
alive_time = 0.0
game_over = False

running = True
while running:
    dt = clock.tick(FPS) / 1000

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

        # Game Over 后按 R 重开
        if event.type == pygame.KEYDOWN and game_over:
            if event.key == pygame.K_r:
                enemies.clear()
                projectiles.clear()
                player.reset(WIDTH // 2, HEIGHT - 100)
                player_attack.reset()
                spawn_timer = 0.0
                alive_time = 0.0
                game_over = False

    keys = pygame.key.get_pressed()

    if not game_over:
        alive_time += dt

        # 玩家更新（击退期间失控）
        player.update(dt, keys, bounds)

        player_attack.update(dt)
        if keys[pygame.K_SPACE]:
            projectile = player_attack.try_fire(player.rect.midtop)
            if projectile is not None:
                projectiles.append(projectile)

        # 敌人生成
        spawn_timer += dt
        if spawn_timer >= SPAWN_INTERVAL:
            spawn_timer = 0.0
            enemies.append(
                spawn_enemy(
                    WIDTH,
                    ENEMY_W,
                    ENEMY_H,
                    ENEMY_SPEED_MIN,
                    ENEMY_SPEED_MAX,
                    ENEMY_MAX_HP,
                )
            )

        # 敌人更新 + 碰撞检测 + 移除
        next_projectiles = []
        for projectile in projectiles:
            projectile.update(dt)
            if projectile.is_expired(bounds):
                continue

            has_hit = False
            if projectile.owner_faction == "player":
                for e in enemies:
                    if e.rect.colliderect(projectile.rect):
                        e.take_damage(projectile.damage)
                        has_hit = True
                        break

            if not has_hit:
                next_projectiles.append(projectile)

        projectiles = next_projectiles

        # 敌人更新 + 碰撞检测 + 移除
        next_enemies = []
        for e in enemies:
            e.update(dt)

            if player.rect.colliderect(e.rect):
                was_invincible = player.is_invincible()
                got_hit = player.receive_hit(CONTACT_DAMAGE_TO_PLAYER, e.rect.center)

                # 玩家无敌帧期间不能造成伤害（进入无敌前的正常状态可造成接触伤害）
                if got_hit and not was_invincible:
                    e.take_damage(CONTACT_DAMAGE_TO_ENEMY)

            if not e.is_dead() and not e.is_offscreen(HEIGHT):
                next_enemies.append(e)

        enemies = next_enemies

        if player.is_dead():
            game_over = True

    # 渲染
    screen.fill(BG_COLOR)

    player.draw(screen, PLAYER_COLOR)
    for projectile in projectiles:
        projectile.draw(screen)

    for e in enemies:
        e.draw(screen, ENEMY_COLOR)

    # UI：存活时间 & 玩家生命值
    time_text = font.render(f"Time: {alive_time:.1f}", True, (200, 200, 200))
    hp_text = small_font.render(f"HP: {player.hp}/{player.max_hp}", True, (200, 200, 200))
    screen.blit(time_text, (20, 20))
    screen.blit(hp_text, (20, 70))

    if game_over:
        over_text = font.render("GAME OVER - Press R", True, (255, 255, 255))
        rect = over_text.get_rect(center=(WIDTH // 2, HEIGHT // 2))
        screen.blit(over_text, rect)

    pygame.display.flip()

pygame.quit()
sys.exit()