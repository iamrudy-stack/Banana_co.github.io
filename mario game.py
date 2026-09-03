from tkinter import Tk, Canvas, Frame, Label, BOTH, messagebox, simpledialog
import random
import traceback
import sys

# =========================================================================
# 1. GRAPHICAL WINDOW SETUP & ENGINE TRAJECTORY VALUES
# =========================================================================
root = Tk()
root.title("Neon Retro Mario Platformer - Infinite Underground Vault Edition")
root.geometry("800x450")
root.resizable(False, False)

GRAVITY = 1.2
JUMP_FORCE = -18  
WALK_SPEED = 5
FPS = 60
FRAME_DELAY = int(1000 / FPS)  

player_x = 100
player_y = 340
player_vx = 0
player_vy = 0
is_grounded = True

keys_pressed = {
    "Left": False,
    "Right": False,
    "Up": False,
    "Down": False
}

current_level = 1
camera_offset_x = 0
collected_coins = 0
EXIT_GATE_X = 8400  

star_timer = 0         
has_yoshi = False      
can_double_jump = False 
iframes = 0            

blind_timer = 0
slow_timer = 0
time_left_frames = 180 * FPS 

LEVEL_NAMES = {
    1: "Mushroom Grasslands",
    2: "Toxic Piranha Sewers",
    3: "Bioluminescent Caves",
    4: "Spooky Ghost Crypt",
    5: "Sunset Koopa Desert",
    6: "Industrial Cyber Hub",
    7: "Kamek's Magic Domain",
    8: "Bowser's Volcanic Fort"
}

platforms = []
active_coins = []
active_enemies = []  
active_stars = []      
active_yoshis = []     
active_fireballs = []  

exit_x_coords = {"x": 1000, "y": 200}
exit_y_coords = {"x": 2100, "y": 200}
plant_timer = 0  
in_sub_room = False
# Pad line 69
# Pad line 70
# Pad line 71
# Pad line 72
# Pad line 73
# Pad line 74
# Pad line 75
LEVEL_THEMES = {
    1: {"name": "Mushroom Grasslands",  "bg": "#E0F2FE", "block": "#16A34A", "border": "#15803D", "pipe_fill": "#198754", "pipe_rim": "#22C55E"}, 
    2: {"name": "Toxic Piranha Sewers",  "bg": "#F0FDFA", "block": "#065F46", "border": "#047857", "pipe_fill": "#115E59", "pipe_rim": "#14B8A6"}, 
    3: {"name": "Bioluminescent Caves",  "bg": "#F5F3FF", "block": "#5B21B6", "border": "#4C1D95", "pipe_fill": "#701A75", "pipe_rim": "#A21CAF"}, 
    4: {"name": "Spooky Ghost Crypt",   "bg": "#F8FAFC", "block": "#1E293B", "border": "#334155", "pipe_fill": "#475569", "pipe_rim": "#94A3B8"}, 
    5: {"name": "Sunset Koopa Desert",  "bg": "#FFF7ED", "block": "#D97706", "border": "#B45309", "pipe_fill": "#9A3412", "pipe_rim": "#EA580C"}, 
    6: {"name": "Industrial Cyber Hub",  "bg": "#F1F5F9", "block": "#374151", "border": "#1F2937", "pipe_fill": "#1F2937", "pipe_rim": "#4B5563"}, 
    7: {"name": "Kamek's Magic Domain",  "bg": "#EEF2FF", "block": "#4338CA", "border": "#312E81", "pipe_fill": "#6D28D9", "pipe_rim": "#C084FC"}, 
    8: {"name": "Bowser's Volcanic Fort","bg": "#18181B", "block": "#27272A", "border": "#09090B", "pipe_fill": "#991B1B", "pipe_rim": "#EF4444"}  
}

BLOCK_SIZE = 40

# =========================================================================
# 2. ARCHITECTURAL STRINGS MATRICES FOR THE STAGE DESIGNS
# =========================================================================
LEVEL_1_MAP = [
    "                                                            ",
    "                                                            ",
    "             BBBB                                           ",
    "                                                            ",
    "       BBBB        BBBB                                     ",
    "                                   BBB                      ",
    "    BBB G  BB  G BB  G BB  G BBBBB   G     S   ^^^^   G     ",  
    "BBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBB"
]

LEVEL_2_MAP = [
    "                                                            ",
    "                 BBBB                                       ",
    "               BB    BB               BBBBBBBBBBBBBBBBBBBBBB",
    "             BB        BB             BB                    ",
    "       BBBB        P       BBBB       BB   X                ",
    "                     P                BB   U   U   U   U   G  ",  
    "    BBB    BBBB     BBBB       BBB    BBBBBBBBBBBBBBBBBBBBBB",  
    "BBBBBB   BBBBBBBBBBBBBBBBBB   BBBBBBBB A                    "  
]

