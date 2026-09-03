from itertools import cycle
from random import randrange, choices  # Changed to choices for weighted probability
from tkinter import Canvas, Tk, messagebox, font, Button

# ==========================================
# 1. WINDOW SETUP
# ==========================================
canvas_width = 800
canvas_height = 400
root = Tk()
root.title('Egg Catcher')

c = Canvas(root, width=canvas_width, height=canvas_height, background='deep sky blue')
c.create_rectangle(-5, canvas_height - 100, canvas_width + 5, canvas_height + 5, fill='sea green', width=0)
c.create_oval(-80, -80, 120, 120, fill='orange', width=0)
c.pack()

# ==========================================
# 2. STATE VARIABLES & GAME CONFIG
# ==========================================
# Unique individual egg colors
egg_types = ['light blue', 'light green', 'light pink', 'light yellow', 'light cyan', 'gold', 'black']

# FIXED: Added percentage weights. Normal colors get 17-18% each. Gold and Black get only 7% each.
egg_weights = [18, 17, 17, 17, 17, 7, 7] 

egg_width = 45
egg_height = 55
egg_score = 10
difficulty_factor = 0.95

eggs = []  
game_running = True  

egg_timer_id = None
move_timer_id = None
catch_timer_id = None

score = 0
lives_remaining = 3
egg_speed = 500       
egg_interval = 4000   

# Text Graphics Setup
game_font = font.nametofont('TkFixedFont')
game_font.config(size=18)
score_text = c.create_text(10, 10, anchor='nw', font=game_font, fill='darkblue', text='Score: 0')
lives_text = c.create_text(canvas_width - 10, 10, anchor='ne', font=game_font, fill='darkblue', text='Lives: 3')

# Basket Dimension Setup
catcher_color = 'darkorange'
catcher_width = 100
catcher_height = 100
catcher_start_x = canvas_width / 2 - catcher_width / 2
catcher_start_y = canvas_height - catcher_height - 20
catcher_start_x2 = catcher_start_x + catcher_width
catcher_start_y2 = catcher_start_y + catcher_height
catcher = c.create_arc(catcher_start_x, catcher_start_y, \
catcher_start_x2, catcher_start_y2, start=200, extent=140, \
style='chord', fill=catcher_color, outline='white', width=2)

# ==========================================
# 3. GAME RUNTIME ENGINES
# ==========================================
def create_egg():
    global egg_timer_id
    if not game_running: return  
    x = randrange(10, canvas_width - egg_width)
    y = 40
    
    # FIXED: Uses random.choices with our custom rarity weights to select the color
    current_color = choices(egg_types, weights=egg_weights, k=1)[0]
    
    new_egg = c.create_oval(x, y, x + egg_width, y + egg_height, fill=current_color, width=0, tags=current_color)
    eggs.append(new_egg)
    egg_timer_id = root.after(egg_interval, create_egg)

def move_eggs():
    global move_timer_id
    if not game_running: return  
    for egg in eggs[:]:  
        c.move(egg, 0, 10)
        (egg_x, egg_y, egg_x2, egg_y2) = c.coords(egg)
        if egg_y2 > canvas_height:
            egg_dropped(egg)
    if game_running:
        move_timer_id = root.after(egg_speed, move_eggs)

def egg_dropped(egg):
    global game_running
    try:
        egg_tags = c.gettags(egg)
        if egg in eggs:
            eggs.remove(egg)
        c.delete(egg)
        
        # Only lose a life if you drop regular or gold eggs. Safe to drop black.
        if 'black' not in egg_tags:
            lose_a_life()  
            if lives_remaining == 0:
                trigger_game_over()
    except Exception:
        pass

def lose_a_life():
    global lives_remaining
    lives_remaining -= 1
    if game_running:  
        c.itemconfigure(lives_text, text='Lives: ' + str(lives_remaining))

def gain_a_life():
    global lives_remaining
    lives_remaining += 1
    if game_running:
        c.itemconfigure(lives_text, text='Lives: ' + str(lives_remaining))

def check_catch():
    global catch_timer_id
    if not game_running: return  
    (catcher_x, catcher_y, catcher_x2, catcher_y2) = c.coords(catcher)
    for egg in eggs[:]:  
        (egg_x, egg_y, egg_x2, egg_y2) = c.coords(egg)
        if catcher_x < egg_x and egg_x2 < catcher_x2 and catcher_y2 - egg_y2 < 40:
            
            egg_tags = c.gettags(egg)
            eggs.remove(egg)
            c.delete(egg)
            
            if 'gold' in egg_tags:
                gain_a_life()
            elif 'black' in egg_tags:
                lose_a_life()
                if lives_remaining == 0:
                    trigger_game_over()
                    return
            else:
                increase_score(egg_score)
                
    if game_running:
        catch_timer_id = root.after(100, check_catch)

def increase_score(points):
    global score, egg_speed, egg_interval
    score += points
    egg_speed = int(egg_speed * difficulty_factor)
    egg_interval = int(egg_interval * difficulty_factor)
    if game_running:
        c.itemconfigure(score_text, text='Score: ' + str(score))

def trigger_game_over():
    global game_running
    game_running = False  
    cancel_timers()  
    messagebox.showinfo('Game Over!', 'Final Score: ' + str(score))

# Keyboard Movements
def move_left(event):
    if not game_running: return
    (x1, y1, x2, y2) = c.coords(catcher)
    if x1 > 0:
        c.move(catcher, -20, 0)
    
def move_right(event):
    if not game_running: return
    (x1, y1, x2, y2) = c.coords(catcher)
    if x2 < canvas_width:
        c.move(catcher, 20, 0)

def cancel_timers():
    global egg_timer_id, move_timer_id, catch_timer_id
    if egg_timer_id: root.after_cancel(egg_timer_id)
    if move_timer_id: root.after_cancel(move_timer_id)
    if catch_timer_id: root.after_cancel(catch_timer_id)
    egg_timer_id = None
    move_timer_id = None
    catch_timer_id = None

# ==========================================
# 4. RESTART LOGIC ENGINE
# ==========================================
def restart_game():
    global score, lives_remaining, egg_speed, egg_interval, game_running
    
    cancel_timers()
    for egg in eggs:
        c.delete(egg)
    eggs.clear()
    
    score = 0
    lives_remaining = 3
    egg_speed = 500
    egg_interval = 4000
    game_running = True
    
    c.itemconfigure(score_text, text='Score: 0')
    c.itemconfigure(lives_text, text='Lives: 3')
    c.coords(catcher, catcher_start_x, catcher_start_y, catcher_start_x2, catcher_start_y2)
    
    root.focus_force()
    c.focus_set()
    
    root.after(1000, create_egg)
    root.after(1000, move_eggs)
    root.after(1000, check_catch)

def on_closing():
    global game_running
    game_running = False
    cancel_timers()
    root.destroy()

root.protocol("WM_DELETE_WINDOW", on_closing)

# Hardware Event Binds
c.bind('<Left>', move_left)
c.bind('<Right>', move_right)
c.focus_set()

# ==========================================
# 5. OBJECT MOUNT & COLD LAUNCH
# ==========================================
restart_btn = Button(root, text="Restart Game", font=("Arial", 14), command=restart_game, state="normal")
restart_btn.pack(pady=10)

root.after(1000, create_egg)
root.after(1000, move_eggs)
root.after(1000, check_catch)

root.mainloop()
