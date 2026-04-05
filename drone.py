import math 
from configs import *

class Drone:
    def __init__(self, x, y, role="follower"):
        self.x = x
        self.y = y
        self.vx = 0
        self.vy = 0
        self.role = role
        self.is_alive = True
        self.speed_limit = 5.0
        self.color = BLUE
        self.target_node = None # For hierarchical tracking

    def update_color(self):
        if not self.is_alive:
            self.color = GRAY
        elif self.role == "leader":
            self.color = RED
        elif self.role == "co_leader":
            self.color = ORANGE
        else:
            self.color = BLUE

    def move_towards(self, tx, ty, speed_factor=0.05):
        if not self.is_alive:
            self.vx, self.vy = 0, 0
            return
        
        dx, dy = tx - self.x, ty - self.y
        dist = math.hypot(dx, dy)
        
        if dist > 0:
            self.vx += (dx / dist) * speed_factor
            self.vy += (dy / dist) * speed_factor

    def apply_separation(self, others, min_dist=30):
        if not self.is_alive: return
        for other in others:
            if other is not self and other.is_alive:
                dx, dy = self.x - other.x, self.y - other.y
                dist = math.hypot(dx, dy)
                if 0 < dist < min_dist:
                    self.vx += (dx / dist) * 0.5
                    self.vy += (dy / dist) * 0.5

    def update_physics(self):
        if not self.is_alive: return
        
        # Apply friction
        self.vx *= 0.9
        self.vy *= 0.9
        
        # Speed limit
        speed = math.hypot(self.vx, self.vy)
        if speed > self.speed_limit:
            self.vx = (self.vx / speed) * self.speed_limit
            self.vy = (self.vy / speed) * self.speed_limit
            
        self.x += self.vx
        self.y += self.vy