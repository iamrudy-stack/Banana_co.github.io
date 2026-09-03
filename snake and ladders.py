import tkinter as tk
import random
import time
import math
from tkinter import simpledialog, messagebox

BOARD_SIZE = 10
TILE_SIZE = 60
WIDTH = BOARD_SIZE * TILE_SIZE
HEIGHT = BOARD_SIZE * TILE_SIZE

class SnakesAndLadders:
    def __init__(self, root):
        self.root = root
        self.root.title("Snakes & Ladders - Trivia Edition")

        self.root.withdraw()
        p1 = simpledialog.askstring("Player 1", "Name (Red):", parent=root)
        p2 = simpledialog.askstring("Player 2", "Name (Blue):", parent=root)
        self.player_names = [p1 if p1 else "Player 1", p2 if p2 else "Player 2"]
        self.root.deiconify()

        self.player_positions = [1, 1]
        self.current_turn = 0           
        self.player_colors = ["#FF4136", "#0074D9"] 
        self.game_over = False
        self.extra_turn_granted = False
        self.player_miss_turn = [False, False]
        self.is_moving_animation = False

        self.just_teleported = False  # 🌀 ADD THIS LINE RIGHT HERE
        
        self.player_shield_active = [False, False]
        self.player_barricade_active = [False, False]
        self.last_rolled_value = 1
        
        self.stats_ladders = [0, 0]
        self.stats_snakes = [0, 0]
        self.stats_bumps = [0, 0]
        
        all_sp = random.sample(range(2, 100), 10)
        self.chance_tiles = set(all_sp[:5]) 
        self.trivia_tiles = set(all_sp[5:]) 
        
        self.trivia_pool = [
            {"q": "What is 5 + 7?", "options": "A) 11  B) 12  C) 13", "ans": "B"},
            {"q": "Which is the Red Planet?", "options": "A) Venus  B) Mars  C) Jupiter", "ans": "B"},
            {"q": "How many colors in a rainbow?", "options": "A) 6  B) 7  C) 8", "ans": "B"},
            {"q": "What is the capital of France?", "options": "A) London  B) Berlin  C) Paris", "ans": "C"},
            {"q": "Which animal is King of Jungle?", "options": "A) Elephant  B) Lion  C) Tiger", "ans": "B"},
            {"q": "What is the opposite of 'Hot'?", "options": "A) Cold  B) Warm  C) Wet", "ans": "A"},
            {"q": "How many days in a regular year?", "options": "A) 350  B) 365  C) 366", "ans": "B"}
        ]


        self.chance_deck = [
            {"text": "🚀 Secret Rocket Boost!\nMove forward 3 spaces.", "effect": "forward_3"},
            {"text": "🍌 Oh no, a hidden banana skin!\nMove backward 2 spaces.", "effect": "backward_2"},
            {"text": "⚡ Hidden Lucky Surge!\nTake another bonus turn!", "effect": "extra"},
            {"text": "💤 Hidden quicksand spot.\nMiss your next turn!", "effect": "miss"},
            {"text": "🔮 Mystery Warp Portal Open!\nSwap places with your opponent!", "effect": "swap"},
            {"text": "🛡️ Ludo Energy Shield Activated!\nYou are protected from hazards until you move!", "effect": "shield"},
            {"text": "🎭 Doppelganger Mimic!\nCopy your last roll distance and move forward again!", "effect": "mimic"},
            {"text": "🌪️ Wild Tornado Storm!\nBoth players get spun backwards by 1-3 spaces!", "effect": "tornado"},
            {"text": "🧱 Roadblock Barricade Dropped!\nYour opponent's next roll distance will be halved!", "effect": "barricade"},
            {"text": "🎰 Double or Nothing Gamble!\nHEADS doubles your score tile! TAILS resets you to 1!", "effect": "gamble"}
        ]
        
        self.ladders = {2: {"end": 37, "color": "#2ECC40"}, 4: {"end": 14, "color": "#FFDC00"}, 9: {"end": 31, "color": "#FF851B"}, 21: {"end": 42, "color": "#B10DC9"}, 28: {"end": 84, "color": "#FFDC00"}, 36: {"end": 44, "color": "#FF851B"}, 51: {"end": 67, "color": "#2ECC40"}, 71: {"end": 91, "color": "#B10DC9"}}
        self.snakes = {16: {"end": 6, "color": "#FF4136"}, 47: {"end": 26, "color": "#01FF70"}, 49: {"end": 11, "color": "#7FDBFF"}, 56: {"end": 53, "color": "#AAAAAA"}, 62: {"end": 19, "color": "#39CCCC"}, 64: {"end": 60, "color": "#001f3f"}, 87: {"end": 24, "color": "#3D9970"}, 93: {"end": 73, "color": "#F012BE"}, 95: {"end": 75, "color": "#FF4136"}, 98: {"end": 78, "color": "#FF851B"}}

        self.portals = {
            12: {"end": 45, "color": "#B10DC9"}, 45: {"end": 12, "color": "#B10DC9"},  # Purple Pair
            34: {"end": 68, "color": "#0074D9"}, 68: {"end": 34, "color": "#0074D9"},  # Blue Pair
            58: {"end": 83, "color": "#2ECC40"}, 83: {"end": 58, "color": "#2ECC40"}   # Green Pair
        }
        
        self.control_panel = tk.Frame(root, width=220, height=HEIGHT, bg="#f8f9fa", bd=1, relief=tk.SOLID)
        self.control_panel.pack(side=tk.LEFT, fill=tk.Y)

        self.turn_label = tk.Label(self.control_panel, text=f"{self.player_names[0]}'s Turn", font=("Arial", 12, "bold"), fg=self.player_colors[0], bg="#f8f9fa")
        self.turn_label.pack(pady=15)

        self.dice_button = tk.Button(self.control_panel, text="Roll Dice 🎲", font=("Arial", 13, "bold"), command=self.start_dice_animation, bg="#2ECC40", fg="white")
        self.dice_button.pack(pady=5)

        self.dice_label = tk.Label(self.control_panel, text="Result: -", font=("Arial", 14), bg="#f8f9fa")
        self.dice_label.pack(pady=5)

        stats_frame = tk.LabelFrame(self.control_panel, text=" Live Stats Tracker 📊 ", font=("Arial", 10, "bold"), bg="white")
        stats_frame.pack(pady=15, fill=tk.X, padx=10)

        self.stats_label1 = tk.Label(stats_frame, text="", font=("Courier New", 9, "bold"), fg="#FF4136", bg="white", justify=tk.LEFT)
        self.stats_label1.pack(anchor=tk.W, pady=5, padx=5)
        self.stats_label2 = tk.Label(stats_frame, text="", font=("Courier New", 9, "bold"), fg="#0074D9", bg="white", justify=tk.LEFT)
        self.stats_label2.pack(anchor=tk.W, pady=5, padx=5)

        self.reset_button = tk.Button(self.control_panel, text="Reset Game 🔄", font=("Arial", 11), command=self.reset_game, bg="#FF4136", fg="white")
        self.reset_button.pack(pady=15)

        self.canvas = tk.Canvas(root, width=WIDTH, height=HEIGHT, bg="white")
        self.canvas.pack(side=tk.RIGHT)

        # Token Coin Avatars with Safe First-Letter Initial Truncation
        self.p1_token = self.canvas.create_oval(0, 0, 24, 26, fill="#FF4136", outline="white", width=2)
        p1_init = self.player_names[0][0].upper()
        self.p1_text = self.canvas.create_text(0, 0, text=p1_init, font=("Arial", 11, "bold"), fill="white")
        
        self.p2_token = self.canvas.create_oval(0, 0, 24, 26, fill="#0074D9", outline="white", width=2)
        p2_init = self.player_names[1][0].upper()
        self.p2_text = self.canvas.create_text(0, 0, text=p2_init, font=("Arial", 11, "bold"), fill="white")

        self.draw_board()
        self.draw_snakes_ladders()
        self.update_player_tokens()
        self.refresh_stats_panel()

    def get_tile_coordinates(self, tile_num):
        """Converts a tile number (1-100) to precise (X, Y) pixel coordinates on screen."""
        tile_num = max(1, min(100, tile_num))
        row = (tile_num - 1) // BOARD_SIZE
        col = (tile_num - 1) % BOARD_SIZE
        if row % 2 == 1:
            col = (BOARD_SIZE - 1) - col
        x = col * TILE_SIZE + (TILE_SIZE // 2)
        y = HEIGHT - (row * TILE_SIZE + (TILE_SIZE // 2))
        return x, y

    def draw_board(self):
        """Draws alternating sky blue checker blocks smoothly across the grid maps."""
        for tile in range(1, 101):
            x, y = self.get_tile_coordinates(tile)
            x1, y1 = x - TILE_SIZE//2, y - TILE_SIZE//2
            x2, y2 = x + TILE_SIZE//2, y + TILE_SIZE//2
            row = (tile - 1) // 10
            col = (tile - 1) % 10
            color = "#EBF7FA" if (row + col) % 2 == 0 else "#FFFFFF"
            self.canvas.create_rectangle(x1, y1, x2, y2, fill=color, outline="#DDDDDD")

            # 🌀 DRAW BIG COLORED WORMHOLES HERE
            if tile in self.portals:
                p_color = self.portals[tile]["color"]
                # Outer glowing ring (Radius 18)
                self.canvas.create_oval(x-18, y-18, x+18, y+18, fill="", outline=p_color, width=3, dash=(4, 2))
                # Inner swirling core (Radius 12)
                self.canvas.create_oval(x-12, y-12, x+12, y+12, fill=p_color, outline="white", width=1.5)
                # Center vortex black hole (Radius 4)
                self.canvas.create_oval(x-4, y-4, x+4, y+4, fill="#111111", outline="")
            
            self.canvas.create_text(x1 + 15, y2 - 15, text=str(tile), font=("Arial", 10), fill="#777777")

    def draw_snakes_ladders(self):
        """Draws explicitly curved ladders and organic slithering colored snakes on the canvas."""
        for start, info in self.ladders.items():
            x1, y1 = self.get_tile_coordinates(start)
            x2, y2 = self.get_tile_coordinates(info["end"])
            color = info["color"]
            mx, my = (x1 + x2) / 2, (y1 + y2) / 2
            angle = math.atan2(y2 - y1, x2 - x1)
            cx, cy = mx + 30 * math.sin(angle), my - 30 * math.cos(angle)
            steps = max(10, int(math.hypot(x2 - x1, y2 - y1) / 15))
            left_rail, right_rail = [], []
            tangent = angle
            for i in range(steps + 1):
                t = i / steps
                rx = (1-t)**2 * x1 + 2*(1-t)*t * cx + t**2 * x2
                ry = (1-t)**2 * y1 + 2*(1-t)*t * cy + t**2 * y2
                if i < steps:
                    tangent = math.atan2(2*(1-(i+1)/steps)*(cy-y1)+2*((i+1)/steps)*(y2-cy), 2*(1-(i+1)/steps)*(cx-x1)+2*((i+1)/steps)*(x2-cx))
                ox, oy = 10 * math.sin(tangent), 10 * math.cos(tangent)
                left_rail.extend([rx - ox, ry + oy])
                right_rail.extend([rx + ox, ry - oy])
            self.canvas.create_line(left_rail, smooth=True, fill=color, width=4)
            self.canvas.create_line(right_rail, smooth=True, fill=color, width=4)
            for i in range(1, steps):
                self.canvas.create_line(left_rail[i*2], left_rail[i*2+1], right_rail[i*2], right_rail[i*2+1], fill=color, width=3)

        for head, info in self.snakes.items():
            hx, hy = self.get_tile_coordinates(head)
            tx, ty = self.get_tile_coordinates(info["end"])
            color = info["color"]
            points = []
            angle = math.atan2(ty - hy, tx - hx)
            for i in range(25):
                t = i / 24
                wave = 18 * math.sin(t * math.pi * 3.5) * (1 - t * 0.3)
                # 🟢 THE FIX: Change points.extend[...] to points.extend(...)
                points.extend([hx + t * (tx - hx) + wave * (-math.sin(angle)), hy + t * (ty - hy) + wave * math.cos(angle)])
            self.canvas.create_line(points, smooth=True, fill=color, width=7, capstyle=tk.ROUND)
            self.canvas.create_line(points, smooth=True, fill="#FFF8DC", width=2, capstyle=tk.ROUND)
            self.canvas.create_oval(hx-7, hy-7, hx+7, hy+7, fill=color, outline="")
            ex1, ey1 = hx + 4 * math.sin(angle + 0.4), hy + 4 * math.cos(angle + 0.4)
            ex2, ey2 = hx + 4 * math.sin(angle - 0.4), hy + 4 * math.cos(angle - 0.4)
            self.canvas.create_oval(ex1-2, ey1-2, ex1+2, ey1+2, fill="white", outline="")
            self.canvas.create_oval(ex2-2, ey2-2, ex2+2, ey2+2, fill="white", outline="")
            self.canvas.create_oval(ex1-1, ey1-1, ex1+1, ey1+1, fill="black", outline="")
            self.canvas.create_oval(ex2-1, ey2-1, ex2+1, ey2+1, fill="black", outline="")

    def pop_floating_text(self, tile, message, color):
        """Creates text directly over the tile that floats up and fades out."""
        x, y = self.get_tile_coordinates(tile)
        text_id = self.canvas.create_text(x, y - 15, text=message, font=("Arial", 11, "bold"), fill=color)
        bg_id = self.canvas.create_rectangle(self.canvas.bbox(text_id), fill="white", outline=color, width=1)
        self.canvas.tag_raise(text_id)
        
        def animate_fade(ticks_left):
            if ticks_left > 0:
                self.canvas.move(text_id, 0, -2)
                self.canvas.move(bg_id, 0, -2)
                self.root.after(40, lambda: animate_fade(ticks_left - 1))
            else:
                self.canvas.delete(text_id)
                self.canvas.delete(bg_id)
                
        # 🟢 THE FIX: Ensure this line has EXACTLY 8 spaces out front!
        animate_fade(20)


    def update_player_tokens(self):
        """Moves the visual player tokens onto their exact updated positions."""
        x1, y1 = self.get_tile_coordinates(self.player_positions[0])
        self.canvas.coords(self.p1_token, x1 - 22, y1 - 11, x1 + 4, y1 + 11)
        self.canvas.coords(self.p1_text, x1 - 9, y1)
        
        x2, y2 = self.get_tile_coordinates(self.player_positions[1])
        self.canvas.coords(self.p2_token, x2 - 4, y2 - 11, x2 + 22, y2 + 11)
        self.canvas.coords(self.p2_text, x2 + 9, y2)

        # 🟢 ADD THESE TWO LINES AT THE VERY BOTTOM OF THIS FUNCTION:
        self.canvas.tag_raise(self.p1_token); self.canvas.tag_raise(self.p1_text)
        self.canvas.tag_raise(self.p2_token); self.canvas.tag_raise(self.p2_text)
    def refresh_stats_panel(self):
        """Formats text block grids nicely for the sidebar readout metrics."""
        n1 = (self.player_names[0][:8] + "..") if len(self.player_names[0]) > 8 else self.player_names[0]
        n2 = (self.player_names[1][:8] + "..") if len(self.player_names[1]) > 8 else self.player_names[1]
        
        self.stats_label1.config(text=f"{n1:9} Pos:{self.player_positions[0]:<3}\n🧗Climb:{self.stats_ladders[0]} 🐍Bite:{self.stats_snakes[0]}\n💥Bump :{self.stats_bumps[0]}")
        self.stats_label2.config(text=f"{n2:9} Pos:{self.player_positions[1]:<3}\n🧗Climb:{self.stats_ladders[1]} 🐍Bite:{self.stats_snakes[1]}\n💥Bump :{self.stats_bumps[1]}")

    def start_dice_animation(self):
        """Locks the button and begins the non-blocking rolling visual cycle."""
        if self.game_over or self.is_moving_animation: return
        self.dice_button.config(state=tk.DISABLED)
        self.animate_dice_shuffle(15)

    def animate_dice_shuffle(self, f_left):
        """Cycles through unicode dice faces randomly to generate motion."""
        faces = ['⚀','⚁','⚂','⚃','⚄','⚅']
        self.dice_label.config(text=f"Rolling... {random.choice(faces)}", font=("Arial", 14, "bold"))
        if f_left > 0: self.root.after(50, lambda: self.animate_dice_shuffle(f_left - 1))
        else: self.resolve_turn()

    def animate_player_steps(self, target_pos, callback):
        """Cycles tokens forward square-by-square to create a sliding walking path."""
        self.is_moving_animation = True
        curr = self.player_positions[self.current_turn]
        
        if curr == target_pos:
            self.is_moving_animation = False
            callback()
            return
            
        step_dir = 1 if curr < target_pos else -1
        self.player_positions[self.current_turn] += step_dir
        self.update_player_tokens()
        self.refresh_stats_panel()
        
        self.root.after(180, lambda: self.animate_player_steps(target_pos, callback))

    def trigger_trivia_question(self, c_pos):
        """Pops up a basic question. Correct moves you forward, wrong shifts you back!"""
        question_data = random.choice(self.trivia_pool)
        prompt_text = f"TRIVIA CHALLENGE! 🧠\n\n{question_data['q']}\n\n{question_data['options']}\n\nType A, B, or C:"
        
        user_ans = simpledialog.askstring("Trivia Question", prompt_text, parent=self.root)
        
        if user_ans and user_ans.strip().upper() == question_data['ans']:
            messagebox.showinfo("CORRECT! 🎉", "Great job! Move forward 3 spaces as a reward!")
            self.pop_floating_text(c_pos, "🧠 Correct +3!", "#2ECC40")
            self.animate_player_steps(min(100, c_pos + 3), self.post_movement_checks)
        else:
            correct_letter = question_data['ans']
            # Check if player has an active shield buffer
            if self.player_shield_active[self.current_turn]:
                self.player_shield_active[self.current_turn] = False # Shield breaks
                messagebox.showinfo("SHIELD BLOCK! 🛡️", f"Incorrect! The answer was {correct_letter}.\nBut your Energy Shield shattered to protect you from the penalty!")
                self.pop_floating_text(c_pos, "🛡️ Shield Deflected!", "#0074D9")
                self.conclude_turn_rotation() # Stay put, no backward penalty!
            else:
                # Regular penalty if no shield is held
                messagebox.showinfo("INCORRECT! ❌", f"Oops! The correct answer was {correct_letter}.\nMove backward 2 spaces as a penalty.")
                self.pop_floating_text(c_pos, "❌ Wrong -2!", "#FF4136")
                self.animate_player_steps(max(1, c_pos - 2), self.post_movement_checks)
 
    def trigger_chance_card(self, c_pos):
        """Draws a random chance card event and executes structural mutations."""
        card = random.choice(self.chance_deck)
        messagebox.showinfo("SURPRISE CARD! ❓", f"{self.player_names[self.current_turn]} hit a Hidden Tile!\n\n{card['text']}")
        opp, eff = 1 - self.current_turn, card["effect"]
        
        if eff == "forward_3":
            self.pop_floating_text(c_pos, "🚀 Boost +3!", "#2ECC40")
            self.animate_player_steps(min(100, c_pos + 3), self.post_movement_checks)
        elif eff == "backward_2":
            self.pop_floating_text(c_pos, "🍌 Slip -2!", "#FF4136")
            self.animate_player_steps(max(1, c_pos - 2), self.post_movement_checks)
        elif eff == "extra":
            self.pop_floating_text(c_pos, "⚡ Extra Roll!", "#FFDC00")
            self.extra_turn_granted = True
            self.conclude_turn_rotation()
        elif eff == "miss":
            self.pop_floating_text(c_pos, "💤 Skips Next!", "#B10DC9")
            self.player_miss_turn[self.current_turn] = True
            self.conclude_turn_rotation()
        elif eff == "swap":
            self.pop_floating_text(c_pos, "🔮 Position Swap!", "#7FDBFF")
            self.player_positions[self.current_turn], self.player_positions[opp] = self.player_positions[opp], self.player_positions[self.current_turn]
            self.update_player_tokens()
            self.post_movement_checks()
        elif eff == "shield":
            self.pop_floating_text(c_pos, "🛡️ Shield Up!", "#0074D9")
            self.player_shield_active[self.current_turn] = True  
            self.conclude_turn_rotation()
        elif eff == "mimic":
            self.pop_floating_text(c_pos, "🎭 Mimic Double!", "#FF851B")
            self.animate_player_steps(min(100, c_pos + self.last_rolled_value), self.post_movement_checks)
        elif eff == "tornado":
            self.pop_floating_text(c_pos, "🌪️ Tornado!", "#AAAAAA")
            self.player_positions[0] = max(1, self.player_positions[0] - random.randint(1, 3))
            self.player_positions[1] = max(1, self.player_positions[1] - random.randint(1, 3))
            self.update_player_tokens()
            self.post_movement_checks()
        elif eff == "barricade":
            self.pop_floating_text(c_pos, "🧱 Roadblock Laid!", "#001f3f")
            self.player_barricade_active[opp] = True  
            self.conclude_turn_rotation()
        elif eff == "gamble":
            if random.choice([True, False]):
                self.pop_floating_text(c_pos, "🎰 Double Score!", "#F012BE")
                self.animate_player_steps(min(99, c_pos * 2), self.post_movement_checks)
            else:
                self.pop_floating_text(c_pos, "🎰 Ruin! Back to 1!", "#111111")
                self.animate_player_steps(1, self.post_movement_checks)



    def resolve_turn(self):
        """Executes the core dice math and starts the walk loop."""
        self.extra_turn_granted = False
        val = random.randint(1, 6)
        
        if self.player_barricade_active[self.current_turn]:
            self.pop_floating_text(self.player_positions[self.current_turn], "🧱 Halved Roll!", "#001f3f")
            val = max(1, val // 2)
            self.player_barricade_active[self.current_turn] = False  
            
        self.last_rolled_value = val  
        faces_dict = {1:'⚀', 2:'⚁', 3:'⚂', 4:'⚃', 5:'⚄', 6:'⚅'}
        self.dice_label.config(text=f"Result: {val} {faces_dict[val]}", font=("Arial", 14, "normal"))
        
        start_pos = self.player_positions[self.current_turn]
        
        if start_pos + val <= 100:
            self.animate_player_steps(start_pos + val, self.post_movement_checks)
        else:
            self.pop_floating_text(start_pos, "Too High! Stay Put.", "#AAAAAA")
            self.conclude_turn_rotation()

    def post_movement_checks(self):
        """Checks for hazard collisions after stepping completes."""
        curr_pos = self.player_positions[self.current_turn]

        # 🌀 FIXED COLORED WORMHOLE CHECK (No more infinite loops!)
        if curr_pos in self.portals:
            if self.just_teleported:
                self.just_teleported = False  # Arrived safely! Turn off flag.
            else:
                destination = self.portals[curr_pos]["end"]
                p_color = self.portals[curr_pos]["color"]
                
                self.just_teleported = True  # Set flag BEFORE moving so exit tile ignores it
                
                messagebox.showinfo("WARP PORTAL! 🌀", f"BZZZT! {self.player_names[self.current_turn]} stepped into a wormhole and teleported to space {destination}!")
                self.pop_floating_text(curr_pos, "🌀 Warp Portal!", p_color)
                self.animate_player_steps(destination, self.post_movement_checks)
                return
        
        if curr_pos in self.ladders:
            time.sleep(0.1)
            self.pop_floating_text(curr_pos, "🧗 Climbing Up!", "#2ECC40")
            self.stats_ladders[self.current_turn] += 1
            self.animate_player_steps(self.ladders[curr_pos]["end"], self.post_movement_checks)
            return
        elif curr_pos in self.snakes:
            if self.player_shield_active[self.current_turn]:
                self.pop_floating_text(curr_pos, "🛡️ Shield Deflected!", "#0074D9")
            else:
                time.sleep(0.1)
                self.pop_floating_text(curr_pos, "🐍 Snake Bite!", "#FF4136")
                self.stats_snakes[self.current_turn] += 1
                self.animate_player_steps(self.snakes[curr_pos]["end"], self.post_movement_checks)
                return
                
        # Verify Interactive Special Tile Hooks
        if curr_pos in self.chance_tiles:
            self.trigger_chance_card(curr_pos)
            return
        elif curr_pos in self.trivia_tiles:
            self.trigger_trivia_question(curr_pos)
            return

        opp = 1 - self.current_turn
        if curr_pos == self.player_positions[opp] and curr_pos > 1:
            if self.player_shield_active[opp]:
                self.pop_floating_text(curr_pos, "🛡️ Shield Protected!", "#0074D9")
            else:
                self.pop_floating_text(curr_pos, "💥 BUMP ATTACK!", "#FF851B")
                self.stats_bumps[self.current_turn] += 1
                self.extra_turn_granted = True
                self.player_miss_turn[opp] = True
                self.animate_player_steps(1, self.conclude_turn_rotation)
                return

        self.conclude_turn_rotation()

    def conclude_turn_rotation(self):
        self.player_shield_active[self.current_turn] = False
        """Updates UI status bars and swaps points tracks."""
        self.update_player_tokens()
        self.refresh_stats_panel()
        
        if self.player_positions[self.current_turn] == 100:
            self.turn_label.config(text=f"🎉 {self.player_names[self.current_turn]} Wins! 🎉", fg="#2ECC40")
            self.game_over = True
            return

        if not self.extra_turn_granted:
            self.current_turn = 1 - self.current_turn
            if self.player_miss_turn[self.current_turn]:
                self.pop_floating_text(self.player_positions[self.current_turn], "💤 Missed Turn!", "#B10DC9")
                self.player_miss_turn[self.current_turn] = False  
                self.current_turn = 1 - self.current_turn         
        
        next_color = self.player_colors[self.current_turn]
        self.turn_label.config(text=f"{self.player_names[self.current_turn]}'s Turn", fg=next_color)
        self.dice_button.config(state=tk.NORMAL)

    def reset_game(self):
        """Resets panel data readouts and generates new random cards layout seeds."""
        if self.is_moving_animation: return
        self.player_positions = [1, 1]
        self.current_turn = 0
        self.game_over = False
        self.extra_turn_granted = False
        self.player_miss_turn = [False, False]  
        self.player_shield_active = [False, False]
        self.player_barricade_active = [False, False]
        self.last_rolled_value = 1
        
        self.stats_ladders = [0, 0]
        self.stats_snakes = [0, 0]
        self.stats_bumps = [0, 0]
        
        all_special_tiles = random.sample(range(2, 100), 20)
        self.chance_tiles = set(all_special_tiles[:10]) # First 10 are Chance
        self.trivia_tiles = set(all_special_tiles[10:]) # Next 10 are Trivia
        
        self.dice_label.config(text="Result: -")
        self.turn_label.config(text=f"{self.player_names[0]}'s Turn", fg=self.player_colors[0])
        self.dice_button.config(state=tk.NORMAL)
        self.update_player_tokens()
        self.refresh_stats_panel()

if __name__ == "__main__":
    root = tk.Tk()
    game = SnakesAndLadders(root)
    root.mainloop()

        
