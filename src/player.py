import pygame


class Player:
    def __init__(
        self,
        x,
        y,
        size,
        speed,
        max_hp,
        min_alpha=60,
        knockback_duration=0.18,
        knockback_speed=540,
        invincible_duration=0.8,
        blink_interval=0.08,
    ):
        self.rect = pygame.Rect(x, y, size, size)
        self.speed = speed
        self.max_hp = max_hp
        self.hp = max_hp
        self.min_alpha = min_alpha

        self.knockback_duration = knockback_duration
        self.knockback_speed = knockback_speed
        self.invincible_duration = invincible_duration
        self.blink_interval = blink_interval

        self.knockback_timer = 0.0
        self.invincible_timer = 0.0
        self.blink_timer = 0.0
        self.knockback_velocity = pygame.Vector2(0, 0)

    def reset(self, x, y):
        self.rect.center = (x, y)
        self.hp = self.max_hp
        self.knockback_timer = 0.0
        self.invincible_timer = 0.0
        self.blink_timer = 0.0
        self.knockback_velocity.update(0, 0)

    def is_dead(self):
        return self.hp <= 0

    def is_invincible(self):
        return self.invincible_timer > 0


    def get_alpha(self):
        hp_ratio = self.hp / self.max_hp
        return int(self.min_alpha + (255 - self.min_alpha) * hp_ratio)

    def receive_hit(self, amount, attacker_center):
        if self.is_invincible() or self.is_dead():
            return False

        self.hp = max(0, self.hp - amount)

        # 从攻击者方向反向击退
        direction = pygame.Vector2(self.rect.centerx, self.rect.centery) - pygame.Vector2(attacker_center)
        if direction.length_squared() == 0:
            direction = pygame.Vector2(0, -1)
        else:
            direction = direction.normalize()

        self.knockback_velocity = direction * self.knockback_speed
        self.knockback_timer = self.knockback_duration

        # 无敌帧不叠加：每次受击仅重置为固定时长
        self.invincible_timer = self.invincible_duration
        self.blink_timer = 0.0
        return True

    def update(self, dt, keys, bounds_rect: pygame.Rect):
        if self.invincible_timer > 0:
            self.invincible_timer = max(0, self.invincible_timer - dt)
            self.blink_timer += dt

        if self.knockback_timer > 0:
            self.knockback_timer = max(0, self.knockback_timer - dt)
            self.rect.x += int(self.knockback_velocity.x * dt)
            self.rect.y += int(self.knockback_velocity.y * dt)
            self.rect.clamp_ip(bounds_rect)
            return

        dx = dy = 0
        if keys[pygame.K_LEFT] or keys[pygame.K_a]:
            dx -= self.speed * dt
        if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
            dx += self.speed * dt
        if keys[pygame.K_UP] or keys[pygame.K_w]:
            dy -= self.speed * dt
        if keys[pygame.K_DOWN] or keys[pygame.K_s]:
            dy += self.speed * dt

        self.rect.x += int(dx)
        self.rect.y += int(dy)
        self.rect.clamp_ip(bounds_rect)

    def draw(self, screen, color):
        # 无敌闪烁：一半时间可见，一半时间隐藏
        if self.is_invincible() and self.blink_interval > 0:
            phase = int(self.blink_timer / self.blink_interval) % 2
            if phase == 1:
                return

        alpha = self.get_alpha()
        surface = pygame.Surface(self.rect.size, pygame.SRCALPHA)
        surface.fill((*color, alpha))
        screen.blit(surface, self.rect.topleft)