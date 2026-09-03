import pygame, sys, math, random, json

# Initialize Pygame Subsystems Safely
pygame.init()

# Display Dimension Layout Configuration
SW, SH = 800, 600
screen = pygame.display.set_mode((SW, SH))
is_fullscreen = False
pygame.display.set_caption("Tag 2 Poki - Ultimate Leaderboard Edition")

clock, font_L, font_M = pygame.time.Clock(), pygame.font.SysFont("Impact", 42), pygame.font.SysFont("Impact", 24)

# Game Physics Configurations 
FPS, GRAVITY, GROUND_Y = 60, 0.50, int(SH * 0.85)

# Poki Theme Aesthetics Color Palettes
S_TOP_R, S_TOP_G, S_TOP_B = 110, 195, 245
S_BOT_R, S_BOT_G, S_BOT_B = 255, 235, 165
F_GREEN, D_BROWN, W_LIGHT, W_DARK = (40, 175, 95), (115, 80, 50), (210, 140, 75), (150, 95, 45)
T_GREEN, T_DARK, RED, BLACK, WHITE = (30, 140, 70), (20, 100, 50), (255, 40, 40), (0, 0, 0), (255, 255, 255)
NEON_PURPLE, NEON_CYAN, ORANGE = (180, 50, 255), (0, 255, 255), (255, 140, 0)
YELLOW, LIME, PINK, SILVER = (255, 255, 0), (50, 255, 50), (255, 105, 180), (192, 192, 192)

# Global Progression Economy & Custom Skins Dictionary
ALL_SKINS = {
    "Blaze Fire":     {"color": (240, 50, 20),   "theme": "fire",      "unlocked": True},
    "Glacier Ice":    {"color": (160, 230, 255), "theme": "ice",       "unlocked": True},
    "Volt Storm":     {"color": (255, 220, 0),   "theme": "lightning", "unlocked": False},
    "Cosmos Void":    {"color": (40, 10, 90),    "theme": "cosmos",    "unlocked": False},
    "Toxic Slime":    {"color": (30, 210, 40),   "theme": "slime",     "unlocked": False},
    "Matrix Robot":   {"color": (25, 30, 25),    "theme": "robot",     "unlocked": False},
    "Cyclone Wind":   {"color": (200, 240, 245), "theme": "wind",      "unlocked": False},
    "Gold Royalty":   {"color": (255, 200, 0),   "theme": "gold",      "unlocked": False},
    "Shadow Ninja":   {"color": (40, 40, 45),    "theme": "ninja",     "unlocked": False},
    "Candy Pop":      {"color": (255, 100, 180), "theme": "candy",     "unlocked": False},
    "Desert Sand":    {"color": (220, 185, 130), "theme": "sand",      "unlocked": False},
    "Forest Timber":  {"color": (95, 65, 35),    "theme": "wood",      "unlocked": False},
    "Ocean Wave":     {"color": (0, 150, 220),   "theme": "water",     "unlocked": False},
    "Alien Beast":    {"color": (180, 0, 230),   "theme": "alien",     "unlocked": False},
    "Pure Light":     {"color": (245, 245, 240), "theme": "light",     "unlocked": False}
}

player_coins = 0
current_player_skin = "Blaze Fire"
SKIN_COST = 150
menu_tick = 0 

# Storage Read/Write Interfaces
def save_progress():
    try:
        data = {
            "coins": player_coins,
            "current_skin": current_player_skin,
            "unlocked_skins": [name for name, attr in ALL_SKINS.items() if attr["unlocked"]]
        }
        with open("save_data.json", "w") as f:
            json.dump(data, f)
    except: pass

def load_progress():
    global player_coins, current_player_skin
    try:
        with open("save_data.json", "r") as f:
            data = json.load(f)
            player_coins = data.get("coins", 0)
            current_player_skin = data.get("current_skin", "Blaze Fire")
            for name in data.get("unlocked_skins", []):
                if name in ALL_SKINS: ALL_SKINS[name]["unlocked"] = True
    except: pass

load_progress()
platforms, trees, trampolines = [], [], []
portal_left, portal_right = pygame.Rect(0,0,0,0), pygame.Rect(0,0,0,0)

