import pygame
import random
from drone import Drone
from configs import *

def build_swarm(num_drones, num_coleaders, mode):
    swarm = []
    for _ in range(num_drones):
        swarm.append(Drone(random.randint(100, 900), random.randint(100, 600)))
        
    if mode == 1: # Leader-Follower
        swarm[0].role = "leader"
        for i in range(1, num_drones):
            swarm[i].target_node = swarm[0]
            
    elif mode == 2: # Co-Leader
        swarm[0].role = "leader"
        co_leaders = []
        for i in range(1, min(num_coleaders + 1, num_drones)):
            swarm[i].role = "co_leader"
            swarm[i].target_node = swarm[0]
            co_leaders.append(swarm[i])
            
        # Assign remaining to co-leaders
        if co_leaders:
            for i in range(num_coleaders + 1, num_drones):
                swarm[i].target_node = random.choice(co_leaders)
                
    elif mode == 3: # Decentralized
        for d in swarm:
            d.role = "decentralized"
            
    for d in swarm:
        d.update_color()
    return swarm

def main():
    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("Swarm Architecture Simulator")
    clock = pygame.time.Clock()
    font = pygame.font.SysFont("Arial", 18)

    # State variables
    mode = 1 # 1: Leader, 2: Co-Leader, 3: Decentralized
    num_drones = 15
    num_coleaders = 2
    swarm = build_swarm(num_drones, num_coleaders, mode)
    running = True

    while running:
        screen.fill(BG_COLOR)
        mx, my = pygame.mouse.get_pos()

        # --- Event Handling ---
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_1:
                    mode = 1
                    swarm = build_swarm(num_drones, num_coleaders, mode)
                elif event.key == pygame.K_2:
                    mode = 2
                    swarm = build_swarm(num_drones, num_coleaders, mode)
                elif event.key == pygame.K_3:
                    mode = 3
                    swarm = build_swarm(num_drones, num_coleaders, mode)
                elif event.key == pygame.K_UP:
                    num_drones = min(50, num_drones + 1)
                    swarm = build_swarm(num_drones, num_coleaders, mode)
                elif event.key == pygame.K_DOWN:
                    num_drones = max(3, num_drones - 1)
                    swarm = build_swarm(num_drones, num_coleaders, mode)
                elif event.key == pygame.K_RIGHT and mode == 2:
                    num_coleaders = min(5, num_coleaders + 1)
                    swarm = build_swarm(num_drones, num_coleaders, mode)
                elif event.key == pygame.K_LEFT and mode == 2:
                    num_coleaders = max(1, num_coleaders - 1)
                    swarm = build_swarm(num_drones, num_coleaders, mode)
                
                # SIMULATE FAILURE & SUCCESSION CHAIN
                elif event.key == pygame.K_SPACE:
                    if mode in [1, 2]:
                        # Kill the top leader
                        dead_leader = next((d for d in swarm if d.role == "leader" and d.is_alive), None)
                        if dead_leader:
                            dead_leader.is_alive = False
                            dead_leader.update_color()
                            
                            # Advanced Self-Healing: Chain of Succession
                            if mode == 2:
                                active_coleaders = [d for d in swarm if d.role == "co_leader" and d.is_alive]
                                active_followers = [d for d in swarm if d.role == "follower" and d.is_alive]
                                
                                if active_coleaders:
                                    # 1. Promote a Co-Leader to Top Leader
                                    new_leader = active_coleaders[0]
                                    new_leader.role = "leader"
                                    new_leader.update_color()
                                    new_leader.target_node = None
                                    
                                    # Reroute remaining co-leaders to the new Top Leader
                                    for cl in active_coleaders[1:]:
                                        cl.target_node = new_leader
                                        
                                    # 2. Promote a Follower to Co-Leader
                                    if active_followers:
                                        new_coleader = active_followers[0]
                                        new_coleader.role = "co_leader"
                                        new_coleader.target_node = new_leader
                                        new_coleader.update_color()
                                        
                                        # 3. Reroute disconnected followers
                                        for f in active_followers[1:]: # Skip the one we just promoted
                                            # If they were tracking the node that became Top Leader, 
                                            # or if their target is dead, assign them to the new Co-Leader
                                            if f.target_node == new_leader or not f.target_node.is_alive:
                                                f.target_node = new_coleader

                    elif mode == 3:
                        # Kill a random drone in decentralized
                        active_drones = [d for d in swarm if d.is_alive]
                        if active_drones:
                            dead_drone = random.choice(active_drones)
                            dead_drone.is_alive = False
                            dead_drone.update_color()

        # --- Swarm Logic ---
        for drone in swarm:
            if not drone.is_alive: continue

            if mode == 1:
                if drone.role == "leader":
                    drone.move_towards(mx, my, 0.2)
                else:
                    if drone.target_node.is_alive:
                        drone.move_towards(drone.target_node.x, drone.target_node.y, 0.1)
                    
            elif mode == 2:
                if drone.role == "leader":
                    drone.move_towards(mx, my, 0.2)
                else:
                    if drone.target_node and drone.target_node.is_alive:
                        drone.move_towards(drone.target_node.x, drone.target_node.y, 0.15 if drone.role == "co_leader" else 0.08)

            elif mode == 3:
                drone.move_towards(mx, my, 0.1)

            # Prevent collisions in all modes
            drone.apply_separation(swarm, min_dist=40 if mode == 3 else 25)
            drone.update_physics()

        # --- Drawing ---
        # Draw Target
        pygame.draw.circle(screen, GREEN, (mx, my), 8, 2)
        
        # Draw connections
        for drone in swarm:
            if drone.target_node and drone.is_alive and drone.target_node.is_alive:
                pygame.draw.line(screen, (70, 70, 70), (drone.x, drone.y), (drone.target_node.x, drone.target_node.y), 1)

        # Draw drones
        for drone in swarm:
            pygame.draw.circle(screen, drone.color, (int(drone.x), int(drone.y)), 6)

        # --- UI Overlay ---
        mode_text = ["Leader-Follower", "Co-Leader (Hierarchical)", "Fully Decentralized"][mode-1]
        ui_lines = [
            f"Mode: {mode_text} (Press 1, 2, 3 to switch)",
            f"Total Drones: {num_drones} (Up/Down arrows)",
            f"Co-Leaders: {num_coleaders} (Left/Right arrows)" if mode == 2 else "",
            "Press SPACEBAR to simulate Leader Failure"
        ]
        
        for i, line in enumerate(ui_lines):
            if line:
                text_surface = font.render(line, True, WHITE)
                screen.blit(text_surface, (10, 10 + (i * 25)))

        pygame.display.flip()
        clock.tick(FPS)

    pygame.quit()

if __name__ == "__main__":
    main()