COIN_REGISTRY = {
    1: [{"x": 260, "y": 200, "alive": True}, {"x": 620, "y": 200, "alive": True}],
    2: [{"x": 420, "y": 160, "alive": True}, {"x": 1000, "y": 240, "alive": True}],
    3: [{"x": 600, "y": 160, "alive": True}, {"x": 1200, "y": 160, "alive": True}],
    4: [{"x": 800, "y": 200, "alive": True}, {"x": 2400, "y": 200, "alive": True}],
    5: [{"x": 1200, "y": 120, "alive": True}, {"x": 2400, "y": 120, "alive": True}],
    6: [{"x": 1000, "y": 150, "alive": True}, {"x": 3000, "y": 150, "alive": True}],
    7: [{"x": 600, "y": 140, "alive": True}, {"x": 1800, "y": 140, "alive": True}],
    8: [{"x": 800, "y": 100, "alive": True}, {"x": 2800, "y": 100, "alive": True}]
}

def press_key(event):
    if event.keysym in ["Left", "a", "A"]: keys_pressed["Left"] = True
    if event.keysym in ["Right", "d", "D"]: keys_pressed["Right"] = True
    if event.keysym in ["Up", "w", "W", "space"]: keys_pressed["Up"] = True
    if event.keysym in ["Down", "s", "S"]: keys_pressed["Down"] = True

def release_key(event):
    if event.keysym in ["Left", "a", "A"]: keys_pressed["Left"] = False
    if event.keysym in ["Right", "d", "D"]: keys_pressed["Right"] = False
    if event.keysym in ["Up", "w", "W", "space"]: keys_pressed["Up"] = False
    if event.keysym in ["Down", "s", "S"]: keys_pressed["Down"] = False
# Pad line 73
# Pad line 74
# Pad line 75
LEVEL_3_MAP = [
    "                                                            ",
    "               BBBB              BBBB                       ",
    "             BB    BB          BB    BBBBBBBBBBBBBBBBBBBBBB ",
    "                 G        G          BB   X                B",
    "       BBBBBBBBBBBBBBBBBBBBBB        BB                    B",
    "     BBBBBBBBBBBBBBBBBBBBBB       G  BB  G   U   U   U  G  B",
    "    BBBBBBBBBBBBBBBBBBBBBB     G     BBBBBBBBBBBBBBBBBBBBBB ",
    "BBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBA                      "
]

LEVEL_4_MAP = [
    "                                                            ",
    "         BBBBBBBBBB   S               ",
    "                                      BBBBBBBBBBBBBBBBBBBBBB",
    "      BB            BB              BBBB   X                  ",
    "                                      BB                      ", 
    "    BB   M            M   ^^^^BB    BB   M   U   U   M   M  BB", 
    "         BBBBBBBBBB                    BBBBBBBBBBBBBBBBBBBBBB",
    "BBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBA                      "
]

LEVEL_5_MAP = [
    "                                                            ",
    "                                             S              ",
    "                                                            ",
    "              BBBBBBB                 BBBBBBBBBBBBBBBBBBBBBB",
    "                                      BB   X                  ",
    "       BBBBBB         BBBBBB    ^^^^  BB                      ",
    "                   K         K     K  BB   U   S   U   K   K  ", 
    "BBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBA                      "
]

LEVEL_6_MAP = [
    "                                                           S",
    "                     P                            G         ",
    "       BBBBBBBBBBBBB                        BBBB        BBBB",
    "                                  M            M        BB  ",
    "  BBBBBBBBBBBBBBBBBBBB   ^^^^   BBBBBB       BBBBBB     BB  ",
    "  BBBBBBBBBBBBBBBBBBBB                                  BB  ",
    "                             G      G     G      G      BBBB",
    "BBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBB   BBBBBBBBBBBBBBBBBBBBBA   " 
]

LEVEL_7_MAP = [
    "                                                            ",
    "                                                            ",
    "               BBBBBBBB                                     ",
    "                                  S                         ",
    "         BBBB   ^^^^     BBBBBBBBBBBBBBBB            BBBB   ",
    "                                                            ",
    "    BB    M     M     M     M   ^^^^             M     M    ", 
    "BBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBBB"
]

LEVEL_8_MAP = [
    "                                                            ",
    "                     P                            P         ",
    "       BBBB         BBBB       BBBBBBBB          BBBB       ",
    "                 G   G    M     M   ^^^^ G   K   K          ",
    "  BBBBBBBBBB   BBBBBBBBBB   BBBBBB       BBBBBBBBBB         ",
    "  BBBBBBBBBB                                                ",
    "                ^^^^                                        ", 
    "BBBBBBBBBBBB   BBBBBBBB   BBBBBBBBBB   BBBBBB   BBBBBBBBBBBB" 
]
# Pad line 74
# Pad line 75
LEVEL_DATAREGS = {
    1: LEVEL_1_MAP, 2: LEVEL_2_MAP, 3: LEVEL_3_MAP, 4: LEVEL_4_MAP, 
    5: LEVEL_5_MAP, 6: LEVEL_6_MAP, 7: LEVEL_7_MAP, 8: LEVEL_8_MAP
}

