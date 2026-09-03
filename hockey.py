import sys, pygame, random, math
pygame.init()
BASE_WIDTH, BASE_HEIGHT = 600, 800
current_w, current_h = BASE_WIDTH, BASE_HEIGHT
screen = pygame.display.set_mode((BASE_WIDTH, BASE_HEIGHT), pygame.RESIZABLE)
pygame.display.set_caption("Glow Hockey 2: Custom Edition")
clock = pygame.time.Clock()
BLACK, WHITE = (0, 0, 0), (255, 255, 255)
NEON_RED, NEON_BLUE = (255, 17, 104), (0, 229, 255)
NEON_GREEN, NEON_YELLOW = (57, 255, 20), (255, 234, 0)
POWER_GOLD, PURPLE, MAGENTA = (255, 215, 0), (155, 89, 182), (232, 67, 147)
ICE_FRICTION = 0.994
SKINS = [
    {"name": "1 - Classic Neon", "bg": (10, 10, 12), "lines": NEON_GREEN, "puck": NEON_YELLOW},
    {"name": "2 - Ice Hockey", "bg": (230, 240, 245), "lines": (41, 128, 185), "puck": (39, 174, 96)},
    {"name": "3 - Cyber Glow Grid", "bg": (5, 5, 20), "lines": MAGENTA, "puck": WHITE},
    {"name": "4 - Retro Synth Wave", "bg": (20, 10, 30), "lines": (255, 0, 128), "puck": WHITE}
]
COLORS = [NEON_RED, NEON_BLUE, NEON_GREEN, NEON_YELLOW]
COLOR_NAMES = ["1 - Neon Red", "2 - Neon Blue", "3 - Neon Green", "4 - Neon Yellow"]
current_skin_idx = 0
score1, score2, MAX_SCORE = 0, 0, 7
game_over, is_single_player = False, True
game_state, ai_difficulty = "MAIN_MENU", "MEDIUM"
p1_chosen_shape = "CIRCLE"
p1_chosen_color = NEON_RED
p2_chosen_shape = "CIRCLE"
p2_chosen_color = NEON_BLUE
def scale_pos(x, y): return (int(x * (current_w / BASE_WIDTH)), int(y * (current_h / BASE_HEIGHT)))
def scale_val(val): return int(val * (min(current_w / BASE_WIDTH, current_h / BASE_HEIGHT)))
def draw_glow_circle(surface, color, center, radius, thick=0):
    for i in range(5, 0, -1):
        alpha = int(55 / i)
        glow_surf = pygame.Surface((radius * 2 + i * 4, radius * 2 + i * 4), pygame.SRCALPHA)
        pygame.draw.circle(glow_surf, color + (alpha,), (radius + i * 2, radius + i * 2), radius + i, thick)
        surface.blit(glow_surf, (center[0] - radius - i * 2, center[1] - radius - i * 2))
class PowerUpOrb:
    def __init__(self):
        self.radius = 14
        self.active = False
        self.types = ["GROW", "SHRINK", "FAST", "SLOW", "WALL", "DUPLICATE", "BLACKHOLE", "SLIME", "SIDEWALL", "TRIANGLE"]
        self.colors = {"GROW": NEON_GREEN, "SHRINK": NEON_RED, "FAST": POWER_GOLD, "SLOW": PURPLE, "WALL": MAGENTA, "DUPLICATE": NEON_BLUE, "BLACKHOLE": (100, 30, 200), "SLIME": (30, 200, 30), "SIDEWALL": (200, 100, 30), "TRIANGLE": MAGENTA}
    def spawn(self):
        self.x, self.y = random.randint(100, BASE_WIDTH - 100), random.randint(230, BASE_HEIGHT - 230)
        self.type = random.choice(self.types)
        self.color = self.colors[self.type]
        self.active = True
    def draw(self, surface):
        if not self.active: return
        s_pos, s_rad = scale_pos(self.x, self.y), scale_val(self.radius)
        draw_glow_circle(surface, self.color, s_pos, s_rad)
        pygame.draw.circle(surface, self.color, s_pos, s_rad, max(1, scale_val(2)))
        pygame.draw.circle(surface, WHITE, s_pos, max(1, s_rad - scale_val(5)))
