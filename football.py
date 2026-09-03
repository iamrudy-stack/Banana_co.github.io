import pygame
import sys
import random

# Initialize Pygame Runtime Environment
pygame.init()

# Display Dimension Canvas Rules
WIDTH, HEIGHT = 800, 600
FPS = 60
MAX_GOALS = 5

# Color Palettes Mapping (RGB)
GREEN = (34, 139, 34)
WHITE = (255, 255, 255)
BLUE = (0, 0, 255)       # Player 1 (Striker)
PURPLE = (128, 0, 128)   # Your Home Goalkeeper
ORANGE = (255, 140, 0)   # AI Defender (Stays back on Top half - Single Player Only)
PINK = (255, 20, 147)    # Player 2 / AI Attacker 
YELLOW = (255, 255, 0)   # Away Goalkeeper
RED = (255, 0, 0)        # Away Goal (Top)
DARK_BLUE = (0, 0, 139)  # Home Goal (Bottom)
LIGHT_BLUE = (0, 191, 255) 

# Set up the Display Window
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("2D Balanced Football Match")
clock = pygame.time.Clock()

# Set up Typography Fonts
font = pygame.font.SysFont("Arial", 24, bold=True)
large_font = pygame.font.SysFont("Arial", 50, bold=True)

# Goals Rectangles Metrics
away_goal_rect = pygame.Rect(300, 0, 200, 20)      
home_goal_rect = pygame.Rect(300, 580, 200, 20)    

# Engine State Engines: "MENU", "KICKOFF", "PLAYING", "GOAL", "GAMEOVER"
game_state = "MENU"
game_mode = "SINGLE"  
celebration_timer = 0
goal_text = ""
winner_text = ""
player_score = 0
ai_score = 0

# Entity Positions & Hitbox Configurations
player_x, player_y = 400, 420      
player_radius = 20
base_speed = 5.5         
sprint_speed = 8.0
player_speed = base_speed
max_stamina = 100
stamina = max_stamina

# Goalkeepers Configurations
home_gk_x, home_gk_y = 400, 560
home_gk_radius = 20
home_gk_speed = 1.0      

gk_x, gk_y = 400, 40
gk_radius = 20
gk_speed = 1.5           

# AI Defender Configurations (Orange)
def_x, def_y = 400, 140
def_radius = 20
def_speed = 1.2          

# Attacker / Player 2 Configurations (Pink)
atk_x, atk_y = 400, 180
atk_radius = 20
atk_speed = 1.4          

# Ball Physics Systems Variables
ball_x, ball_y = 400, 300
ball_radius = 12
ball_speed_x = 0
ball_speed_y = 0
is_shooting = False
is_ai_shooting = False
friction = 0.95  
ball_owner = "none" 

def reset_match():
    """Restores the starting coordinates for all entities on kickoff events."""
    global player_x, player_y, def_x, def_y, atk_x, atk_y, gk_x, gk_y, home_gk_x, home_gk_y, ball_x, ball_y
    global ball_speed_x, ball_speed_y, is_shooting, is_ai_shooting, stamina, ball_owner, game_state
    
    player_x, player_y = 400, 420       
    def_x, def_y = 400, 140             
    atk_x, atk_y = 400, 180             
    gk_x, gk_y = 400, 40                
    home_gk_x, home_gk_y = 400, 560     
    ball_x, ball_y = 400, 300           
    
    ball_speed_x, ball_speed_y = 0, 0
    is_shooting = False
    is_ai_shooting = False
    stamina = max_stamina
    ball_owner = "none"                 
    if game_state != "GAMEOVER":
        game_state = "KICKOFF"

