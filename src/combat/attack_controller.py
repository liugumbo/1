import pygame

from src.combat.attack_defs import ATTACK_DEFS
from src.combat.projectile import Projectile


class AttackController:
    def __init__(self, attack_id, owner_faction):
        if attack_id not in ATTACK_DEFS:
            raise ValueError(f"Unknown attack id: {attack_id}")
        self.attack_id = attack_id
        self.owner_faction = owner_faction
        self.cooldown_timer = 0.0

    @property
    def attack_def(self):
        return ATTACK_DEFS[self.attack_id]

    def reset(self):
        self.cooldown_timer = 0.0

    def update(self, dt):
        self.cooldown_timer = max(0, self.cooldown_timer - dt)

    def try_fire(self, origin):
        if self.cooldown_timer > 0:
            return None

        data = self.attack_def
        direction = pygame.Vector2(data["direction"])
        if direction.length_squared() == 0:
            direction = pygame.Vector2(0, -1)
        else:
            direction = direction.normalize()

        velocity = direction * data["speed"]
        projectile = Projectile(
            x=origin[0],
            y=origin[1],
            size=data["size"],
            velocity=velocity,
            damage=data["damage"],
            lifetime=data["lifetime"],
            owner_faction=self.owner_faction,
            color=data["color"],
        )

        self.cooldown_timer = data["cooldown"]
        return projectile