root.bind("<KeyPress>", press_key)
root.bind("<KeyRelease>", release_key)

def load_level_structural_layout(level_id):
    global platforms, active_coins, active_enemies, active_stars, active_yoshis, active_fireballs, exit_x_coords, exit_y_coords
    platforms.clear(); active_coins.clear(); active_enemies.clear(); active_stars.clear(); active_yoshis.clear(); active_fireballs.clear()
    exit_x_coords = {"x": 2000, "y": 600}; exit_y_coords = {"x": 4000, "y": 600}
    level_map = LEVEL_DATAREGS.get(level_id, LEVEL_1_MAP)
    vertical_offset = 450 - (len(level_map) * BLOCK_SIZE)
    # 3. HIGH DENSITY PROCEDURAL LONG DISTANCE GENERATION LOOP (8,000+ Pixels)
    for section in range(4):
        x_shift = section * 2000
        for row_idx, row_string in enumerate(level_map):
            for col_idx, character in enumerate(row_string):
                x1 = col_idx * BLOCK_SIZE + x_shift
                y1 = (row_idx * BLOCK_SIZE) + vertical_offset
                if character == "B":
                    platforms.append({"x1": x1, "y1": y1, "x2": x1 + BLOCK_SIZE, "y2": y1 + BLOCK_SIZE})
                elif character == "A": 
                    platforms.append({"x1": x1, "y1": y1, "x2": x1 + BLOCK_SIZE, "y2": y1 + BLOCK_SIZE, "pipe_sys": "A"})
                    exit_x_coords = {"x": x1 + 5, "y": y1 + 300}
                elif character == "X": 
                    platforms.append({"x1": x1, "y1": y1, "x2": x1 + BLOCK_SIZE, "y2": y1 + BLOCK_SIZE, "pipe_sys": "X"})
                    exit_y_coords = {"x": x1 + 5, "y": y1 - 40}
                elif character == "^": 
                    active_enemies.append({"type": "spikes", "alive": True, "x": x1, "y": y1 + 20, "w": 40, "h": 20})
                elif character == "G": 
                    active_enemies.append({"type": "goomba", "alive": True, "x": x1, "y": y1 + 10, "w": 30, "h": 30, "vx": -2, "start_x": x1, "range": 120})
                elif character == "P": 
                    active_enemies.append({"type": "plant", "alive": True, "x": x1 + 5, "y_anchor": y1 + 40, "w": 30, "h": 40, "current_y": y1 + 40})
                elif character == "K": 
                    active_enemies.append({"type": "koopa", "alive": True, "x": x1, "y": y1 + 5, "w": 32, "h": 35, "vx": -3.5, "start_x": x1, "range": 200, "is_shell": False})
                elif character == "M": 
                    active_enemies.append({"type": "minion", "alive": True, "x": x1, "y": y1 + 10, "w": 28, "h": 28, "vx": -1.5, "start_x": x1, "range": 100})
                elif character == "S": 
                    active_stars.append({"x": x1 + 10, "y": y1 + 10, "w": 20, "h": 20, "alive": True})
                elif character == "Y": 
                    active_yoshis.append({"x": x1 + 5, "y": y1 + 10, "w": 30, "h": 30, "alive": True})
                elif character == "U": 
                    active_coins.append({"x": x1 + 12, "y": y1 + 12, "alive": True})
        # Automated Dynamic Swarm Spawner additions for layout intensity
        for i in range(4):
            spawn_x = x_shift + 400 + (i * 350)
            active_enemies.append({"type": "goomba", "alive": True, "x": spawn_x, "y": 370, "w": 30, "h": 30, "vx": -2, "start_x": spawn_x, "range": 150})
            active_enemies.append({"type": "koopa", "alive": True, "x": spawn_x + 150, "y": 365, "w": 32, "h": 35, "vx": -3, "start_x": spawn_x + 150, "range": 200, "is_shell": False})
            active_coins.append({"x": spawn_x + 80, "y": 260, "alive": True})
            
def initialize_underground_fight_arena():
    global platforms, active_enemies, in_sub_room
    # Build a dedicated physical sub-floor box for the portal underground fight
    for ux in range(0, 1600, 40):
        platforms.append({"x1": ux, "y1": 760, "x2": ux + 40, "y2": 800}) # floor
        platforms.append({"x1": ux, "y1": 480, "x2": ux + 40, "y2": 520}) # roof
    # Spawn the heavy underground guardian fight bosses inside the pipe room
    active_enemies.append({"type": "ghost_king", "alive": True, "x": 400, "y": 560, "w": 60, "h": 60, "vx": 2, "start_x": 400, "range": 200, "hp": 4})
    active_enemies.append({"type": "kamek", "alive": True, "x": 800, "y": 680, "w": 32, "h": 38, "vx": -2.5, "start_x": 800, "range": 160, "hp": 3, "spell_timer": 0})
    if current_level >= 6:
        active_enemies.append({"type": "bowser", "alive": True, "x": 1200, "y": 640, "w": 80, "h": 80, "vx": -2, "start_x": 1200, "range": 140, "hp": 5, "jump_timer": 0, "fire_timer": 0})