# =====================================================================
# End of Part 1 Configuration Engine Block Layout Mapping Definitions
# =====================================================================
running = True
while running:
    # 3A. Input Event Listener
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        
        if game_state == "MENU" and event.type == pygame.KEYDOWN:
            if event.key == pygame.K_1:
                game_mode = "SINGLE"
                game_state = "KICKOFF"
            elif event.key == pygame.K_2:
                game_mode = "2PLAYER"
                game_state = "KICKOFF"
        
        elif game_state == "KICKOFF" and event.type == pygame.KEYDOWN:
            if event.key == pygame.K_RETURN:
                game_state = "PLAYING"
                
        elif game_state == "GAMEOVER" and event.type == pygame.KEYDOWN:
            if event.key == pygame.K_r:
                player_score = 0
                ai_score = 0
                game_state = "MENU"
                reset_match()

    # 3B. Real-time Frame Processors
    if game_state == "PLAYING":
        keys = pygame.key.get_pressed()
        
        # --- PLAYER 1 SYSTEMS CONTROLS ---
        if keys[pygame.K_LSHIFT] and stamina > 0 and (keys[pygame.K_LEFT] or keys[pygame.K_RIGHT] or keys[pygame.K_UP] or keys[pygame.K_DOWN]):
            player_speed = sprint_speed
            stamina -= 0.8
        else:
            player_speed = base_speed
            if stamina < max_stamina: stamina += 0.3

        if keys[pygame.K_LEFT] and player_x - player_radius > 0: player_x -= player_speed
        if keys[pygame.K_RIGHT] and player_x + player_radius < WIDTH: player_x += player_speed
        if keys[pygame.K_UP] and player_y - player_radius > 0: player_y -= player_speed
        if keys[pygame.K_DOWN] and player_y + player_radius < HEIGHT: player_y += player_speed

        # --- PLAYER 2 LOCAL SYSTEMS CONTROLS ---
        if game_mode == "2PLAYER":
            if keys[pygame.K_a] and atk_x - atk_radius > 0: atk_x -= atk_speed * 2.0  
            if keys[pygame.K_d] and atk_x + atk_radius < WIDTH: atk_x += atk_speed * 2.0
            if keys[pygame.K_w] and atk_y - atk_radius > 0: atk_y -= atk_speed * 2.0  
            if keys[pygame.K_s] and atk_y + atk_radius < HEIGHT: atk_y += atk_speed * 2.0

        # Calculations Maps
        dist_to_player = ((player_x - ball_x) ** 2 + (player_y - ball_y) ** 2) ** 0.5
        dist_to_def = ((def_x - ball_x) ** 2 + (def_y - ball_y) ** 2) ** 0.5
        dist_to_atk = ((atk_x - ball_x) ** 2 + (atk_y - ball_y) ** 2) ** 0.5
        dist_player_to_def = ((player_x - def_x) ** 2 + (player_y - def_y) ** 2) ** 0.5
        dist_player_to_atk = ((player_x - atk_x) ** 2 + (player_y - atk_y) ** 2) ** 0.5
        dist_to_home_gk = ((home_gk_x - ball_x) ** 2 + (home_gk_y - ball_y) ** 2) ** 0.5

        # --- CONTROLS TRIGGERS ---
        if keys[pygame.K_SPACE] and ball_owner == "player":
            ball_owner = "none"
            is_shooting = True
            ball_speed_y, ball_speed_x = -13, 0    
        
        elif game_mode == "2PLAYER" and keys[pygame.K_LCTRL] and ball_owner == "attacker":
            ball_owner = "none"
            is_ai_shooting = True
            ball_speed_y, ball_speed_x = 11, 0

