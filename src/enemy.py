import pygame
import random


class Enemy:
    def __init__(self, x, y, w, h, speed, max_hp, min_alpha=60):
        self.rect = pygame.Rect(x, y, w, h)
        self.speed = speed
        self.max_hp = max_hp
        self.hp = max_hp
        self.min_alpha = min_alpha

    def update(self, dt):
        self.rect.y += int(self.speed * dt)

    def take_damage(self, amount=1):
        self.hp = max(0, self.hp - amount)

    def is_dead(self):
        return self.hp <= 0

    def get_alpha(self):
        hp_ratio = self.hp / self.max_hp
        return int(self.min_alpha + (255 - self.min_alpha) * hp_ratio)

    def draw(self, screen, color):
        alpha = self.get_alpha()
        surface = pygame.Surface(self.rect.size, pygame.SRCALPHA)
        surface.fill((*color, alpha))
        screen.blit(surface, self.rect.topleft)

    def is_offscreen(self, height):
        return self.rect.top > height


def spawn_enemy(width, enemy_w, enemy_h, speed_min, speed_max, enemy_hp):
    x = random.randint(0, width - enemy_w)
    y = -enemy_h
    speed = random.randint(speed_min, speed_max)
    return Enemy(x, y, enemy_w, enemy_h, speed, enemy_hp)