def initialize_level_state(level_id):
    global player_x, player_y, player_vx, player_vy, camera_offset_x, current_level, is_grounded, plant_timer, star_timer, has_yoshi, iframes, time_left_frames, blind_timer, slow_timer, in_sub_room
    current_level = level_id; player_x = 100; player_y = 340; player_vx = 0; player_vy = 0; camera_offset_x = 0; plant_timer = 0; star_timer = 0; iframes = 0; blind_timer = 0; slow_timer = 0; is_grounded = True; has_yoshi = False; in_sub_room = False  
    time_left_frames = 180 * FPS
    load_level_structural_layout(level_id)
    initialize_underground_fight_arena()

def update_game_physics():
    global player_x, player_y, player_vx, player_vy, is_grounded, star_timer, can_double_jump
    current_speed = WALK_SPEED
    if slow_timer > 0: current_speed = WALK_SPEED * 0.4
    active_speed = current_speed * 1.4 if star_timer > 0 else current_speed
    if keys_pressed["Left"]: player_vx = -active_speed
    elif keys_pressed["Right"]: player_vx = active_speed
    else: player_vx = 0
    if keys_pressed["Up"]:
        if is_grounded:
            player_vy = JUMP_FORCE; is_grounded = False
            if has_yoshi: can_double_jump = True  
            keys_pressed["Up"] = False            
        elif has_yoshi and can_double_jump:       
            player_vy = JUMP_FORCE * 0.95; can_double_jump = False; keys_pressed["Up"] = False
    player_vy += GRAVITY; player_x += player_vx; player_y += player_vy

def handle_environment_collisions():
    global player_x, player_y, player_vy, is_grounded, exit_x_coords, exit_y_coords, in_sub_room
    player_w, player_h = 30, 30  
    p_x2, p_y2 = player_x + player_w, player_y + player_h
    is_grounded = False
    # Generous Proximity Radius Box Trigger for Portals 1, 2, and 3
    for block in platforms:
        if block.get("pipe_sys") == "A" and abs(player_x - block["x1"]) < 45 and abs(player_y - block["y1"]) < 50:
            if keys_pressed.get("Down"):
                player_x = 200; player_y = 600; in_sub_room = True
                messagebox.showinfo("PORTAL WARP", "Entering the high-density Underground Fight Sub-Room arena!")
                keys_pressed["Down"] = False; return
        if block.get("pipe_sys") == "X" and in_sub_room and abs(player_x - block["x1"]) < 45 and abs(player_y - block["y1"]) < 50:
            if keys_pressed.get("Up") or keys_pressed.get("Down"):
                player_x = block["x1"]; player_y = 300; in_sub_room = False
                messagebox.showinfo("PORTAL WARP", "Cleared sub-room! Warpping back to upper main overworld channel.")
                return
        if p_x2 > block["x1"] and player_x < block["x2"] and p_y2 > block["y1"] and player_y < block["y2"]:
            overlap_x = min(p_x2 - block["x1"], block["x2"] - player_x)
            overlap_y = min(p_y2 - block["y1"], block["y2"] - player_y)
            if player_vy >= 0 and (p_y2 - player_vy) <= block["y1"] + 10:
                player_y = block["y1"] - player_h; player_vy = 0; is_grounded = True
                return  
            if overlap_y < overlap_x:
                if player_vy < 0: player_y = block["y2"]; player_vy = 0
            else:
                if player_vx > 0: player_x = block["x1"] - player_w
                elif player_vx < 0: player_x = block["x2"]
def count_remaining_targets():
    return sum(1 for e in active_enemies if e["alive"] and e["type"] in ["ghost_king", "kamek", "bowser"])

def take_damage_buffer_resolution(hazard_string):
    global has_yoshi, iframes
    if star_timer > 0 or iframes > 0: return  
    if has_yoshi:
        has_yoshi = False; iframes = int(FPS * 1.5) 
        messagebox.showwarning("YOSHI ESCAPED", "Yoshi saved you but ran away back to the plains!")
    else: trigger_player_death_reset(reason_string=hazard_string)

def trigger_player_death_reset(reason_string):
    keys_pressed["Left"] = False; keys_pressed["Right"] = False; keys_pressed["Up"] = False; keys_pressed["Down"] = False
    messagebox.showwarning("DEATH", reason_string + "\n\nRestarting stage layout channel...")
    initialize_level_state(current_level)