class Mallet:
    def __init__(self, x, y, top_bound, bottom_bound, side_id):
        self.x, self.y = x, y
        self.base_radius, self.radius = 24, 24
        self.vel_x, self.vel_y, self.speed = 0, 0, 5.0
        self.top_bound, self.bottom_bound, self.side_id = top_bound, bottom_bound, side_id
        self.power_timer = 0
        self.wall_active, self.wall_timer = False, 0
        self.sidewall_active, self.sidewall_timer = False, 0
        self.shape_mode = "CIRCLE"
        self.custom_color = WHITE
    def update_human(self, keys, up, down, left, right):
        if self.power_timer > 0:
            self.power_timer -= 1
            if self.power_timer == 0: self.radius, self.shape_mode, self.speed = self.base_radius, p1_chosen_shape if self.side_id==2 else p2_chosen_shape, 5.0
        if self.wall_active: self.wall_timer -= 1; self.wall_active = self.wall_timer > 0
        if self.sidewall_active: self.sidewall_timer -= 1; self.sidewall_active = self.sidewall_timer > 0
        self.vel_x, self.vel_y = 0, 0
        if keys[left]: self.vel_x = -self.speed
        if keys[right]: self.vel_x = self.speed
        if keys[up]: self.vel_y = -self.speed
        if keys[down]: self.vel_y = self.speed
        self.x, self.y = self.x + self.vel_x, self.y + self.vel_y
        self.constrain_position()
    def update_ai(self, pucks_list):
        if self.power_timer > 0:
            self.power_timer -= 1
            if self.power_timer == 0: self.radius, self.shape_mode, self.speed = self.base_radius, p2_chosen_shape, 4.5
        if self.wall_active: self.wall_timer -= 1; self.wall_active = self.wall_timer > 0
        if self.sidewall_active: self.sidewall_timer -= 1; self.sidewall_active = self.sidewall_timer > 0
        self.speed = 6.2 if self.shape_mode == "TRIANGLE" else 4.5
        puck = pucks_list[0]
        for p in pucks_list:
            if p.y < puck.y: puck = p
        self.vel_x, self.vel_y = 0, 0
        if puck.y < 390:
            if self.x < puck.x - 10: self.vel_x = self.speed
            elif self.x > puck.x + 10: self.vel_x = -self.speed
            if self.y < puck.y - 10: self.vel_y = self.speed
            elif self.y > puck.y + 10: self.vel_y = -self.speed
        else:
            home_y = 150
            if self.y < home_y - 6: self.vel_y = self.speed * 0.8
            elif self.y > home_y + 6: self.vel_y = -self.speed * 0.8
            if self.x < BASE_WIDTH // 2 - 6: self.vel_x = self.speed * 0.8
            elif self.x > BASE_WIDTH // 2 + 6: self.vel_x = -self.speed * 0.8
        self.x, self.y = self.x + self.vel_x, self.y + self.vel_y
        self.constrain_position()
    def constrain_position(self):
        if self.x - self.radius < 20: self.x = 20 + self.radius
        if self.x + self.radius > BASE_WIDTH - 20: self.x = BASE_WIDTH - 20 - self.radius
        if self.y - self.radius < self.top_bound: self.y = self.top_bound + self.radius
        if self.y + self.radius > self.bottom_bound: self.y = self.bottom_bound - self.radius
    def draw(self, surface):
        s_pos, s_rad = scale_pos(self.x, self.y), scale_val(self.radius)
        dc = MAGENTA if self.shape_mode == "TRIANGLE" and self.power_timer > 0 else self.custom_color
        if self.shape_mode == "CIRCLE":
            draw_glow_circle(surface, dc, s_pos, s_rad)
            pygame.draw.circle(surface, dc, s_pos, s_rad)
            pygame.draw.circle(surface, WHITE, s_pos, max(1, s_rad - scale_val(6)), max(1, scale_val(2)))
        elif self.shape_mode == "TRIANGLE":
            # --- FIXED TUPLE SUBTRACTION TO REMOVE TYPEERROR ---
            p1 = (s_pos[0], s_pos[1] - s_rad)
            p2 = (s_pos[0] - s_rad, s_pos[1] + s_rad)
            p3 = (s_pos[0] + s_rad, s_pos[1] + s_rad)
            pygame.draw.polygon(surface, dc, [p1, p2, p3])
            pygame.draw.polygon(surface, WHITE, [p1, p2, p3], max(1, scale_val(3)))
        if self.wall_active: pygame.draw.line(surface, MAGENTA, scale_pos(BASE_WIDTH // 2 - 80, 40 if self.side_id == 1 else BASE_HEIGHT - 40), scale_pos(BASE_WIDTH // 2 + 80, 40 if self.side_id == 1 else BASE_HEIGHT - 40), scale_val(8))
        if self.sidewall_active: pygame.draw.line(surface, (200, 100, 30), scale_pos(20, 160 if self.side_id == 1 else BASE_HEIGHT - 160), scale_pos(BASE_WIDTH - 20, 160 if self.side_id == 1 else BASE_HEIGHT - 160), scale_val(10))
class Puck:
    def __init__(self, is_clone=False):
        self.radius, self.is_clone, self.trail = 12, is_clone, []
        self.corner_stuck_timer = 0
        self.reset()
    def reset(self):
        self.x, self.y = BASE_WIDTH // 2, BASE_HEIGHT // 2
        self.vel_x, self.vel_y = random.uniform(-2.5, 2.5), random.choice([-5.0, 5.0])
        self.speed_modifier, self.last_hit_by = 1.0, None
        self.corner_stuck_timer = 0
    def update(self):
        self.vel_x, self.vel_y = self.vel_x * ICE_FRICTION, self.vel_y * ICE_FRICTION
        self.x, self.y = self.x + (self.vel_x * self.speed_modifier), self.y + (self.vel_y * self.speed_modifier)
        self.trail.append(scale_pos(self.x, self.y))
        if len(self.trail) > 6: self.trail.pop(0)
        in_corner = (self.x < 65 or self.x > BASE_WIDTH - 65) and (self.y < 65 or self.y > BASE_HEIGHT - 65)
        if in_corner and math.hypot(self.vel_x, self.vel_y) < 1.5:
            self.corner_stuck_timer += 1
            if self.corner_stuck_timer > 60:
                self.vel_x = random.choice([-4.0, 4.0])
                self.vel_y = random.choice([-4.0, 4.0])
                self.corner_stuck_timer = 0
        else: self.corner_stuck_timer = 0
        if self.x - self.radius < 20: self.x, self.vel_x = 20 + self.radius, self.vel_x * -1
        elif self.x + self.radius > BASE_WIDTH - 20: self.x, self.vel_x = BASE_WIDTH - 20 - self.radius, self.vel_x * -1
    def draw(self, surface):
        skin = SKINS[current_skin_idx]
        current_glow = skin["puck"]
        for i, pos in enumerate(self.trail):
            rad = scale_val(int(self.radius * (i / len(self.trail))))
            if rad > 0: pygame.draw.circle(surface, current_glow, pos, rad, 1)
        s_pos, s_rad = scale_pos(self.x, self.y), scale_val(self.radius)
        draw_glow_circle(surface, current_glow, s_pos, s_rad)
        pygame.draw.circle(surface, WHITE, s_pos, s_rad)
player1 = Mallet(BASE_WIDTH // 2, 650, 405, BASE_HEIGHT - 20, 2)
player2 = Mallet(BASE_WIDTH // 2, 150, 20, 395, 1)
pucks = [Puck()]
orb = PowerUpOrb()
orb_spawn_timer = 200
blackhole_active, blackhole_timer, bh_x, bh_y = False, 0, 300, 400
slime_active, slime_timer = False, 0
font, large_font = pygame.font.SysFont("Arial", 28, bold=True), pygame.font.SysFont("Arial", 40, bold=True)
resume_btn = pygame.Rect(BASE_WIDTH // 2 - 100, 250, 200, 45)
restart_btn = pygame.Rect(BASE_WIDTH // 2 - 100, 315, 200, 45)
home_btn = pygame.Rect(BASE_WIDTH // 2 - 100, 380, 200, 45)
while True:
    skin = SKINS[current_skin_idx]
    screen.fill(skin["bg"])
    mouse_pos = pygame.mouse.get_pos()
    current_w, current_h = screen.get_size()
    scale_x, scale_y = current_w / BASE_WIDTH, current_h / BASE_HEIGHT
    # --- FIXED TUPLE DIVISION TO PREVENT RE-CRASHING ---
    v_mouse = (int(mouse_pos[0] / scale_x), int(mouse_pos[1] / scale_y))
    menu_icon_rect = pygame.Rect(45, BASE_HEIGHT // 2 - 17, 35, 35)
    for event in pygame.event.get():
        if event.type == pygame.QUIT: pygame.quit(); sys.exit()
        if event.type == pygame.VIDEORESIZE: current_w, current_h = event.w, event.h; screen = pygame.display.set_mode((event.w, event.h), pygame.RESIZABLE)
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if game_state == "PLAYING" and menu_icon_rect.collidepoint(v_mouse): game_state = "PAUSED"
            elif game_state == "PAUSED":
                if resume_btn.collidepoint(v_mouse): game_state = "PLAYING"
                elif restart_btn.collidepoint(v_mouse): score1, score2, game_over, pucks, blackhole_active, slime_active, game_state = 0, 0, False, [Puck()], False, False, "PLAYING"
                elif home_btn.collidepoint(v_mouse): score1, score2, game_over, pucks, blackhole_active, slime_active, game_state = 0, 0, False, [Puck()], False, False, "MAIN_MENU"
        if event.type == pygame.KEYDOWN:
            if game_state == "MAIN_MENU":
                if event.key == pygame.K_1: is_single_player, game_state = True, "P1_SHAPE"
                elif event.key == pygame.K_2: is_single_player, game_state = False, "P1_SHAPE"
            elif game_state == "P1_SHAPE":
                if event.key in [pygame.K_1, pygame.K_2]: p1_chosen_shape, game_state = ("CIRCLE" if event.key==pygame.K_1 else "TRIANGLE"), "P1_COLOR"
            elif game_state == "P1_COLOR":
                if event.key in [pygame.K_1, pygame.K_2, pygame.K_3, pygame.K_4]: p1_chosen_color, game_state = COLORS[int(event.unicode)-1], ("SKIN_MENU" if is_single_player else "P2_SHAPE")
            elif game_state == "P2_SHAPE":
                if event.key in [pygame.K_1, pygame.K_2]: p2_chosen_shape, game_state = ("CIRCLE" if event.key==pygame.K_1 else "TRIANGLE"), "P2_COLOR"
            elif game_state == "P2_COLOR":
                if event.key in [pygame.K_1, pygame.K_2, pygame.K_3, pygame.K_4]: p2_chosen_color, game_state = COLORS[int(event.unicode)-1], "SKIN_MENU"
            elif game_state == "SKIN_MENU":
                if event.key in [pygame.K_1, pygame.K_2, pygame.K_3, pygame.K_4]: current_skin_idx, game_state = int(event.unicode)-1, ("DIFF_MENU" if is_single_player else "PLAYING")
            elif game_state == "DIFF_MENU":
                if event.key in [pygame.K_1, pygame.K_2, pygame.K_3]: ai_difficulty, game_state = ("EASY" if event.key == pygame.K_1 else ("MEDIUM" if event.key == pygame.K_2 else "HARD")), "PLAYING"
            elif game_state == "PLAYING" and game_over and event.key == pygame.K_SPACE: score1, score2, game_over, game_state, pucks = 0, 0, False, "MAIN_MENU", [Puck()]
    player1.shape_mode, player1.custom_color = p1_chosen_shape, p1_chosen_color
    player2.shape_mode, player2.custom_color = p2_chosen_shape, p2_chosen_color
    if game_state == "MAIN_MENU":
        screen.blit(large_font.render("Glow Hockey 2", True, skin["lines"]), scale_pos(BASE_WIDTH // 2 - 110, BASE_HEIGHT // 2 - 140))
        screen.blit(font.render("Press 1 - Single Player (vs AI)", True, NEON_RED), scale_pos(BASE_WIDTH // 2 - 160, BASE_HEIGHT // 2 - 20))
        screen.blit(font.render("Press 2 - 2 Player Mode (Local)", True, NEON_BLUE), scale_pos(BASE_WIDTH // 2 - 160, BASE_HEIGHT // 2 + 30))
    elif game_state == "P1_SHAPE":
        screen.blit(large_font.render("Player 1 Token Shape", True, WHITE), scale_pos(140, BASE_HEIGHT // 2 - 80))
        screen.blit(font.render("Press 1 - Classic Circle", True, NEON_GREEN), scale_pos(170, BASE_HEIGHT // 2 - 10))
        screen.blit(font.render("Press 2 - Sharp Triangle", True, POWER_GOLD), scale_pos(170, BASE_HEIGHT // 2 + 30))
    elif game_state == "P1_COLOR":
        screen.blit(large_font.render("Player 1 Token Color", True, WHITE), scale_pos(140, BASE_HEIGHT // 2 - 120))
        for idx, n in enumerate(COLOR_NAMES): screen.blit(font.render(n, True, COLORS[idx]), scale_pos(170, BASE_HEIGHT // 2 - 50 + (idx * 40)))
    elif game_state == "P2_SHAPE":
        screen.blit(large_font.render("Player 2 Token Shape", True, WHITE), scale_pos(140, BASE_HEIGHT // 2 - 80))
        screen.blit(font.render("Press 1 - Classic Circle", True, NEON_GREEN), scale_pos(170, BASE_HEIGHT // 2 - 10))
        screen.blit(font.render("Press 2 - Sharp Triangle", True, POWER_GOLD), scale_pos(170, BASE_HEIGHT // 2 + 30))
    elif game_state == "P2_COLOR":
        screen.blit(large_font.render("Player 2 Token Color", True, WHITE), scale_pos(140, BASE_HEIGHT // 2 - 120))
        for idx, n in enumerate(COLOR_NAMES): screen.blit(font.render(n, True, COLORS[idx]), scale_pos(170, BASE_HEIGHT // 2 - 50 + (idx * 40)))
    elif game_state == "SKIN_MENU":
        screen.blit(large_font.render("Select Table Theme Arena", True, WHITE), scale_pos(110, BASE_HEIGHT // 2 - 160))
        for idx, s in enumerate(SKINS): screen.blit(font.render(s["name"], True, s["lines"]), scale_pos(160, BASE_HEIGHT // 2 - 60 + (idx * 45)))
    elif game_state == "DIFF_MENU":
        screen.blit(large_font.render("Select AI Difficulty", True, WHITE), scale_pos(150, BASE_HEIGHT // 2 - 120))
        screen.blit(font.render("1 - Easy Mode", True, NEON_GREEN), scale_pos(190, BASE_HEIGHT // 2 - 20))
        screen.blit(font.render("2 - Medium Mode", True, POWER_GOLD), scale_pos(190, BASE_HEIGHT // 2 + 30))
        screen.blit(font.render("3 - Hard Mode", True, NEON_RED), scale_pos(190, BASE_HEIGHT // 2 + 80))
    elif game_state in ["PLAYING", "PAUSED"]:
        if game_state == "PLAYING" and not game_over:
            keys = pygame.key.get_pressed()
            player1.update_human(keys, pygame.K_w, pygame.K_s, pygame.K_a, pygame.K_d)
            if is_single_player: player2.update_ai(pucks)
            else: player2.update_human(keys, pygame.K_UP, pygame.K_DOWN, pygame.K_LEFT, pygame.K_RIGHT)
            if blackhole_active: blackhole_timer -= 1; blackhole_active = blackhole_timer > 0
            if slime_active: slime_timer -= 1; slime_active = slime_timer > 0
            for pck in pucks:
                pck.update()
                if blackhole_active:
                    dx, dy = bh_x - pck.x, bh_y - pck.y
                    dist = math.hypot(dx, dy)
                    if dist > 10: pck.vel_x, pck.vel_y = pck.vel_x + (dx / dist) * 0.18, pck.vel_y + (dy / dist) * 0.18
            if not orb.active:
                orb_spawn_timer -= 1
                if orb_spawn_timer <= 0: orb.spawn(); orb_spawn_timer = 240
            else:
                for pck in pucks:
                    if math.hypot(pck.x - orb.x, pck.y - orb.y) < pck.radius + orb.radius:
                        orb.active, beneficiary = False, (pck.last_hit_by if pck.last_hit_by else player1)
                        opponent = player2 if beneficiary == player1 else player1
                        if orb.type == "GROW": beneficiary.radius, beneficiary.power_timer = int(beneficiary.base_radius * 1.5), 360
                        elif orb.type == "SHRINK": opponent.radius, opponent.power_timer = int(opponent.base_radius * 0.6), 360
                        elif orb.type == "FAST": [setattr(pk, 'speed_modifier', 1.6) for pk in pucks]
                        elif orb.type == "SLOW": [setattr(pk, 'speed_modifier', 0.55) for pk in pucks]
                        elif orb.type == "WALL": beneficiary.wall_active, beneficiary.wall_timer = True, 400
                        elif orb.type == "DUPLICATE" and len(pucks) < 2: pucks.append(Puck(is_clone=True))
                        elif orb.type == "BLACKHOLE": blackhole_active, blackhole_timer = True, 360
                        elif orb.type == "SLIME": slime_active, slime_timer = True, 360
                        elif orb.type == "SIDEWALL": beneficiary.sidewall_active, beneficiary.sidewall_timer = True, 360
                        elif orb.type == "TRIANGLE": beneficiary.shape_mode, beneficiary.speed, beneficiary.radius, beneficiary.power_timer = "TRIANGLE", 6.2, 34, 360
            for pck in pucks:
                if player1.wall_active and pck.y + pck.radius > BASE_HEIGHT - 42 and BASE_WIDTH // 2 - 80 < pck.x < BASE_WIDTH // 2 + 80: pck.y, pck.vel_y = BASE_HEIGHT - 42 - pck.radius, pck.vel_y * -1
                if player2.wall_active and pck.y - pck.radius < 42 and BASE_WIDTH // 2 - 80 < pck.x < BASE_WIDTH // 2 + 80: pck.y, pck.vel_y = 42 + pck.radius, pck.vel_y * -1
                if player1.sidewall_active and pck.y + pck.radius > BASE_HEIGHT - 162: pck.y, pck.vel_y = BASE_HEIGHT - 162 - pck.radius, pck.vel_y * -1
                if player2.sidewall_active and pck.y - pck.radius < 162: pck.y, pck.vel_y = 162 + pck.radius, pck.vel_y * -1
                for p in [player1, player2]:
                    if math.hypot(pck.x - p.x, pck.y - p.y) < p.radius + pck.radius:
                        angle = math.atan2(pck.y - p.y, pck.x - p.x); pck.last_hit_by = p
                        pck.vel_x, pck.vel_y = math.cos(angle) * 8.0, math.sin(angle) * 8.0
                        pck.x = p.x + math.cos(angle) * (p.radius + pck.radius)
                if pck.y - pck.radius < 20:
                    if BASE_WIDTH // 2 - 85 < pck.x < BASE_WIDTH // 2 + 85: score1, game_over = score1 + 1, score1 + 1 >= MAX_SCORE; pucks.remove(pck) if len(pucks) > 1 else pck.reset()
                    else: pck.y, pck.vel_y = 20 + pck.radius, pck.vel_y * -1
                elif pck.y + pck.radius > BASE_HEIGHT - 20:
                    if BASE_WIDTH // 2 - 85 < pck.x < BASE_WIDTH // 2 + 85: score2, game_over = score2 + 1, score2 + 1 >= MAX_SCORE; pucks.remove(pck) if len(pucks) > 1 else pck.reset()
                    else: pck.y, pck.vel_y = BASE_HEIGHT - 20 - pck.radius, pck.vel_y * -1
        pygame.draw.rect(screen, skin["lines"], (scale_val(20), scale_val(20), current_w - scale_val(40), current_h - scale_val(40)), scale_val(6))
        pygame.draw.line(screen, skin["lines"], scale_pos(20, BASE_HEIGHT // 2), scale_pos(BASE_WIDTH - 20, BASE_HEIGHT // 2), 2)
        pygame.draw.circle(screen, skin["lines"], scale_pos(BASE_WIDTH // 2, BASE_HEIGHT // 2), scale_val(70), 2)
        pygame.draw.rect(screen, skin["bg"], pygame.Rect(scale_pos(BASE_WIDTH // 2 - 85, 12), (scale_val(170), scale_val(14))))
        pygame.draw.rect(screen, skin["bg"], pygame.Rect(scale_pos(BASE_WIDTH // 2 - 85, BASE_HEIGHT - 26), (scale_val(170), scale_val(14))))
        if blackhole_active: draw_glow_circle(screen, (130, 0, 255), scale_pos(300, 400), scale_val(40)); pygame.draw.circle(screen, BLACK, scale_pos(300, 400), scale_val(25))
        orb.draw(screen); player1.draw(screen); player2.draw(screen)
        for pck in pucks: pck.draw(screen)
        if slime_active:
            slime_surf = pygame.Surface((current_w, current_h), pygame.SRCALPHA); slime_surf.fill((30, 230, 30, 85)); screen.blit(slime_surf, (0, 0))
        screen.blit(font.render(str(score2), True, player2.custom_color), scale_pos(35, BASE_HEIGHT // 2 - 50))
        screen.blit(font.render(str(score1), True, player1.custom_color), scale_pos(35, BASE_HEIGHT // 2 + 15))
        hx, hy = scale_pos(menu_icon_rect.centerx, menu_icon_rect.centery)
        pygame.draw.rect(screen, WHITE, pygame.Rect(hx - scale_val(12), hy, scale_val(24), scale_val(18)))
        pygame.draw.polygon(screen, WHITE, [(hx, hy - scale_val(14)), (hx - scale_val(18), hy + scale_val(1)), (hx + scale_val(18), hy + scale_val(1))])
        pygame.draw.rect(screen, BLACK, pygame.Rect(hx - scale_val(4), hy + scale_val(8), scale_val(8), scale_val(10)))
        if game_over: screen.blit(large_font.render(f"{'Player 1' if score1 >= MAX_SCORE else ('AI System' if is_single_player else 'Player 2')} Wins!", True, WHITE), scale_pos(BASE_WIDTH // 2 - 150, BASE_HEIGHT // 2 - 60))
        if game_state == "PAUSED":
            overlay = pygame.Surface((current_w, current_h), pygame.SRCALPHA); overlay.fill((0, 0, 0, 180)); screen.blit(overlay, (0, 0))
            for btn, name, color in [(resume_btn, "Resume", NEON_GREEN), (restart_btn, "Restart", NEON_YELLOW), (home_btn, "Home Menu", NEON_RED)]:
                s_btn = pygame.Rect(scale_pos(btn.x, btn.y), (scale_val(btn.width), scale_val(btn.height)))
                pygame.draw.rect(screen, BLACK, s_btn, border_radius=scale_val(6)); draw_glow_circle(screen, color, s_btn.center, scale_val(40))
                screen.blit(font.render(name, True, color), (s_btn.centerx - 40, s_btn.centery - 15))
    pygame.display.flip()
    clock.tick(60)
