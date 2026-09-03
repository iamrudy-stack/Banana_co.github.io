import random
import time
import winsound
import threading
import os
from tkinter import Tk, Button, DISABLED, messagebox, Frame, Canvas, Label, simpledialog
from tkinter import font

# Multiplayer state tracking variables
is_two_player = False       
is_player_two_turn = False  
p1_final_moves = 0          

# Player nicknames global configuration
p1_name = "Player"
p2_name = "Player 2"

# Layout tracking containers
buttons = {}
button_symbols = {}

def play_victory_sound():
    try:
        winsound.PlaySound("victory.wav", winsound.SND_FILENAME | winsound.SND_ASYNC)
    except:
        pass

def load_high_score():
    if os.path.exists("highscore.txt"):
        try:
            with open("highscore.txt", "r") as file:
                score_data = file.read().strip()
                if score_data:
                    return score_data  # Returns the full "Nickname - Score" record string
        except:
            pass
    return "-"

def save_high_score(new_score, name):
    try:
        with open("highscore.txt", "w") as file:
            # Writes both values separated safely by an explicit hyphen marker
            file.write(f"{name} - {new_score}")
    except:
        pass

def clear_high_score():
    global current_best
    confirm = messagebox.askyesno("Reset Record", "Are you sure you want to permanently erase the best score?")
    
    if confirm:
        if os.path.exists("highscore.txt"):
            try:
                os.remove("highscore.txt")
            except:
                pass
        
        current_best = "-"
        best_label.config(text=f"Best: {current_best}")
        p1_score_label.config(text=f"{p1_name} Moves: -")
        messagebox.showinfo("Success", "High score record has been successfully reset!")

def check_win():
    global matches_found
    if matches_found == 12:
        sound_thread = threading.Thread(target=play_victory_sound)
        sound_thread.daemon = True
        sound_thread.start()
        create_confetti()

def create_confetti():
    global canvas, confetti_particles, moves, current_best
    global is_two_player, is_player_two_turn, p1_final_moves, p1_name, p2_name
    
    party_emojis = ["🎉", "🥳", "🎈", "🎊", "🎁", "🥂"]
    for x in range(6):
        for y in range(4):
            random_emoji = random.choice(party_emojis)
            buttons[x, y].config(text=random_emoji, bg="#ffeaa7")
    
    canvas = Canvas(root, highlightthickness=0)
    canvas.place(x=0, y=0, relwidth=1.0, relheight=1.0)
    
    root.update_idletasks()
    current_width = root.winfo_width()
    
    colors = ['#ff2a2a', '#2aff2a', '#2a2aff', '#ffff2a', '#ff2aff', '#2affff', '#ff942a']
    confetti_particles = []
    
    for _ in range(250):
        x = random.randint(0, current_width)
        y = random.randint(-200, -10)
        size = random.randint(8, 15)
        color = random.choice(colors)
        
        particle = canvas.create_rectangle(x, y, x + size, y + size, fill=color, outline="")
        speed_y = random.uniform(4, 8)
        speed_x = random.uniform(-2.5, 2.5)
        
        confetti_particles.append((particle, speed_x, speed_y))
        
    animate_confetti()
    
    # --- COMPETITIVE MULTIPLAYER LOGIC ---
    if is_two_player:
        if not is_player_two_turn:
            p1_final_moves = moves
            p1_score_label.config(text=f"P1 Moves: {p1_final_moves}")
            
            victory_text = f"🎮 {p1_name} Finished! 🎮\n\nYou completed the board in {moves} moves.\n\nPass the game to {p2_name}. Can they do it in fewer moves?"
            is_player_two_turn = True  
            
            root.after(1500, lambda: handle_reset_prompt(victory_text))
            return  
        else:
            if moves < p1_final_moves:
                victory_text = f"🏆 {p2_name} WINS! 🏆\n\n{p2_name} beat {p1_name}'s score!\n\n{p2_name}: {moves} moves\n{p1_name}: {p1_final_moves} moves"
            elif moves > p1_final_moves:
                victory_text = f"🏆 {p1_name} WINS! 🏆\n\n{p2_name} could not beat {p1_name}'s score.\n\n{p1_name}: {p1_final_moves} moves\n{p2_name}: {moves} moves"
            else:
                victory_text = f"🤝 IT'S A TIE! 🤝\n\nBoth players finished in exactly {moves} moves!"
                
            is_player_two_turn = False  
    else:
        # --- IMPROVED SINGLE PLAYER NICKNAME HIGH SCORE LOGIC ---
        is_new_record = False
        
        best_num = "-"
        if current_best != "-":
            try:
                # Isolates only the integer value at the tail of the stored file string
                best_num = int(current_best.split("-")[-1].strip())
            except:
                pass

        if best_num == "-" or moves < best_num:
            current_best = f"{p1_name} - {moves}"
            save_high_score(moves, p1_name)
            is_new_record = True
            best_label.config(text=f"Best: {current_best}")
        
        if is_new_record:
            victory_text = f"🏆 NEW RECORD! 🏆\n\n{p1_name} found all pairs in just {moves} moves! Incredible job! 🥳"
        else:
            victory_text = f"Congratulations!\n\nYou found all pairs in {moves} moves! 🥳\n(The best record is {current_best})"
        
    victory_text += "\n\nWould you like to reset the game and try again?"
    root.after(1500, lambda: handle_reset_prompt(victory_text))