def update_enemy_behavior_and_combat():
    global player_x, player_y, player_vy, plant_timer, star_timer, iframes, blind_timer, slow_timer
    p_w, p_h = 30, 30; plant_timer = (plant_timer + 1) % 180  
    if star_timer > 0: star_timer -= 1  
    if iframes > 0: iframes -= 1
    if blind_timer > 0: blind_timer -= 1
    if slow_timer > 0: slow_timer -= 1
    for enemy in active_enemies:
        if not enemy["alive"]: continue
        if enemy["type"] == "spikes":
            if (player_x + p_w > enemy["x"] and player_x < enemy["x"] + enemy["w"] and player_y + p_h > enemy["y"] and player_y < enemy["y"] + enemy["h"]):
                take_damage_buffer_resolution("Ouch! Pierced by bedrock ground spikes!")
                return
            continue
        if enemy["type"] == "plant":
            if plant_timer < 45: enemy["current_y"] -= 1.5
            elif plant_timer >= 90 and plant_timer < 135: enemy["current_y"] += 1.5
            current_enemy_y = enemy["current_y"]
        else: current_enemy_y = enemy["y"]
        if enemy["type"] in ["goomba", "minion", "ghost_king"]:
            enemy["x"] += enemy["vx"]
            if abs(enemy["x"] - enemy["start_x"]) >= enemy["range"]: enemy["vx"] *= -1
        elif enemy["type"] == "koopa":
            enemy["x"] += enemy["vx"]
            if abs(enemy["x"] - enemy["start_x"]) >= enemy["range"]: enemy["vx"] *= -1
        elif enemy["type"] == "kamek":  
            enemy["x"] += enemy["vx"]
            if abs(enemy["x"] - enemy["start_x"]) >= enemy["range"]: enemy["vx"] *= -1
            enemy["spell_timer"] += 1
            if enemy["spell_timer"] % 90 == 0:  
                spell_choice = random.choice(["gravity", "blind", "slow"])
                active_fireballs.append({"type": spell_choice, "x": enemy["x"] - 10, "y": current_enemy_y + 10, "vx": -5 if enemy["vx"] < 0 else 5, "w": 18, "h": 18})
        elif enemy["type"] == "bowser":
            enemy["x"] += enemy["vx"]
            if abs(enemy["x"] - enemy["start_x"]) >= enemy["range"]: enemy["vx"] *= -1
            enemy["jump_timer"] += 1
            current_enemy_y = enemy["y"] - 60 if enemy["jump_timer"] % 100 == 0 else enemy["y"]
            enemy["fire_timer"] += 1
            if enemy["fire_timer"] % 90 == 0:  
                active_fireballs.append({"type": "fire", "x": enemy["x"] - 10, "y": current_enemy_y + 30, "vx": -6, "w": 20, "h": 20})
        e_x1, e_y1 = enemy["x"], current_enemy_y; e_x2, e_y2 = e_x1 + enemy["w"], e_y1 + enemy["h"]
        if (player_x + p_w > e_x1 and player_x < e_x2 and player_y + p_h > e_y1 and player_y < e_y2):
            if star_timer > 0:
                enemy["alive"] = False if enemy["type"] not in ["ghost_king", "kamek", "bowser"] else True
                if enemy["type"] in ["ghost_king", "kamek", "bowser"]:
                    enemy["hp"] -= 1; player_vy = -8  
                    if enemy["hp"] <= 0: enemy["alive"] = False
                continue
            if player_vy > 0 and (player_y + p_h - player_vy) <= e_y1 + 15:
                player_vy = -11 
                if enemy["type"] in ["goomba", "minion"]: enemy["alive"] = False
                elif enemy["type"] == "koopa":
                    if not enemy["is_shell"]: enemy["is_shell"] = True; enemy["vx"] *= 2.5; enemy["w"], enemy["h"] = 30, 24 
                    else: enemy["alive"] = False
                elif enemy["type"] in ["ghost_king", "kamek", "bowser"]:
                    enemy["hp"] -= 1
                    if enemy["hp"] <= 0: enemy["alive"] = False
                    else: player_vy = -14 
            else:
                if enemy["type"] == "plant": take_damage_buffer_resolution("Viciously eaten by a Carnivorous Plant!")
                elif enemy["type"] == "goomba": take_damage_buffer_resolution("Bitten from the side by an Goomba!")
                elif enemy["type"] == "koopa": take_damage_buffer_resolution("Slammed into a shelled Koopa Troopa!")
                elif enemy["type"] == "minion": take_damage_buffer_resolution("Chilled out by an eerie Ghost Minion!")
                elif enemy["type"] == "kamek": take_damage_buffer_resolution("Zapped by Kamek's magic staff trike!")
                elif enemy["type"] == "ghost_king": take_damage_buffer_resolution("Crushed by floating Ghost King boss!")
                elif enemy["type"] == "bowser": take_damage_buffer_resolution("Incinerated and smashed by Bowser!")
                return