def update_map_layout():
    global GROUND_Y, platforms, trees, trampolines, portal_left, portal_right
    GROUND_Y = int(SH * 0.85)
    platforms = [
        pygame.Rect(0, GROUND_Y, SW, SH - GROUND_Y),
        pygame.Rect(int(SW * 0.1), int(GROUND_Y - SH * 0.18), int(SW * 0.22), 24),
        pygame.Rect(int(SW * 0.68), int(GROUND_Y - SH * 0.18), int(SW * 0.22), 24),
        pygame.Rect(int(SW * 0.36), int(GROUND_Y - SH * 0.38), int(SW * 0.28), 24),
        pygame.Rect(int(SW * 0.08), int(GROUND_Y - SH * 0.58), int(SW * 0.2), 24),
        pygame.Rect(int(SW * 0.72), int(GROUND_Y - SH * 0.58), int(SW * 0.2), 24)
    ]
    trees = [int(SW * 0.05), int(SW * 0.3), int(SW * 0.65), int(SW * 0.9)]
    trampolines = [
        pygame.Rect(int(SW * 0.18), int(GROUND_Y - SH * 0.18) - 8, 40, 8),
        pygame.Rect(int(SW * 0.76), int(GROUND_Y - SH * 0.18) - 8, 40, 8),
        pygame.Rect(int(SW * 0.48), int(GROUND_Y - SH * 0.38) - 8, 50, 8)
    ]
    portal_left = pygame.Rect(0, int(GROUND_Y - SH * 0.45), 20, 80)
    portal_right = pygame.Rect(SW - 20, int(GROUND_Y - SH * 0.45), 20, 80)

def draw_scenery():
    for y in range(0, GROUND_Y, 2):
        ratio = y / GROUND_Y
        r = int(S_TOP_R * (1 - ratio) + S_BOT_R * ratio)
        g = int(S_TOP_G * (1 - ratio) + S_BOT_G * ratio)
        b = int(S_TOP_B * (1 - ratio) + S_BOT_B * ratio)
        pygame.draw.rect(screen, (r, g, b), (0, y, SW, 2))
    for x in trees:
        pygame.draw.rect(screen, T_DARK, (x, int(SH * 0.1), 45, GROUND_Y - int(SH * 0.1)))
        pygame.draw.circle(screen, T_GREEN, (x + 22, int(SH * 0.12)), 65)
    for p in platforms: pygame.draw.rect(screen, D_BROWN, p)
    for idx, p in enumerate(platforms):
        if idx > 0:
            pygame.draw.rect(screen, W_DARK, (p.x, p.y - 4, p.width, 32), border_radius=3)
            pygame.draw.rect(screen, W_LIGHT, p)
    for tramp in trampolines: pygame.draw.rect(screen, NEON_PURPLE, tramp, border_radius=2)
    pygame.draw.rect(screen, NEON_CYAN, portal_left, border_radius=4)
    pygame.draw.rect(screen, NEON_CYAN, portal_right, border_radius=4)
    pygame.draw.rect(screen, F_GREEN, (0, GROUND_Y, SW, 22))