# =====================================================================
# End of Part 2 Processing Physics Engine Block Layout System Framework
# =====================================================================
        # Dynamic Ball Physics Engine
        if is_shooting or is_ai_shooting:
            ball_x += ball_speed_x
            ball_y += ball_speed_y
            ball_speed_x *= friction
            ball_speed_y *= friction
            
            if ball_y > 100 and ball_y < 500:
                if dist_to_player < (player_radius + ball_radius):
                    ball_owner, is_shooting, is_ai_shooting = "player", False, False
                elif game_mode == "SINGLE" and dist_to_def < (def_radius + ball_radius): 
                    ball_owner, is_shooting, is_ai_shooting = "defender", False, False
                elif dist_to_atk < (atk_radius + ball_radius):
                    ball_owner, is_shooting, is_ai_shooting = "attacker", False, False
                
            if abs(ball_speed_y) < 0.5 and abs(ball_speed_x) < 0.5:
                is_shooting, is_ai_shooting, ball_owner = False, False, "none"
        else:
            # Physical Tackles Collisions Logic
            if game_mode == "SINGLE" and dist_player_to_def < (player_radius + def_radius + 2) and ball_owner == "player":
                ball_owner, player_y = "defender", player_y + 30 
            elif dist_player_to_atk < (player_radius + atk_radius + 2) and ball_owner == "player":
                ball_owner, player_y = "attacker", player_y + 30
            elif game_mode == "SINGLE" and dist_player_to_def < (player_radius + def_radius + 2) and ball_owner == "defender":
                ball_owner, def_y = "player", def_y - 30
            elif dist_player_to_atk < (player_radius + atk_radius + 2) and ball_owner == "attacker":
                ball_owner, atk_y = "player", atk_y - 30

            # Ball Tracking Collections Map
            if ball_owner == "none":
                if dist_to_player < (player_radius + ball_radius + 5): ball_owner = "player"
                elif game_mode == "SINGLE" and dist_to_def < (def_radius + ball_radius + 5) and ball_y < HEIGHT / 2: ball_owner = "defender"
                elif dist_to_atk < (atk_radius + ball_radius + 5): ball_owner = "attacker"
                elif dist_to_home_gk < (home_gk_radius + ball_radius + 5): ball_owner = "home_gk"

            if ball_owner == "player": ball_x, ball_y = player_x, player_y - player_radius  
            elif ball_owner == "defender" and game_mode == "SINGLE": ball_x, ball_y = def_x, def_y + def_radius        
            elif ball_owner == "attacker": ball_x, ball_y = atk_x, atk_y + atk_radius
            elif ball_owner == "home_gk": ball_x, ball_y = home_gk_x, home_gk_y - home_gk_radius

        # --- AWAY GOALKEEPER SAVE MECHANICS ---
        dist_to_gk = ((gk_x - ball_x) ** 2 + (gk_y - ball_y) ** 2) ** 0.5
        if dist_to_gk < (gk_radius + ball_radius + 5):
            ball_owner = "none"
            is_shooting = False
            ball_x = random.randint(300, 500)
            ball_y = 160  
            ball_speed_y = 8  
            ball_speed_x = random.choice([-3, 3])
            is_ai_shooting = True 

        # --- FIXED LOGIC: HOME GOALKEEPER SECURES BALL & INTERCEPTS SHOT ---
        if (is_ai_shooting or ball_owner == "none") and dist_to_home_gk < (home_gk_radius + ball_radius + 3):
            ball_owner = "home_gk"
            is_ai_shooting = False
            is_shooting = False
            ball_speed_x, ball_speed_y = 0, 0

        # --- NEW MECHANIC: AUTOMATED SMART PASS TO YOU ---
        if ball_owner == "home_gk":
            dx = player_x - home_gk_x
            dy = player_y - home_gk_y
            dist_to_player_vec = (dx**2 + dy**2)**0.5
            
            if dist_to_player_vec > 0:
                ball_owner = "none"
                is_shooting = True
                # The keeper accurately calculates the angle to pick you out downfield
                ball_speed_x = (dx / dist_to_player_vec) * 10
                ball_speed_y = (dy / dist_to_player_vec) * 10

