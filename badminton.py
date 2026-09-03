import sys
import pygame
import random
import math

# Initialize Pygame
pygame.init()
WIDTH, HEIGHT = 800, 600
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Power Badminton: Balanced AI")
clock = pygame.time.Clock()

# Color Definitions
WHITE, DARK_GRAY = (255, 255, 255), (30, 30, 30)
PLAYER_RED, PLAYER_BLUE = (231, 76, 60), (52, 152, 219)
SHUTTLE_COLOR, SMASH_COLOR = (241, 196, 15), (255, 87, 34)
NET_COLOR, FLOOR_GREEN, SPARK_COLOR = (149, 165, 166), (38, 166, 91), (254, 211, 48)
POWER_ORANGE = (255, 159, 26)

# Global Physics
GRAVITY, SHUTTLE_DRAG = 0.08, 0.992

# Setup Fonts
font = pygame.font.SysFont("Arial", 40, bold=True)
large_font = pygame.font.SysFont("Arial", 55, bold=True)
sub_font = pygame.font.SysFont("Arial", 25)
class Player:
    def __init__(self, x, color, left_bound, right_bound, up_key=None, left_key=None, right_key=None, swing_key=None, power_key=None):
        self.x, self.color, self.left_bound, self.right_bound = x, color, left_bound, right_bound
        self.y = HEIGHT - 180
        self.width, self.height, self.speed, self.jump_power = 40, 80, 4.5, -6.8
        self.vel_y, self.is_jumping = 0, False
        self.racket_offset_x = 35 if left_bound == 0 else -35
        self.racket_radius, self.is_swinging, self.swing_timer = 34, False, 0
        self.up_key, self.left_key, self.right_key, self.swing_key, self.power_key = up_key, left_key, right_key, swing_key, power_key
        
        # Power & AI attributes
        self.ai_reaction_timer = 0
        self.ai_target_x = x
        self.power_meter = 0.0
        self.is_power_primed = False

    def update_human(self, keys):
        if self.power_meter < 100: 
            self.power_meter += 0.08
        if keys[self.left_key]: 
            self.x -= self.speed
        if keys[self.right_key]: 
            self.x += self.speed
        if keys[self.up_key] and not self.is_jumping:
            self.vel_y = self.jump_power
            self.is_jumping = True
        
        # FIXED: Pressing the key safely flags the shot without instant frame wipeouts
        if keys[self.power_key] and self.power_meter >= 100:
            self.is_power_primed = True

        if keys[self.swing_key] and not self.is_swinging:
            self.is_swinging, self.swing_timer = True, 12
        self.apply_physics_limits()

    def update_ai(self, shuttle_obj):
        if self.power_meter < 100: 
            self.power_meter += 0.06
        self.speed = 3.2  
        
        if shuttle_obj:
            self.ai_reaction_timer += 1
            if self.ai_reaction_timer >= 9: 
                self.ai_target_x = shuttle_obj.x - (self.width // 2 + self.racket_offset_x)
                self.ai_reaction_timer = 0
            if shuttle_obj.x > 380:
                if self.x < self.ai_target_x - 12: 
                    self.x += self.speed
                elif self.x > self.ai_target_x + 12: 
                    self.x -= self.speed
                if (shuttle_obj.y < self.y - 30 and shuttle_obj.vel_y > 0 and abs(self.x - self.ai_target_x) < 60 and not self.is_jumping):
                    if random.random() < 0.08:
                        self.vel_y, self.is_jumping = self.jump_power, True
                rx, ry = self.get_racket_pos()
                
                if math.hypot(shuttle_obj.x - rx, shuttle_obj.y - ry) < self.racket_radius + shuttle_obj.radius + 15:
                    if self.power_meter >= 100 and random.random() < 0.4:
                        self.is_power_primed = True
                    if not self.is_swinging and random.random() < 0.48: 
                        self.is_swinging, self.swing_timer = True, 12
            else:
                home_x = 600
                if self.x < home_x - 5: 
                    self.x += self.speed
                elif self.x > home_x + 5: 
                    self.x -= self.speed
        self.apply_physics_limits()

    def apply_physics_limits(self):
        if self.x < self.left_bound: 
            self.x = self.left_bound
        if self.x > self.right_bound - self.width: 
            self.x = self.right_bound - self.width
        self.vel_y += GRAVITY
        self.y += self.vel_y
        if self.y >= HEIGHT - 180:
            self.y, self.vel_y, self.is_jumping = HEIGHT - 180, 0, False
        if self.is_swinging:
            self.swing_timer -= 1
            if self.swing_timer <= 0: 
                self.is_swinging = False

    def draw(self, surface):
        pygame.draw.rect(surface, self.color, (self.x, self.y, self.width, self.height), border_radius=6)
        rx, ry = self.get_racket_pos()
        
        # Color racket orange when power is loaded
        if self.is_power_primed:
            racket_color = POWER_ORANGE
        elif self.is_swinging:
            racket_color = WHITE
        else:
            racket_color = (120, 120, 120)
            
        pygame.draw.line(surface, WHITE, (self.x + self.width // 2, self.y + 40), (rx, ry), 4)
        pygame.draw.circle(surface, racket_color, (rx, ry), self.racket_radius, 3)
        
        # Power Meter HUD
        bar_w = int((self.power_meter / 100.0) * self.width)
        pygame.draw.rect(surface, (50,50,50), (self.x, self.y - 12, self.width, 6))
        pygame.draw.rect(surface, POWER_ORANGE, (self.x, self.y - 12, bar_w, 6))

    def get_racket_pos(self): 
        return (self.x + self.width // 2 + self.racket_offset_x, self.y + 15)
class Shuttlecock:
    def __init__(self): 
        self.reset(1)
        
    def reset(self, server):
        self.x, self.y = (200 if server == 1 else 600), 200
        self.vel_x, self.vel_y, self.radius, self.is_smashed, self.cooldown_timer = 0, 0, 12, False, 0
        self.is_power_shot = False
        
    def update(self):
        if self.cooldown_timer > 0: 
            self.cooldown_timer -= 1
        self.vel_y += GRAVITY
        current_drag = 0.998 if self.is_power_shot else SHUTTLE_DRAG
        self.vel_x *= current_drag
        self.x += self.vel_x
        self.y += self.vel_y
        
        if self.y - self.radius < 0: 
            self.y, self.vel_y = self.radius, self.vel_y * -0.5
        if self.x - self.radius < 0: 
            self.x, self.vel_x = self.radius, self.vel_x * -0.6
        elif self.x + self.radius > WIDTH: 
            self.x, self.vel_x = WIDTH - self.radius, self.vel_x * -0.6

    def draw(self, surface):
        current_color = POWER_ORANGE if self.is_power_shot else (SMASH_COLOR if self.is_smashed else SHUTTLE_COLOR)
        current_radius = self.radius + 4 if self.is_power_shot else (self.radius + 2 if self.is_smashed else self.radius)
        pygame.draw.circle(surface, current_color, (int(self.x), int(self.y)), current_radius)
        tail_x, tail_y = self.x - (self.vel_x * 1.5), self.y - (self.vel_y * 1.5)
        pygame.draw.line(surface, WHITE, (int(self.x), int(self.y)), (int(tail_x), int(tail_y)), 3)

class ParticleEffect:
    def __init__(self, x, y, is_power=False):
        self.color = POWER_ORANGE if is_power else SPARK_COLOR
        # FIXED: Core multi-dimensional array mapping fix applied 
        self.particles = [[[x, y], [random.uniform(-3, 3), random.uniform(-3, 3)], random.randint(4, 8)] for _ in range(15 if is_power else 10)]
        
    def update_and_draw(self, surface):
        for p in self.particles[:]:
            p[0][0] += p[1][0]
            p[0][1] += p[1][1]
            p[2] -= 0.25
            if p[2] <= 0: 
                self.particles.remove(p)
            else: 
                pygame.draw.circle(surface, self.color, (int(p[0][0]), int(p[0][1])), int(p[2]))
# Game State Instantiations
# Player 1 Profile: W, A, D to move, F to swing, G to power load
player1 = Player(150, PLAYER_RED, 0, 390, pygame.K_w, pygame.K_a, pygame.K_d, pygame.K_f, pygame.K_g)

# FIXED: Player 2 Profile now maps the Right Alt (pygame.K_RALT) key for loading power shots
player2 = Player(610, PLAYER_BLUE, 410, WIDTH, pygame.K_UP, pygame.K_LEFT, pygame.K_RIGHT, pygame.K_RCTRL, pygame.K_RALT)

shuttle, visual_effects = Shuttlecock(), []
score1, score2, MAX_SCORE, game_over, game_state, is_single_player = 0, 0, 11, False, "MENU", True
# Core Game Loop Execution Block
while True:
    screen.fill(DARK_GRAY)
    for event in pygame.event.get():
        if event.type == pygame.QUIT: 
            pygame.quit()
            sys.exit()
        if event.type == pygame.KEYDOWN:
            if game_state == "MENU":
                if event.key == pygame.K_1: 
                    is_single_player, game_state = True, "PLAYING"
                elif event.key == pygame.K_2: 
                    is_single_player, game_state = False, "PLAYING"
            elif game_state == "PLAYING" and game_over:
                if event.key == pygame.K_SPACE:
                    score1, score2, game_over, game_state = 0, 0, False, "MENU"
                    player1.power_meter, player2.power_meter = 0, 0
                    player1.is_power_primed, player2.is_power_primed = False, False
                    shuttle.reset(1)

    if game_state == "MENU":
        t_txt = large_font.render("Power Badminton", True, WHITE)
        o1_txt = font.render("Press 1 - Single Player (vs Nerfed AI)", True, PLAYER_RED)
        o2_txt = font.render("Press 2 - 2 Player Mode (Local)", True, PLAYER_BLUE)
        # Menu updates cleanly to notify Player 2 about using the R-ALT key
        i_txt = sub_font.render("P1: W,A,D (Move) | F (Swing) | G (POWER)  ///  P2: Arrows | R-CTRL (Swing) | R-ALT (POWER)", True, NET_COLOR)
        screen.blit(t_txt, (WIDTH // 2 - t_txt.get_width() // 2, HEIGHT // 2 - 120))
        screen.blit(o1_txt, (WIDTH // 2 - o1_txt.get_width() // 2, HEIGHT // 2 - 10))
        screen.blit(o2_txt, (WIDTH // 2 - o2_txt.get_width() // 2, HEIGHT // 2 + 50))
        screen.blit(i_txt, (WIDTH // 2 - i_txt.get_width() // 2, HEIGHT - 50))
        
    elif game_state == "PLAYING":
        if not game_over:
            keys = pygame.key.get_pressed()
            player1.update_human(keys)
            
            # FIXED: Splits key loops cleanly so AI scripts do not suppress human key mappings for Player 2
            if is_single_player: 
                player2.update_ai(shuttle)
            else: 
                player2.update_human(keys)
                
            shuttle.update()

            if shuttle.cooldown_timer == 0:
                for p, side in [(player1, 1), (player2, -1)]:
                    rx, ry = p.get_racket_pos()
                    if math.hypot(shuttle.x - rx, shuttle.y - ry) < p.racket_radius + shuttle.radius and p.is_swinging:
                        shuttle.cooldown_timer = 22
                        dy = (shuttle.y - ry) * 0.05
                        
                        if p.is_power_primed:
                            # Triggers high-speed power launch
                            shuttle.vel_x = 7.5 * side
                            shuttle.vel_y = (0.2 if p.is_jumping else -2.5) + dy
                            shuttle.is_power_shot = True
                            p.power_meter = 0
                            p.is_power_primed = False # FIXED: Clears tracking condition state safely
                            visual_effects.append(ParticleEffect(shuttle.x, shuttle.y, is_power=True))
                        else:
                            shuttle.vel_x = 4.2 * side
                            shuttle.is_power_shot = False
                            if p.is_jumping: 
                                shuttle.vel_y, shuttle.is_smashed = 0.5 + dy, True
                            else: 
                                shuttle.vel_y, shuttle.is_smashed = -4.5 + dy, False
                            visual_effects.append(ParticleEffect(shuttle.x, shuttle.y, is_power=False))

            # Court Net bounding physics
            if 394 < shuttle.x < 406 and shuttle.y > HEIGHT - 220:
                shuttle.vel_x, shuttle.is_smashed, shuttle.is_power_shot = shuttle.vel_x * -0.4, False, False

            # Ground landing point calculations
            if shuttle.y >= HEIGHT - 112:
                shuttle.is_power_shot = False
                if shuttle.x < 400:
                    score2 += 1
                    if score2 >= MAX_SCORE: 
                        game_over = True
                    shuttle.reset(1)
                else:
                    score1 += 1
                    if score1 >= MAX_SCORE: 
                        game_over = True
                    shuttle.reset(2)

        # Drawing Stage
        pygame.draw.rect(screen, FLOOR_GREEN, (0, HEIGHT - 100, WIDTH, 100))
        pygame.draw.rect(screen, NET_COLOR, (397, HEIGHT - 220, 6, 120))
        player1.draw(screen)
        player2.draw(screen)
        
        if not game_over: 
            shuttle.draw(screen)
            
        for fx in visual_effects[:]:
            fx.update_and_draw(screen)
            if not fx.particles: 
                visual_effects.remove(fx)
                
        s_txt = font.render(f"{score1}   |   {score2}", True, WHITE)
        screen.blit(s_txt, (WIDTH // 2 - s_txt.get_width() // 2, 30))

        if game_over:
            lbl = "AI System" if is_single_player else "Player 2"
            win_txt = large_font.render(f"{'Player 1' if score1 >= MAX_SCORE else lbl} Wins!", True, WHITE)
            r_txt = sub_font.render("Press SPACEBAR to Return to Menu", True, NET_COLOR)
            screen.blit(win_txt, (WIDTH // 2 - win_txt.get_width() // 2, HEIGHT // 2 - 60))
            screen.blit(r_txt, (WIDTH // 2 - r_txt.get_width() // 2, HEIGHT // 2 + 20))

    pygame.display.flip()
    clock.tick(60)