def handle_reset_prompt(message_text):
    response = messagebox.askyesno("GAME OVER! 🎉", message_text)
    
    if response:
        print("Player chose to reset the game! 🔁")
        reset_game()
    else:
        print("Player chose to exit. Thanks for playing! 👋")
        root.destroy()

def animate_confetti():
    global canvas, confetti_particles
    still_falling = False
    current_height = root.winfo_height()
    
    for i, (particle, speed_x, speed_y) in enumerate(confetti_particles):
        canvas.move(particle, speed_x, speed_y)
        pos = canvas.coords(particle)
        
        if pos and pos[1] < current_height: 
            still_falling = True
            
    if still_falling:
        root.after(20, animate_confetti)
    else:
        if canvas:
            canvas.destroy()

def show_symbol(x, y):
    global first, previousX, previousY, matches_found, moves, p1_name, p2_name
    
    if buttons[x, y]['command'] == DISABLED:
        return
        
    buttons[x, y]['text'] = button_symbols[x, y]
    buttons[x, y].update_idletasks()
    
    if first:
        previousX = x
        previousY = y
        first = False
    elif previousX != x or previousY != y:
        moves += 1
        
        if is_two_player:
            active_name = p2_name if is_player_two_turn else p1_name
            score_label.config(text=f"{active_name} Moves: {moves}")
        else:
            score_label.config(text=f"{p1_name} Moves: {moves}")
        
        if buttons[previousX, previousY]['text'] != buttons[x, y]['text']:
            time.sleep(0.5)
            buttons[previousX, previousY]['text'] = ''
            buttons[x, y]['text'] = ''
        else:
            buttons[previousX, previousY].config(command=DISABLED, relief="flat", bg="#e0e0e0")
            buttons[x, y].config(command=DISABLED, relief="flat", bg="#e0e0e0")
            
            matches_found += 1
            root.after(100, check_win)
            
        first = True