def process_item_collection():
    global collected_coins, star_timer, has_yoshi, time_left_frames, player_y, player_vy, blind_timer, slow_timer
    p_x1, p_y1 = player_x, player_y; p_x2, p_y2 = player_x + 30, player_y + 30
    if time_left_frames > 0: time_left_frames -= 1
    else:
        time_left_frames = 180 * FPS
        trigger_player_death_reset("Time-Attack Speedrun Clock hit zero!"); return
    for coin in active_coins:
        if coin["alive"] and p_x2 > coin["x"] and p_x1 < coin["x"] + 16 and p_y2 > coin["y"] and p_y1 < coin["y"] + 16:
            coin["alive"] = False; collected_coins += 1
    for star in active_stars:
        if star["alive"] and p_x2 > star["x"] and p_x1 < star["x"] + star["w"] and p_y2 > star["y"] and p_y1 < star["y"] + star["h"]:
            star["alive"] = False; star_timer = FPS * 7  
    for yoshi in active_yoshis:
        if yoshi["alive"] and p_x2 > yoshi["x"] and p_x1 < yoshi["x"] + yoshi["w"] and p_y2 > yoshi["y"] and p_y1 < yoshi["y"] + yoshi["h"]:
            yoshi["alive"] = False; has_yoshi = True
    for fb in active_fireballs[:]:
        fb["x"] += fb["vx"]  
        if p_x2 > fb["x"] and p_x1 < fb["x"] + fb["w"] and p_y2 > fb["y"] and p_y1 < fb["y"] + fb["h"]:
            f_type = fb.get("type", "fire"); active_fireballs.remove(fb)
            if star_timer > 0: continue
            if f_type == "gravity": player_vy = -22 
            elif f_type == "blind": blind_timer = FPS * 2 
            elif f_type == "slow": slow_timer = FPS * 3  
            else: take_damage_buffer_resolution("Blasted by a projectile!")

def update_camera_tracking():
    global camera_offset_x
    player_screen_x = player_x - camera_offset_x
    if player_screen_x > 450: camera_offset_x += (player_screen_x - 450)
    elif player_screen_x < 250: camera_offset_x += (player_screen_x - 250)
    if camera_offset_x < 0: camera_offset_x = 0

def evaluate_victory_warp_conditions():
    global current_level, player_x, time_left_frames
    if player_x >= EXIT_GATE_X:
        if current_level < 8:  
            messagebox.showinfo("VICTORY", "Stage Cleared! Moving to next arena layout...")
            initialize_level_state(current_level + 1)
        else:
            messagebox.showinfo("GRAND CHAMPION", f"AMAZING! Campaign Clear!\n\nFinal Score Vault: {collected_coins} 🪙")
            root.destroy(); exit()

def handle_abyssal_death_drops():
    if player_y > 820: trigger_player_death_reset("You slipped into the subterranean toxic abyss floor!")

def draw_realistic_player(px, py, is_starman):
    cap_c = "#EF4444" if not is_starman else "#F59E0B"; shirt_c = "#EF4444" if not is_starman else "#10B981"
    overall_c = "#2563EB" if not is_starman else "#8B5CF6"; skin_c = "#FDBA74"
    game_canvas.create_rectangle(px+6, py, px+26, py+6, fill=cap_c, outline="")
    game_canvas.create_rectangle(px+4, py+6, px+24, py+12, fill=skin_c, outline="")
    game_canvas.create_rectangle(px+20, py+8, px+26, py+11, fill="#78350F", outline="") 
    game_canvas.create_rectangle(px+14, py+7, px+17, py+10, fill="#FFFFFF", outline="") 
    game_canvas.create_rectangle(px+4, py+12, px+26, py+26, fill=overall_c, outline="")
    game_canvas.create_rectangle(px+2, py+14, px+6, py+22, fill=shirt_c, outline="")   
    game_canvas.create_rectangle(px+24, py+14, px+28, py+22, fill=shirt_c, outline="") 
    game_canvas.create_rectangle(px+8, py+15, px+11, py+18, fill="#FBBF24", outline="")  
    game_canvas.create_rectangle(px+19, py+15, px+22, py+18, fill="#FBBF24", outline="") 
    game_canvas.create_rectangle(px+3, py+26, px+13, py+30, fill="#78350F", outline="")
    game_canvas.create_rectangle(px+17, py+26, px+27, py+30, fill="#78350F", outline="")
def draw_realistic_kamek(kx, ky):
    game_canvas.create_polygon(kx+16, ky, kx+4, ky+15, kx+28, ky+15, fill="#1D4ED8", outline="")
    game_canvas.create_rectangle(kx+2, ky+14, kx+30, ky+17, fill="#60A5FA", outline="") 
    game_canvas.create_rectangle(kx+8, ky+17, kx+24, ky+24, fill="#FDBA74", outline="")
    game_canvas.create_oval(kx+10, ky+18, kx+16, ky+23, outline="#FFFFFF", width=2)   
    game_canvas.create_oval(kx+17, ky+18, kx+23, ky+23, outline="#FFFFFF", width=2)   
    game_canvas.create_rectangle(kx+6, ky+24, kx+26, ky+29, fill="#F8FAFC", outline="") 
    game_canvas.create_rectangle(kx+4, ky+29, kx+28, ky+38, fill="#1E40AF", outline="")

