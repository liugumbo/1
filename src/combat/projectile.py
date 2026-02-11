import pygame


class Projectile:
    def __init__(
        self,
        x,
        y,
        size,
        velocity,
        damage,
        lifetime,
        owner_faction,
        color,
    ):
        self.position = pygame.Vector2(x, y)
        self.rect = pygame.Rect(0, 0, size[0], size[1])
        self.rect.center = (int(x), int(y))
        self.velocity = pygame.Vector2(velocity)
        self.damage = damage
        self.lifetime = lifetime
        self.owner_faction = owner_faction
        self.color = color

    def update(self, dt):
        self.lifetime = max(0, self.lifetime - dt)
        self.position += self.velocity * dt
        self.rect.center = (int(self.position.x), int(self.position.y))

    def is_expired(self, bounds_rect: pygame.Rect):
        if self.lifetime <= 0:
            return True
        return not bounds_rect.colliderect(self.rect)

    def draw(self, screen):
        pygame.draw.rect(screen, self.color, self.rect)