def reset_game():
    global first, previousX, previousY, matches_found, moves, symbols, button_symbols, canvas
    global is_two_player, is_player_two_turn, p1_final_moves, p1_name, p2_name
    
    if not is_player_two_turn:
        response = messagebox.askyesno("Select Game Mode", "Enable 2-Player competitive mode?\n\n(P1 sets a score, then P2 tries to beat it!)")
        is_two_player = response
        
        p1_name = simpledialog.askstring("Player 1", "Enter your nickname:", parent=root) or "Player"
        
        if is_two_player:
            p2_name = simpledialog.askstring("Player 2", "Enter nickname for Player 2:", parent=root) or "Player 2"
            
        p1_final_moves = 0
        p1_score_label.config(text=f"{p1_name} Moves: -")
    
    if canvas:
        canvas.destroy()
        canvas = None

    first = True
    previousX = 0
    previousY = 0
    matches_found = 0
    moves = 0
    
    if is_two_player:
        if is_player_two_turn:
            score_label.config(text=f"{p2_name} Moves: 0")
            best_label.config(text=f"Target: {p1_final_moves}")
        else:
            score_label.config(text=f"{p1_name} Moves: 0")
            best_label.config(text=f"Best: {current_best}")
    else:
        score_label.config(text=f"{p1_name} Moves: 0")
        best_label.config(text=f"Best: {current_best}")
        
    symbols = [u'\u2764', u'\u2764', u'\u2797', u'\u2797', u'\u2757', u'\u2757',
               u'\u2795', u'\u2795', u'\u270A', u'\u270A', u'\u270B', u'\u270B',
               u'\u270C', u'\u270C', u'\u27A1', u'\u27A1', u'\u2750', u'\u2750',
               u'\u2753', u'\u2753', u'\u2710', u'\u2710', u'\u27B0', u'\u27B0']
    random.shuffle(symbols)
    
    for x in range(6):
        for y in range(4):
            button_symbols[x, y] = symbols.pop()
            buttons[x, y].config(
                text='', 
                state="normal", 
                command=lambda x=x, y=y: show_symbol(x, y),
                relief="raised",
                bg="SystemButtonFace" 
            )

root = Tk()
root.title('Matchmaker')

window_width = 650
window_height = 560 
screen_width = root.winfo_screenwidth()
screen_height = root.winfo_screenheight()
center_x = int(screen_width/2 - window_width / 2)
center_y = int(screen_height/2 - window_height / 2)

root.geometry(f'{window_width}x{window_height}+{center_x}+{center_y}')

game_frame = Frame(root)
game_frame.place(relx=0.5, rely=0.43, anchor="center") 

compact_font = font.Font(size=36, weight='bold')
label_font = font.Font(size=18, weight='bold') 
button_font = font.Font(size=12, weight='bold') 

first = True
previousX = 0
previousY = 0
matches_found = 0
moves = 0 

current_best = load_high_score()

# Interface Display Layout Elements
score_label = Label(root, text="Moves: 0", font=label_font, fg="#2c3e50")
score_label.place(relx=0.22, rely=0.92, anchor="center")

best_label = Label(root, text=f"Best: {current_best}", font=label_font, fg="#c0392b")
best_label.place(relx=0.74, rely=0.92, anchor="center")

reset_button = Button(root, text="🔄 Reset Game", font=button_font, command=reset_game, bg="#34495e", fg="white", bd=2, relief="groove")
reset_button.place(relx=0.5, rely=0.92, anchor="center") 

p1_score_label = Label(root, text="P1 Moves: -", font=label_font, fg="#8e44ad")
p1_score_label.place(relx=0.5, rely=0.84, anchor="center")

clear_score_btn = Button(root, text="🗑️ Reset Best", font=button_font, command=clear_high_score, bg="#c0392b", fg="white", bd=2, relief="groove")
clear_score_btn.place(relx=0.88, rely=0.92, anchor="center")

canvas = None
confetti_particles = []

symbols = [u'\u2764', u'\u2764', u'\u2797', u'\u2797', u'\u2757', u'\u2757',
           u'\u2795', u'\u2795', u'\u270A', u'\u270A', u'\u270B', u'\u270B',
           u'\u270C', u'\u270C', u'\u27A1', u'\u27A1', u'\u2750', u'\u2750',
           u'\u2753', u'\u2753', u'\u2710', u'\u2710', u'\u27B0', u'\u27B0']

random.shuffle(symbols)

# Build physical button layout structures on initialization
for x in range(6):
    for y in range(4):
        button = Button(game_frame, width=3, height=1, font=compact_font, bd=3, relief="raised")
        button.grid(column=x, row=y, padx=6, pady=6)
        buttons[x, y] = button

# Safely loop back into cold start prompt execution hooks
root.update()
reset_game()

root.mainloop()

print("Congratulations, you win!") 
print("🎉")
print("🥳")
print("🎈")
print("🎊")
print("🎁")
print("🥂")