def draw_realistic_bowser(bx, by):
    game_canvas.create_oval(bx+4, by+10, bx+55, by+70, fill="#15803D", outline="#166534", width=3)
    for sx, sy in [(12,25), (25,20), (38,28), (20,45), (34,50), (46,40)]: 
        game_canvas.create_polygon(bx+sx, by+sy, bx+sx+6, by+sy-10, bx+sx+12, by+sy, fill="#F1F5F9", outline="#CBD5E1")
    game_canvas.create_rectangle(bx+45, by, bx+75, by+30, fill="#EAB308", outline="")
    game_canvas.create_rectangle(bx+65, by+6, bx+72, by+12, fill="#EF4444", outline="") 
    game_canvas.create_rectangle(bx+48, by+22, bx+78, by+34, fill="#F59E0B", outline="") 
    game_canvas.create_polygon(bx+55, by+32, bx+59, by+38, bx+63, by+32, fill="#FFFFFF")
    game_canvas.create_polygon(bx+67, by+32, bx+71, by+38, bx+75, by+32, fill="#FFFFFF")
    game_canvas.create_rectangle(bx+40, by+34, bx+68, by+74, fill="#FEF08A", outline="")
    game_canvas.create_rectangle(bx+35, by+44, bx+43, by+49, fill="#1E293B", outline="") 
    game_canvas.create_rectangle(bx+65, by+44, bx+73, by+49, fill="#1E293B", outline="") 

def draw_realistic_plant(px, py, pw, ph):
    game_canvas.create_rectangle(px, py + ph - 12, px + pw, py + ph, fill="#15803D", outline="#166534", width=2)
    game_canvas.create_oval(px + 2, py, px + pw - 2, py + ph - 10, fill="#DC2626", outline="#991B1B", width=2)
    game_canvas.create_oval(px + 6, py + 4, px + 12, py + 10, fill="#FFFFFF", outline="") 
    game_canvas.create_oval(px + 18, py + 14, px + 24, py + 20, fill="#FFFFFF", outline="") 
    game_canvas.create_rectangle(px + 4, py + 14, px + pw - 4, py + ph - 10, fill="#FFFFFF", outline="")
    game_canvas.create_polygon(px + 8, py + 14, px + 12, py + 10, px + 16, py + 14, fill="#0F172A") 
    game_canvas.create_polygon(px + 14, py + 18, px + 18, py + 22, px + 22, py + 18, fill="#0F172A") 

def run_safe_heartbeat_loop():
    try:
        game_heartbeat()
    except Exception:
        err_msg = traceback.format_exc()
        messagebox.showerror("ENGINE FAULT CAPTURED", "A traceback occurred:\n\n" + str(err_msg))
