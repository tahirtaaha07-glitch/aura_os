import pygame
import math
import random

# 1. Setup
pygame.init()
WIDTH, HEIGHT = 800, 600
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Hollow Knight: Greenpath Replica")
clock = pygame.time.Clock()

# --- 2. ASSET LOADING ---
try:
    # Loading your 3D runner
    player_img = pygame.image.load("player.png").convert_alpha()
    player_img = pygame.transform.scale(player_img, (50, 70))
    
    # Loading your green forest background
    bg_img = pygame.image.load("background.png").convert_alpha()
    bg_img = pygame.transform.scale(bg_img, (WIDTH, HEIGHT))
except:
    # Fallback if images aren't found
    player_img = pygame.Surface((50, 70)); player_img.fill((255, 255, 255))
    bg_img = pygame.Surface((WIDTH, HEIGHT)); bg_img.fill((30, 60, 30))

# --- 3. CINEMATIC EFFECTS ---
# Vignette (Dark corners)
vignette = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
for r in range(0, 300, 2):
    alpha = min(255, r * 0.7)
    pygame.draw.circle(vignette, (0, 0, 0, alpha), (WIDTH//2, HEIGHT//2), 650 - r, 2)

# 4. Game Variables
player_pos = [100, 300]
vel_y = 0
gravity = 0.8
camera_x = 0

# Platforms [x, y, width, height]
platforms = [pygame.Rect(i*350, 480 - (math.sin(i)*60), 250, 200) for i in range(20)]

def restart_game():
    global player_pos, vel_y, camera_x
    player_pos = [100, 300]
    vel_y = 0
    camera_x = 0

running = True
while running:
    # --- AESTHETIC BACKGROUND ---
    screen.fill((10, 25, 10)) # Dark forest base
    
    # Parallax Background (Moves at 20% speed)
    bg_x = -(camera_x * 0.2) % WIDTH
    screen.blit(bg_img, (bg_x, 0))
    screen.blit(bg_img, (bg_x - WIDTH, 0))

    for event in pygame.event.get():
        if event.type == pygame.QUIT: running = False

    # 5. PHYSICS & VOID CHECK
    keys = pygame.key.get_pressed()
    if keys[pygame.K_a]: player_pos[0] -= 6
    if keys[pygame.K_d]: player_pos[0] += 6
    
    vel_y += gravity
    player_pos[1] += vel_y
    
    # VOID RESTART: If player falls below screen
    if player_pos[1] > HEIGHT:
        restart_game()

    # Camera smooth follow
    camera_x += (player_pos[0] - camera_x - 300) * 0.05

    # Collision
    player_rect = pygame.Rect(player_pos[0], player_pos[1], 50, 70)
    for p in platforms:
        if player_rect.colliderect(p) and vel_y > 0:
            player_pos[1] = p.top - 70
            vel_y = 0

    if keys[pygame.K_SPACE] and vel_y == 0:
        vel_y = -16

    # 6. RENDERING
    # Draw Platforms (Dark Green Silhouettes)
    for p in platforms:
        pygame.draw.rect(screen, (0, 20, 0), (p.x - camera_x, p.y, p.width, p.height))
        # Top grass highlight
        pygame.draw.rect(screen, (30, 80, 30), (p.x - camera_x, p.y, p.width, 5))

    # Draw Player
    screen.blit(player_img, (player_pos[0] - camera_x, player_pos[1]))

    # Cinematic Vignette
    screen.blit(vignette, (0, 0))

    pygame.display.flip()
    clock.tick(60)

pygame.quit()