update_map_layout()
class Character:
    def __init__(self, x, y, skin_name, type_id="ai", name="BOT", controls=None):
        self.rect = pygame.Rect(x, y, 18, 26)
        self.skin_name = skin_name
        self.color = ALL_SKINS[skin_name]["color"]
        self.theme = ALL_SKINS[skin_name]["theme"]
        self.type_id, self.name, self.controls = type_id, name, controls
        self.vel_x, self.vel_y, self.is_jumping, self.has_bomb, self.tag_cooldown, self.ai_cooldown = 0, 0, False, False, 0, 0
        self.speed = 4.8  
        self.last_x = x
        self.stuck_frames = 0
        self.flee_dir = 1 
        self.tramp_cooldown = 0
        self.portal_cooldown = 0
        self.portal_lock_timer = 0 

    def handle_input(self, target_list):
        self.vel_x = 0
        if self.ai_cooldown > 0: self.ai_cooldown -= 1
        if self.portal_lock_timer > 0: self.portal_lock_timer -= 1

        if self.type_id in ["p1", "p2"]:
            keys = pygame.key.get_pressed()
            if keys[self.controls['left']]: self.vel_x = -self.speed
            if keys[self.controls['right']]: self.vel_x = self.speed
            if keys[self.controls['up']] and not self.is_jumping:
                self.vel_y, self.is_jumping = -14.0, True
        elif self.type_id == "ai":
            live_targets = [c for c in target_list if c != self]
            bomb_carrier = next((c for c in target_list if c.has_bomb), None)
            if not bomb_carrier or not live_targets: return

            if abs(self.rect.x - self.last_x) < 0.2: self.stuck_frames += 1
            else: self.stuck_frames = max(0, self.stuck_frames - 1)
            self.last_x = self.rect.x

            if self.has_bomb:
                closest_t = min(live_targets, key=lambda c: math.hypot(c.rect.x - self.rect.x, c.rect.y - self.rect.y))
                if closest_t.rect.y < self.rect.y - 30 and trampolines:
                    nearest_tramp = min(trampolines, key=lambda t: abs(t.centerx - self.rect.centerx))
                    if abs(self.rect.centerx - nearest_tramp.centerx) > 15:
                        self.vel_x = self.speed if self.rect.centerx < nearest_tramp.centerx else -self.speed
                    else:
                        if not self.is_jumping and self.ai_cooldown == 0:
                            self.vel_y, self.is_jumping, self.ai_cooldown = -14.0, True, 20
                else:
                    self.vel_x = self.speed if self.rect.x < closest_t.rect.x else -self.speed

                if closest_t.rect.y < self.rect.y and abs(closest_t.rect.x - self.rect.x) < 80:
                    if not self.is_jumping and self.ai_cooldown == 0:
                        self.vel_y, self.is_jumping, self.ai_cooldown = -14.0, True, 25

                if (self.stuck_frames > 4 or random.random() < 0.04) and not self.is_jumping and self.ai_cooldown == 0:
                    self.vel_y, self.is_jumping, self.ai_cooldown = -14.0, True, 30
                    self.stuck_frames = 0
            else:
                if self.portal_lock_timer > 0:
                    self.vel_x = self.flee_dir * self.speed
                else:
                    away_from_bomb = -1 if self.rect.x < bomb_carrier.rect.x else 1
                    if self.rect.left < 55:
                        if self.rect.y >= portal_left.top - 10 and self.rect.y <= portal_left.bottom + 10: self.flee_dir = -1 
                        else:
                            self.flee_dir = 1 
                            if not self.is_jumping and self.ai_cooldown == 0: self.vel_y, self.is_jumping, self.ai_cooldown = -14.0, True, 40
                    elif self.rect.right > SW - 55:
                        if self.rect.y >= portal_right.top - 10 and self.rect.y <= portal_right.bottom + 10: self.flee_dir = 1  
                        else:
                            self.flee_dir = -1 
                            if not self.is_jumping and self.ai_cooldown == 0: self.vel_y, self.is_jumping, self.ai_cooldown = -14.0, True, 40
                    else:
                        self.flee_dir = away_from_bomb
                        if abs(bomb_carrier.rect.y - self.rect.y) < 50 and abs(bomb_carrier.rect.x - self.rect.x) < 140 and trampolines:
                            nearest_tramp = min(trampolines, key=lambda t: abs(t.x - self.rect.x))
                            self.flee_dir = 1 if self.rect.x < nearest_tramp.x else -1
                            if abs(self.rect.x - nearest_tramp.x) < 25 and not self.is_jumping:
                                self.vel_y, self.is_jumping = -14.0, True

                    self.vel_x = self.flee_dir * self.speed

                if self.stuck_frames > 6 and not self.is_jumping and self.ai_cooldown == 0:
                    self.vel_y, self.is_jumping, self.ai_cooldown = -14.0, True, 35
                    self.stuck_frames = 0

    def update(self):
        self.vel_y += GRAVITY
        self.rect.x += self.vel_x
        if self.rect.left < 0: self.rect.left = 0
        if self.rect.right > SW: self.rect.right = SW

        self.rect.y += self.vel_y
        if self.tramp_cooldown > 0: self.tramp_cooldown -= 1
        if self.portal_cooldown > 0: self.portal_cooldown -= 1

        for tramp in trampolines:
            if self.rect.colliderect(tramp) and self.vel_y > 0 and self.tramp_cooldown == 0:
                self.rect.bottom = tramp.top
                self.vel_y = -24.5  
                self.is_jumping = True
                self.tramp_cooldown = 15 

        for p in platforms:
            if self.rect.colliderect(p):
                if self.vel_y > 0 and (self.rect.bottom - self.vel_y) <= p.top + 8:
                    self.rect.bottom, self.vel_y, self.is_jumping = p.top, 0, False
                elif self.vel_y < 0 and (self.rect.top - self.vel_y) >= p.bottom - 8:
                    self.rect.top, self.vel_y = p.bottom, 0

        if self.portal_cooldown == 0:
            if self.rect.colliderect(portal_left) and self.vel_x < 0:
                self.rect.x = portal_right.left - 35
                self.portal_cooldown = 60
                self.portal_lock_timer = 90
                self.flee_dir = -1 
            elif self.rect.colliderect(portal_right) and self.vel_x > 0:
                self.rect.x = portal_left.right + 15
                self.portal_cooldown = 60
                self.portal_lock_timer = 90
                self.flee_dir = 1  

        if self.tag_cooldown > 0: self.tag_cooldown -= 1

    def draw(self):
        pygame.draw.rect(screen, self.color, self.rect, border_radius=4)
        rx, ry = self.rect.x, self.rect.y

        if self.theme == "fire":
            pygame.draw.rect(screen, ORANGE, (rx+2, ry+12, 14, 10), border_radius=1)
            pygame.draw.rect(screen, YELLOW, (rx+5, ry+16, 8, 4))
        elif self.theme == "ice":
            pygame.draw.polygon(screen, WHITE, [(rx+3, ry+12), (rx+9, ry+22), (rx+15, ry+12)])
        elif self.theme == "lightning":
            pygame.draw.line(screen, WHITE, (rx+12, ry+4), (rx+6, ry+22), 2)
            pygame.draw.line(screen, YELLOW, (rx+6, ry+22), (rx+14, ry+14), 2)
        elif self.theme == "cosmos":
            pygame.draw.circle(screen, NEON_PURPLE, (rx+9, ry+16), 5)
        elif self.theme == "slime":
            pygame.draw.circle(screen, BLACK, (rx+4, ry+16), 2)
        elif self.theme == "robot":
            pygame.draw.rect(screen, LIME, (rx+2, ry+12, 14, 10), 1)
        elif self.theme == "wind":
            pygame.draw.ellipse(screen, WHITE, (rx+3, ry+14, 12, 5), 1)
        elif self.theme == "gold":
            pygame.draw.circle(screen, WHITE, (rx+9, ry+16), 4, 1)
        elif self.theme == "ninja":
            pygame.draw.rect(screen, WHITE, (rx, ry+6, 18, 5))
        elif self.theme == "candy":
            pygame.draw.circle(screen, WHITE, (rx+9, ry+15), 5)
        elif self.theme == "sand":
            pygame.draw.rect(screen, (160, 130, 90), (rx+2, ry+12, 14, 10))
        elif self.theme == "wood":
            pygame.draw.line(screen, BLACK, (rx+4, ry+2), (rx+4, ry+24), 1)
        elif self.theme == "water":
            pygame.draw.circle(screen, WHITE, (rx+9, ry+16), 4, 1)s
        elif self.theme == "alien":
            pygame.draw.circle(screen, LIME, (rx+9, ry+15), 4)
        elif self.theme == "light":
            pygame.draw.circle(screen, YELLOW, (rx+9, ry+14), 6)

        if self.theme != "ninja":
            eye_color = (255, 255, 255) if not self.has_bomb else (255, 255, 0)
            pygame.draw.circle(screen, eye_color, (rx + 5, ry + 7), 2)
            pygame.draw.circle(screen, eye_color, (rx + 13, ry + 7), 2)

        txt = font_M.render(self.name, True, (60, 60, 60))
        screen.blit(txt, (self.rect.centerx - txt.get_width()//2, self.rect.y - 25))
        
        if self.has_bomb:
            bx, by = self.rect.centerx, self.rect.y - 35
            pygame.draw.line(screen, WHITE, (bx, by), (bx + 6, by - 8), 2) 
            pygame.draw.circle(screen, ORANGE, (bx + 6, by - 8), 2)        
            pygame.draw.circle(screen, BLACK, (bx, by), 8)                 
            pygame.draw.rect(screen, D_BROWN, (bx - 3, by - 10, 6, 3))      
def main():
    global SW, SH, screen, is_fullscreen, player_coins, current_player_skin, menu_tick
    showing_menu, game_mode = True, 1
    shop_message = ""
    
    while True:
        while showing_menu:
            menu_tick += 1
            wave1, wave2, wave3 = int(127 + 127 * math.sin(menu_tick * 0.02)), int(127 + 127 * math.sin(menu_tick * 0.03 + 2)), int(127 + 127 * math.sin(menu_tick * 0.01 + 4))
            for y in range(0, SH, 4):
                ratio = y / SH
                pygame.draw.rect(screen, (max(0, min(255, int(wave1*(1-ratio)+30*ratio))), max(0, min(255, int(wave2*(1-ratio)+20*ratio))), max(0, min(255, int(wave3*(1-ratio)+60*ratio)))), (0, y, SW, 4))
                
            title = font_L.render("TAG 2 POKI", True, WHITE)
            o1 = font_L.render("[ Press 1: Solo FFA ]", True, WHITE)
            o2 = font_L.render("[ Press 2: Duos FFA ]", True, WHITE)
            screen.blit(title, (int(SW * 0.45) - title.get_width()//2, int(SH * 0.2)))
            screen.blit(o1, (int(SW * 0.45) - o1.get_width()//2, int(SH * 0.42)))
            screen.blit(o2, (int(SW * 0.45) - o2.get_width()//2, int(SH * 0.54)))
            
            right_x = int(SW * 0.65)
            pygame.draw.circle(screen, YELLOW, (right_x, int(SH * 0.22)), 11)
            pygame.draw.circle(screen, ORANGE, (right_x, int(SH * 0.22)), 11, 2)
            c_txt = font_M.render(f": ${player_coins}", True, YELLOW)
            screen.blit(c_txt, (right_x + 18, int(SH * 0.20)))

            pygame.draw.polygon(screen, NEON_CYAN, [(right_x-10, int(SH * 0.32)), (right_x-12, int(SH * 0.30)), (right_x-4, int(SH * 0.31)), (right_x, int(SH * 0.28)), (right_x+4, int(SH * 0.31)), (right_x+12, int(SH * 0.30)), (right_x+10, int(SH * 0.32))])
            s_txt = font_M.render(f": {current_player_skin}", True, NEON_CYAN)
            screen.blit(s_txt, (right_x + 18, int(SH * 0.29)))

            o3 = font_M.render(f"Press S: Roll Skin (${SKIN_COST})", True, ORANGE)
            o4 = font_M.render("Press F: Display Scaling", True, WHITE)
            lbl = font_M.render("Press ESC: Exit Application", True, RED)
            msg_lbl = font_M.render(shop_message, True, WHITE)
            
            screen.blit(o3, (right_x, int(SH * 0.45)))
            screen.blit(o4, (right_x, int(SH * 0.52)))
            screen.blit(lbl, (right_x, int(SH * 0.59)))
            screen.blit(msg_lbl, (right_x, int(SH * 0.72)))
            pygame.display.update()

            for event in pygame.event.get():
                if event.type == pygame.QUIT: pygame.quit(); sys.exit()
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_ESCAPE: pygame.quit(); sys.exit()
                    if event.key == pygame.K_f:
                        is_fullscreen = not is_fullscreen
                        if is_fullscreen: screen = pygame.display.set_mode((0, 0), pygame.FULLSCREEN)
                        else: screen = pygame.display.set_mode((800, 600))
                        SW, SH = screen.get_size(); update_map_layout()
                    if event.key == pygame.K_s:
                        if player_coins >= SKIN_COST:
                            locked = [n for n, i in ALL_SKINS.items() if not i["unlocked"]]
                            if locked:
                                rolled = random.choice(locked); ALL_SKINS[rolled]["unlocked"] = True
                                player_coins -= SKIN_COST; current_player_skin = rolled
                                shop_message = f"Got: {rolled}!"
                                save_progress()
                            else: shop_message = "All Unlocked!"
                        else: shop_message = "Need more cash!"
                    if event.key in [pygame.K_1, pygame.K_2]: game_mode, showing_menu = (1 if event.key == pygame.K_1 else 2), False; shop_message = ""
            clock.tick(FPS)

        all_skin_names = list(ALL_SKINS.keys())
        chars = []
        p1_c = {'left': pygame.K_a, 'right': pygame.K_d, 'up': pygame.K_w}
        p2_c = {'left': pygame.K_LEFT, 'right': pygame.K_RIGHT, 'up': pygame.K_UP}

        if game_mode == 1:
            chars.append(Character(int(SW * 0.3), GROUND_Y - 50, current_player_skin, "p1", "P1", p1_c))
            for i in range(1, 6): chars.append(Character(int(SW * 0.3) + (i * 45), GROUND_Y - 50, random.choice(all_skin_names), "ai", f"BOT {i}"))
        else:
            chars.append(Character(int(SW * 0.25), GROUND_Y - 50, current_player_skin, "p1", "P1", p1_c))
            chars.append(Character(int(SW * 0.25) + 45, GROUND_Y - 50, random.choice([n for n, i in ALL_SKINS.items() if i["unlocked"]]), "p2", "P2", p2_c))
            for i in range(2, 6): chars.append(Character(int(SW * 0.25) + (i * 45), GROUND_Y - 50, random.choice(all_skin_names), "ai", f"BOT {i}"))

        random.choice(chars).has_bomb = True
        timer, game_over, placement_log = 12 * FPS, False, []
        coins_awarded = False

        running = True
        while running:
            for event in pygame.event.get():
                if event.type == pygame.QUIT: pygame.quit(); sys.exit()
                if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE: running, showing_menu = False, True

            if not game_over:
                for c in chars: c.handle_input(chars); c.update()
                
                for i in range(len(chars)):
                    for j in range(i + 1, len(chars)):
                        if chars[i].rect.colliderect(chars[j].rect):
                            if chars[i].has_bomb and chars[i].tag_cooldown == 0: 
                                chars[i].has_bomb, chars[j].has_bomb, chars[j].tag_cooldown = False, True, 30
                            elif chars[j].has_bomb and chars[j].tag_cooldown == 0: 
                                chars[j].has_bomb, chars[i].has_bomb, chars[i].tag_cooldown = False, True, 30
                timer -= 1
                
                if timer <= 0:
                    exploded = next((c for c in chars if c.has_bomb), None)
                    if exploded in chars:
                        placement_log.append(exploded.name)
                        chars.remove(exploded)
                    
                    if len(chars) <= 1:
                        if len(chars) == 1: 
                            placement_log.append(chars[0].name)
                        else: 
                            placement_log.append("NO ONE")
                        placement_log.reverse()
                        game_over = True
                    else:
                        for idx, c in enumerate(chars): c.rect.x, c.rect.y, c.vel_x, c.vel_y, c.has_bomb = int(SW * 0.25) + (idx * 50), GROUND_Y - 50, 0, 0, False
                        random.choice(chars).has_bomb = True
                        timer = 12 * FPS  

            draw_scenery()
            for c in chars: c.draw()
            
            if not game_over:
                hud = font_L.render(f"DETONATION IN: {max(0, timer // FPS)}s  |  ALIVE: {len(chars)}", True, BLACK)
                screen.blit(hud, (SW // 2 - hud.get_width()//2, int(SH * 0.03)))
            else:
                first = placement_log[0] if len(placement_log) > 0 else "NONE"
                second = placement_log[1] if len(placement_log) > 1 else "NONE"
                third = placement_log[2] if len(placement_log) > 2 else "NONE"
                
                if not coins_awarded:
                    if first in ["P1", "P2"]: player_coins += 100
                    if second in ["P1", "P2"]: player_coins += 50
                    if third in ["P1", "P2"]: player_coins += 15
                    coins_awarded = True
                    save_progress()

                ov = pygame.Surface((SW, SH), pygame.SRCALPHA); ov.fill((0, 0, 0, 170)); screen.blit(ov, (0, 0))
                
                title_lbl = font_L.render("MATCH LEADERBOARD REWARDS", True, YELLOW)
                p1_lbl = font_M.render(f"🥇 1ST PLACE: {first} (+100 COINS)", True, WHITE)
                p2_lbl = font_M.render(f"🥈 2ND PLACE: {second} (+50 COINS)", True, SILVER)
                p3_lbl = font_M.render(f"🥉 3RD PLACE: {third} (+15 COINS)", True, ORANGE)
                esc_lbl = font_M.render("Press ESC to Return to Shop Menu", True, NEON_CYAN)
                
                screen.blit(title_lbl, (SW // 2 - title_lbl.get_width() // 2, SH // 4))
                screen.blit(p1_lbl, (SW // 2 - p1_lbl.get_width() // 2, SH // 2 - 50))
                screen.blit(p2_lbl, (SW // 2 - p2_lbl.get_width() // 2, SH // 2))
                screen.blit(p3_lbl, (SW // 2 - p3_lbl.get_width() // 2, SH // 2 + 50))
                screen.blit(esc_lbl, (SW // 2 - esc_lbl.get_width() // 2, SH // 2 + 130))

            pygame.display.update()
            clock.tick(FPS)

if __name__ == '__main__': main()