# Pad line 53
# Pad line 54
# Pad line 55
# Pad line 56
# Pad line 57
# Pad line 58
# Pad line 59
# Pad line 60
# Pad line 61
# Pad line 62
# Pad line 63
# Pad line 64
# Pad line 65
# Pad line 66
# Pad line 67
# Pad line 68
# Pad line 69
# Pad line 70
# Pad line 71
# Pad line 72
# Pad line 73
# Pad line 74
# Pad line 75
def game_heartbeat():
    update_game_physics(); handle_environment_collisions(); update_enemy_behavior_and_combat()
    process_item_collection(); update_camera_tracking(); evaluate_victory_warp_conditions(); handle_abyssal_death_drops()
    theme = LEVEL_THEMES.get(current_level, LEVEL_THEMES)
    current_bg = "#0F172A" if in_sub_room else theme["bg"]
    current_block = "#1E293B" if in_sub_room else theme["block"]
    current_border = "#475569" if in_sub_room else theme["border"]
    game_canvas.delete("all"); game_canvas.create_rectangle(0, 0, 800, 450, fill=current_bg, outline="")
    # Render tracking matrices based on portal room layers
    for block in platforms:
        screen_x1 = block["x1"] - (camera_offset_x if not in_sub_room else 0)
        screen_x2 = block["x2"] - (camera_offset_x if not in_sub_room else 0)
        if in_sub_room and (block["y1"] < 450 or block["y1"] > 850): continue
        if not in_sub_room and block["y1"] > 450: continue
        actual_y1 = block["y1"] - (300 if in_sub_room else 0)
        actual_y2 = block["y2"] - (300 if in_sub_room else 0)
        if screen_x2 >= 0 and screen_x1 <= 800:
            if block.get("pipe_sys"): 
                game_canvas.create_rectangle(screen_x1, actual_y1 + 12, screen_x2, actual_y2, fill=theme["pipe_fill"], outline=current_border, width=3)
                game_canvas.create_rectangle(screen_x1 - 4, actual_y1, screen_x2 + 4, actual_y1 + 12, fill=theme["pipe_rim"], outline=current_border, width=2)
            else:
                game_canvas.create_rectangle(screen_x1, actual_y1, screen_x2, actual_y2, fill=current_block, outline=current_border, width=2)
    for star in active_stars:
        if star["alive"] and not in_sub_room:
            sx = star["x"] - camera_offset_x
            game_canvas.create_polygon(sx + 10, star["y"], sx + 13, star["y"] + 7, sx + 20, star["y"] + 7, sx + 15, star["y"] + 12, sx + 17, star["y"] + 20, sx + 10, star["y"] + 15, sx + 3, star["y"] + 20, sx + 5, star["y"] + 12, sx, star["y"] + 7, sx + 7, star["y"] + 7, fill="#EAB308", outline="")
    for yoshi in active_yoshis:
        if yoshi["alive"] and not in_sub_room:
            yx = yoshi["x"] - camera_offset_x
            game_canvas.create_oval(yx, yoshi["y"]+5, yx+26, yoshi["y"]+26, fill="#22C55E", outline="") 
            game_canvas.create_oval(yx+12, yoshi["y"], yx+28, yoshi["y"]+16, fill="#22C55E", outline="") 
            game_canvas.create_text(yx + 15, yoshi["y"] + 11, text="🦖", font=("Arial", 10))
    for fb in active_fireballs[:]:  
        screen_x = fb["x"] - (camera_offset_x if not in_sub_room else 0)
        actual_fb_y = fb["y"] - (300 if in_sub_room else 0)
        game_canvas.create_oval(screen_x, actual_fb_y, screen_x + fb["w"], actual_fb_y + fb["h"], fill="#EF4444", outline="#FFFFFF", width=1)
    for coin in active_coins:
        if coin["alive"] and not in_sub_room:
            screen_x = coin["x"] - camera_offset_x
            game_canvas.create_oval(screen_x, coin["y"], screen_x + 16, coin["y"] + 16, fill="#EAB308", outline="#CA8A04", width=2)
    for enemy in active_enemies:
        if not enemy["alive"]: continue
        if in_sub_room and enemy["y"] < 450: continue
        if not in_sub_room and enemy["y"] > 450: continue
        screen_x1 = enemy["x"] - (camera_offset_x if not in_sub_room else 0); screen_x2 = screen_x1 + enemy["w"]
        current_y = (enemy["current_y"] if enemy["type"] == "plant" else enemy["y"]) - (300 if in_sub_room else 0)
        if enemy["type"] == "goomba": 
            game_canvas.create_oval(screen_x1, current_y, screen_x2, current_y + enemy["h"], fill="#78350F", outline="#9A3412")
        elif enemy["type"] == "plant": draw_realistic_plant(screen_x1, current_y, enemy["w"], enemy["h"])
        elif enemy["type"] == "koopa": 
            game_canvas.create_rectangle(screen_x1, current_y, screen_x2, current_y + enemy["h"], fill="#22C55E", outline="#166534", width=2)
        elif enemy["type"] == "kamek": draw_realistic_kamek(screen_x1, current_y)
        elif enemy["type"] == "ghost_king": game_canvas.create_oval(screen_x1, current_y, screen_x2, current_y + enemy["h"], fill="#F1F5F9", outline="#CBD5E1", width=3)
        elif enemy["type"] == "bowser": draw_realistic_bowser(screen_x1, current_y)
    gate_screen_x = EXIT_GATE_X - camera_offset_x
    if gate_screen_x >= -50 and gate_screen_x <= 850 and not in_sub_room:
        game_canvas.create_rectangle(gate_screen_x, 120, gate_screen_x + 15, 410, fill="#10B981", outline="#475569")
    player_screen_x = player_x - (camera_offset_x if not in_sub_room else 0)
    actual_p_y = player_y - (300 if in_sub_room else 0)
    draw_realistic_player(player_screen_x, actual_p_y, star_timer > 0)
    if blind_timer > 0:
        game_canvas.create_rectangle(0, 45, 800, 450, fill="#020617", outline="")
    game_canvas.create_rectangle(0, 0, 800, 45, fill="#1E293B", outline="")
    level_title_text = "UNDERGROUND FIGHT VAULT" if in_sub_room else theme['name']
    game_canvas.create_text(150, 22, text="STAGE " + str(current_level) + ": " + str(level_title_text.upper()), font=("Impact", 12), fill="#F8FAFC")
    game_canvas.create_text(380, 22, text="COINS: " + str(collected_coins) + " 🪙", font=("Arial", 11, "bold"), fill="#F59E0B")
    game_canvas.create_text(520, 22, text="TIME: " + str(time_left_frames // 60) + "s ⏱️", font=("Arial", 11, "bold"), fill="#F43F5E") 
    root.after(FRAME_DELAY, run_safe_heartbeat_loop)

game_canvas = Canvas(root, highlightthickness=0, bg="#0F172A")
game_canvas.pack(fill=BOTH, expand=True)
root.after(50, lambda: initialize_level_state(1))
root.after(150, run_safe_heartbeat_loop)
root.mainloop()