# Goalkeeper Horizontal Tracking Calculations
        if random.random() < 0.50:
            if gk_x < ball_x and gk_x < 480: gk_x += gk_speed
            elif gk_x > ball_x and gk_x > 320: gk_x -= gk_speed

        if random.random() < 0.35:
            if home_gk_x < ball_x and home_gk_x < 480: home_gk_x += home_gk_speed
            elif home_gk_x > ball_x and home_gk_x > 320: home_gk_x -= home_gk_speed

        # Orange Defender Position Algorithms
        if not is_shooting and not is_ai_shooting:
            if ball_owner == "defender":
                ball_owner, is_ai_shooting, ball_speed_y, ball_speed_x = "none", True, 6, 0
            else:
                if ball_y < HEIGHT / 2:
                    if def_x < ball_x: def_x += def_speed
                    elif def_x > ball_x: def_x -= def_speed
                    if def_y < ball_y: def_y += def_speed
                    elif def_y > ball_y: def_y -= def_speed
                else:
                    if def_y > 150: def_y -= def_speed
                    if def_x != 400: def_x += def_speed if def_x < 400 else -def_speed

        # --- AI ATTACKER TRACKING MOVEMENTS ---
        if game_mode == "SINGLE" and not is_shooting and not is_ai_shooting:
            if ball_owner != "attacker":
                if ball_y >= HEIGHT / 2:
                    if atk_x < ball_x: atk_x += atk_speed
                    elif atk_x > ball_x: atk_x -= atk_speed
                    if atk_y < ball_y: atk_y += atk_speed
                    elif atk_y > ball_y: atk_y -= atk_speed
                else:
                    if atk_y < 350: atk_y += atk_speed
                    elif atk_y > 360: atk_y -= atk_speed
                    if atk_x != 400: atk_x += atk_speed if atk_x < 400 else -atk_speed
            else:
                target_x, target_y = 400, 540
                if atk_x < target_x: atk_x += atk_speed
                elif atk_x > target_x: atk_x -= atk_speed
                if atk_y < target_y: atk_y += atk_speed
                elif atk_y > target_y: atk_y -= atk_speed
                
                # --- NEW INTELLIGENT GAP-FINDING SHOT MECHANIC ---
                if atk_y > 450:
                    ball_owner = "none"
                    is_ai_shooting = True
                    ball_speed_y = 11  
                    
                    # 1. Define goal post constraints and calculate left/right open gaps
                    left_post = 320
                    right_post = 480
                    gk_gap_left = home_gk_x - left_post
                    gk_gap_right = right_post - home_gk_x
                    
                    # 2. Smart Scan: Target the center of the largest open gap
                    if gk_gap_left > gk_gap_right:
                        target_net_x = left_post + (gk_gap_left / 2)
                    else:
                        target_net_x = home_gk_x + (gk_gap_right / 2)
                        
                    # 3. Apply human-like error variance so it's not a perfect machine
                    target_net_x += random.randint(-15, 15)
                    target_net_x = max(left_post, min(target_net_x, right_post)) 
                    
                    # 4. Generate direct structural trajectory velocity calculations
                    dx = target_net_x - atk_x
                    dy = 580 - atk_y
                    ball_speed_x = (dx / dy) * 11

        # Boundary Edge Collisions Checks
        if ball_x - ball_radius < 0 or ball_x + ball_radius > WIDTH: ball_speed_x *= -1
        if ball_y - ball_radius < 0 or ball_y + ball_radius > HEIGHT: reset_match()

        # Goal Verification Events
        if away_goal_rect.collidepoint(ball_x, ball_y):
            player_score += 1
            if player_score >= MAX_GOALS:
                game_state = "GAMEOVER"
                winner_text = "PLAYER 1 WINS THE MATCH!" if game_mode == "2PLAYER" else "YOU WIN THE MATCH!"
            else:
                game_state = "GOAL"
                goal_text = "PLAYER 1 SCORED!" if game_mode == "2PLAYER" else "YOU SCORED!"
                celebration_timer = pygame.time.get_ticks()
        elif home_goal_rect.collidepoint(ball_x, ball_y):
            ai_score += 1
            if ai_score >= MAX_GOALS:
                game_state = "GAMEOVER"
                winner_text = "PLAYER 2 WINS THE MATCH!" if game_mode == "2PLAYER" else "CPU WINS THE MATCH!"
            else:
                game_state = "GOAL"
                goal_text = "PLAYER 2 SCORED!" if game_mode == "2PLAYER" else "CPU SCORED!"
                celebration_timer = pygame.time.get_ticks()

    elif game_state == "GOAL":
        if pygame.time.get_ticks() - celebration_timer > 2000:
            reset_match()

    # Clear Surface Screen
    screen.fill(GREEN)
    
    # Render Pitch Configurations Geometry
    pygame.draw.line(screen, WHITE, (0, HEIGHT // 2), (WIDTH, HEIGHT // 2), 2)
    pygame.draw.circle(screen, WHITE, (WIDTH // 2, HEIGHT // 2), 70, 2)
    pygame.draw.rect(screen, WHITE, (200, 0, 400, 120), 2)       
    pygame.draw.rect(screen, WHITE, (200, 480, 400, 120), 2)     
    
    pygame.draw.rect(screen, RED, away_goal_rect)
    pygame.draw.rect(screen, DARK_BLUE, home_goal_rect)
    
    # Draw Active Entity Circles
    if game_state != "GAMEOVER" and game_state != "MENU":
        pygame.draw.circle(screen, BLUE, (int(player_x), int(player_y)), player_radius)   
        pygame.draw.circle(screen, PURPLE, (int(home_gk_x), int(home_gk_y)), home_gk_radius) 
        pygame.draw.circle(screen, PINK, (int(atk_x), int(atk_y)), atk_radius) 
        pygame.draw.circle(screen, YELLOW, (int(gk_x), int(gk_y)), gk_radius)             
        pygame.draw.circle(screen, WHITE, (int(ball_x), int(ball_y)), ball_radius)        
        
        # Display Orange Defender inside single player mode configs only
        if game_mode == "SINGLE":
            pygame.draw.circle(screen, ORANGE, (int(def_x), int(def_y)), def_radius)          

    # Blit Live Match Statistics scoreboard Interfaces
    if game_state != "MENU":
        p1_label = "P1: " if game_mode == "2PLAYER" else "YOU: "
        p2_label = "P2: " if game_mode == "2PLAYER" else "CPU: "
        score_surface = font.render(f"{p1_label}{player_score}  |  {p2_label}{ai_score}", True, WHITE)
        screen.blit(score_surface, (20, 20))
        pygame.draw.rect(screen, RED, (20, 55, max_stamina, 10))
        pygame.draw.rect(screen, LIGHT_BLUE, (20, 55, stamina, 10))

    # Context Screen Text Interfaces Overlays
    if game_state == "MENU":
        menu_bg = pygame.Surface((WIDTH, HEIGHT))
        menu_bg.fill((20, 100, 40))
        screen.blit(menu_bg, (0,0))
        
        title = large_font.render("PYTHON 2D FOOTBALL", True, WHITE)
        opt1 = font.render("PRESS '1' FOR SINGLE PLAYER (3 VS 2 CHALLENGE)", True, YELLOW)
        opt2 = font.render("PRESS '2' FOR 2-PLAYER LOCAL MATCH (2 VS 2 FAIR)", True, LIGHT_BLUE)
        screen.blit(title, (WIDTH // 2 - 240, HEIGHT // 2 - 100))
        screen.blit(opt1, (WIDTH // 2 - 260, HEIGHT // 2 + 10))
        screen.blit(opt2, (WIDTH // 2 - 260, HEIGHT // 2 + 50))
        
    elif game_state == "KICKOFF":
        overlay = font.render("PRESS ENTER TO KICK OFF", True, WHITE)
        screen.blit(overlay, (WIDTH // 2 - 130, HEIGHT // 2 + 90))
    elif game_state == "GOAL":
        banner = large_font.render(goal_text, True, YELLOW if "1" in goal_text or "YOU" in goal_text else RED)
        screen.blit(banner, (WIDTH // 2 - 150, HEIGHT // 2 - 30))
    elif game_state == "GAMEOVER":
        dark_surface = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        dark_surface.fill((0, 0, 0, 150))
        screen.blit(dark_surface, (0, 0))
        
        end_banner = large_font.render(winner_text, True, YELLOW if "1" in winner_text or "YOU" in winner_text else RED)
        restart_text = font.render("PRESS 'R' TO RETURN TO MAIN MENU", True, WHITE)
        screen.blit(end_banner, (WIDTH // 2 - 260, HEIGHT // 2 - 50))
        screen.blit(restart_text, (WIDTH // 2 - 170, HEIGHT // 2 + 30))

    # Flip Surface buffers & Tick frame rates
    pygame.display.flip()
    clock.tick(FPS)

# Graceful Exit Protocol
pygame.quit()
sys.exit()
