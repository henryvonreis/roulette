# Henry von Reis, Kylar Springer, William Tanner Rheinford
# 12/14/2026
# Cpts 111, Fall 2026
# Roulette
# We made py code to run European Roulette, except you have to spin it yourself. 
# Modules used: tkinter, math, random, time


import math
import random
import time
import tkinter as tk

# Initial constants used during game reset and GUI set up.

STARTING_CASH = 100
INITIAL_BET = 10
SPIN_DURATION = 6
BACKGROUND_COLOR = "#0b5d2a"

# Global variables for the game state, initialized to their default values.

cash = STARTING_CASH
selectedBet = None
spinResult = 0

# Global variables for GUI set up.
# variables to globally store the base window and GUI Tkinter objects. 
root = None
canvas = None
# The following variables are objects that represent the text that is displayed in the their respective labels.
messageText = None
cashDisplayText = None
# Global variables to store the objects of the GUI elements.
betField = None
betButtons = []
spinButton = None
restartButton = None
wagerSpin = None

# Constant arrays used for the configuration of the roulette wheel.
# Contains all numbers that represent red slots on the wheel.
RED_NUMBERS = {
    1, 3, 5, 7, 9, 12, 14, 16, 18,
    19, 21, 23, 25, 27, 30, 32, 34, 36,
}
# Contains the numbers for each slot is labled with on the wheel, in counter-clockwise order.
WHEEL_ORDER = [
        0, 32, 15, 19, 4, 21, 2, 25, 17,
        34, 6, 27, 13, 36, 11, 30, 8, 23,
        10, 5, 24, 16, 33, 1, 20, 14, 31,
        9, 22, 18, 29, 7, 28, 12, 35, 3, 26
    ]

# Global storage of values needed for the spin procedure.
# Stores the current state of the wheel (spinning or not).
spinning = False
# Values pertaining to the position of the ball element in the GUI.
ballAngle = 90
ballPosition = 0.94



def Spin():
    """
    Executes the following spin procedure:
    If the value of the global cash variable is less than than the value of the global bet variable,
    then notify the player that they need to choose a bet that is not less than the amount of cash they currently have and return.
    Generates a random integer between 0 and 36 and assigns it to the “spinResult” variable.
    Animates the roulette wheel to spin, roll a ball around the edge of the wheel,
    and then land on the slot corresponding with the value of “spinResult”.
    Calls the test function specified by the global selected bet variable.
    If the result of the test function is more than 0, then use the result as the win multiplier and
    add the product of it and the global bet amount to the player's cash global variable.
    Otherwise, subtract the global bet amount from the player's cash global variable. If the player's cash is now 0, notify the player that they have lost the game and call RestartGame.
    """
    global cash, spinResult, spinning
    global ballAngle, ballPosition

    # Checks to prevent bad behaviour.
    # If the wheel is already spinning, do not run a duplicate spin.
    if spinning:
        return
    else:
        spinning = True
    
    try:
        bet = int(betField.get())   # Retrieve the bet value the user specified in the betField.
    except ValueError:              # If it is not a number (e.g. the value contains letters), notify the user.
        SetMessage("Please enter a whole-dollar bet.")

        return
    # If the user wants to bet more money than they currently have, do not let them and notify them they need to bet less.
    if bet > cash:
        SetMessage("Please choose a bet that is not greater than the amount of cash you currently have.")

        return
    # If user wants to bet a negative amount of money, do not let them and notify them that they need to fix their bet input.
    if bet < 0:
        SetMessage("Please choose a bet greater than zero.")

        return
    # If the user has not selected a bet, do not spin and notify them that they need to specify what they are betting on.
    if selectedBet is None:
        SetMessage("Please select a bet before spinning the wheel.")

        return

    # Chose a slot and find its coresponding number.

    spinResultIndex = random.randint(0, 36)     # Generates a random winning slot.
    spinResult = WHEEL_ORDER[spinResultIndex]   # Finds the winning slot's number.
    
    # Notify the player that the wheel is spinning.

    SetMessage("The wheel is spinning...")

    # Wheel animation initialization.
    
    startTime = time.time()
    elapsed = 0

    WHEEL_START_ANGLE = 0
    target = -spinResultIndex * (360 / 37)
    
    totalWheel = 4 * 360 + ((WHEEL_START_ANGLE - target) % 360)
    totalBall = 7 * 360

    # Wheel animation procedure.
    # While the animation has not ran for the time that it should run for, regenerate the roulette wheel at the angle it should be at.
    while elapsed < SPIN_DURATION:
        ease = 1 - (1 - (elapsed / SPIN_DURATION)) ** 3     # Scalar that makes the wheel and ball slow down as they spin.

        wheelAngle = WHEEL_START_ANGLE - totalWheel * ease
        ballAngle = 90 + totalBall * (1 - ease)

        THRESHOLD = SPIN_DURATION * 0.7
        if elapsed < THRESHOLD:     # If the spin animation is in its first 70% of run time, then the ball rolls in the pocket
            ballPosition = 0.94
        else:                       # Else, the ball begins to drop into the winning slot.
            drop = (elapsed - THRESHOLD) / (SPIN_DURATION - THRESHOLD)
            drop = drop * drop * (3 - 2 * drop)
            ballPosition = 0.94 - (0.94 - 0.64) * drop
            ballPosition += math.sin(elapsed * 90) * 0.015 * (1 - drop)

        elapsed = time.time() - startTime   # Update the current timestamp of the animation.
        DrawWheel(wheelAngle)               # Redraw the wheel at its new rotation.
    # Generate the wheel at its final, resting state. 
    wheelAngle = -spinResultIndex * (360 / 37)
    ballAngle = 90
    ballPosition = 0.64
    DrawWheel(wheelAngle)
    
    # Determine if the user won and their win multiplier if they did. 
    # Represents if they won or not, and is equal to the win multiplier when the the bet is won.
    betResult = selectedBet(spinResult)
    
    # Win / lose procedure and cash recalculation.
    
    if betResult > 0:   # Win condition.
        SetCash(cash + bet * betResult)     # The user earns the amount they bet multiplied by the win multiplier.
        
        SetMessage(f"You won! The wheel landed on {spinResult}.")
    else:               # Lose condition.
        SetCash(cash - bet)     # The user loses the amount of money they bet.

        if cash == 0:   # The user is out of money to bet, and therefore loses.
            SetMessage(f"You have lost the game. The wheel landed on {spinResult}.")    # Notify the player that they lost the entire game.
            
            RestartGame()
        else:           # The user still has money to bet, and can continue playing.
            SetMessage(f"You lost the bet. The wheel landed on {spinResult}.")      # Notify the player that they lost their bet.

    # Clean up the spinning procedure and allow the wheel to be spun again.

    spinning = False



def DrawWheel(angle):
    """
    Draws a roulette wheel graphic, centered, in the left two thirds of the window, rotated by an angle specified by the angle parameter.
    """

    # Preparations for the roulette wheel to be drawn.
    # Clean up the old wheel render.
    canvas.delete("all")
    # Determine the width and height of the wheel's drawing area.
    width = int(canvas.cget("width"))
    height = int(canvas.cget("height"))
    # Calculate the potential radii of the wheel.
    cx = width // 2
    cy = height // 2
    # Chose the radius that will fit in the canvas (the smallest), and adjust that radius with the padding from the edge of the canvas.
    radius = min(cx, cy) - 45
    # Calculates the radius from the center of the wheel to the inner edge of the pocket.
    pocketRadius = radius * 0.87
    # This constant value represents the rotational area around the circle each slot fills. 
    SLOT_ANGLE = 360 / 37

    # Draw each part of the wheel.
    # Draws the outline of the wheel. 
    canvas.create_oval(
        cx - radius - 15, cy - radius - 15,
        cx + radius + 15, cy + radius + 15,
        fill="#5a3609", outline="#d9b382", width=5,
    )
    # Draws the pocket piece of the wheel.
    canvas.create_oval(
        cx - radius, cy - radius,
        cx + radius, cy + radius,
        fill="#302015", outline="#d9b382", width=3,
    )

    # Draws each slot on the wheel.

    for i, number in enumerate(WHEEL_ORDER):    # Runs for each slot on the wheel. 
        start_angle = 90 - angle - (i + 0.5) * SLOT_ANGLE
        end_angle = start_angle + SLOT_ANGLE

        # Determines the color of the slot to be drawn based on its number.

        if number == 0:
            color = "#00843d"
        elif number in RED_NUMBERS:
            color = "#c81025"
        else:
            color = "#161616"
        
        # Draws the one of the slots. 

        canvas.create_arc(
            cx - pocketRadius, cy - pocketRadius,
            cx + pocketRadius, cy + pocketRadius,
            start=start_angle,
            extent=end_angle - start_angle,
            fill=color, outline="#d9b382", width=1,
        )

        # Drawing of the text label on the slot with its number. 
        # Determines the angle that runs down the middle of the previously drawn slot.
        middle = math.radians(start_angle + (end_angle - start_angle) / 2)
        # Calculates the distance from the center of the wheel to the position of the slot's number label.
        text_radius = radius * 0.79
        # Draws the slot's number label.
        canvas.create_text(
            cx + math.cos(middle) * text_radius,
            cy - math.sin(middle) * text_radius,
            text=str(number),
            fill="white",
            font=("TkDefaultFont", 10, "bold"),
        )

    # Draws the decoration in the center of the wheel.

    canvas.create_oval(
        cx - radius * 0.49, cy - radius * 0.49,
        cx + radius * 0.49, cy + radius * 0.49,
        fill="#805126", outline="#d9b382", width=4,
    )

    canvas.create_oval(
        cx - radius * 0.30, cy - radius * 0.30,
        cx + radius * 0.30, cy + radius * 0.30,
        fill="#b58a55", outline="#d9b382", width=3,
    )

    canvas.create_oval(
        cx - 18, cy - 18,
        cx + 18, cy + 18,
        fill="#d4af37", outline="#72551b", width=3,
    )

    canvas.create_oval(
        cx - 9, cy - 9,
        cx + 9, cy + 9,
        fill="#f5d77a", outline="",
    )

    # Calculations to determine the position to draw the ball at.
    
    ball_angle = math.radians(ballAngle)
    ball_radius = radius * ballPosition

    ball_x = cx + math.cos(ball_angle) * ball_radius
    ball_y = cy - math.sin(ball_angle) * ball_radius

    # Draws the ball graphic.

    canvas.create_oval(
        ball_x - 6, ball_y - 4,
        ball_x + 9, ball_y + 10,
        fill="#444444", outline="",
    )

    canvas.create_oval(
        ball_x - 7, ball_y - 7,
        ball_x + 7, ball_y + 7,
        fill="#f8f8f0", outline="#777777",
    )

    canvas.create_oval(
        ball_x - 4, ball_y - 5,
        ball_x, ball_y - 1,
        fill="white", outline="",
    )

    # Update the GUI so all of the previous drawings become properly visible.

    root.update()



"""     Description of the SetGoalToX functions.
Sets the selected bet global variable to the respective bet test function.
"""

# The following functions are attached to their respective bet selector buttons in the GUI.

def SetGoalToEvens():
    global selectedBet

    selectedBet = TestEvens

    SetMessage("Bet selected: evens")


def SetGoalToOdds():
    global selectedBet

    selectedBet = TestOdds

    SetMessage("Bet selected: odds")


def SetGoalToReds():
    global selectedBet

    selectedBet = TestReds

    SetMessage("Bet selected: reds")


def SetGoalToBlacks():
    global selectedBet

    selectedBet = TestBlacks

    SetMessage("Bet selected: blacks")



"""     Description of the TestX functions.
The “result” parameter should be an integer representing which slot was chosen after spinning.
Evaluates whether the value of “result” constitutes a win or loss.
Returns the multiplier of the win if a win is evaluated or 0 if a loss is evaluated.
"""

# The following functions are used to determine whether the chosen slot, from a spin, is a win or loss.

def TestEvens(result):
    return 1 if result != 0 and result % 2 == 0 else 0

def TestOdds(result):
    return 1 if result != 0 and result % 2 == 1 else 0

def TestReds(result):
    return 1 if result in RED_NUMBERS else 0

def TestBlacks(result):
    return 1 if result != 0 and result not in RED_NUMBERS else 0



def SetCash(amount):
    """
    Sets the player's cash total to the amount specified in the amount parameter.
    Also changes the cash display label in the GUI to the updated amount.
    """
    global cash

    cash = amount

    cashDisplayText.set(f"Cash: {amount}")



def SetMessage(string):
    """
    Updates the information message with the string provided by the “string” parameter.
    """
    messageText.set(string)



def RestartGame():
    """
    Resets the values of necessary game variables to their initial values:
    resets the value of the player's cash global variable to the starting amount.
    """
    SetCash(STARTING_CASH)



def Main():
    """
    Initializes the Tkinter root object and constructs the GUI and the menu with buttons to execute the
    SetGoalToX, Spin, and RestartGame functions in the right third of the screen.
    The menu also includes an interface to change the bet amount. Also, creates the message text box below where the roulette wheel sits.
    The message text box is used to notify the player (e.g. when the wheel is spinning, they have won or lost a bet, lost and restarted the game).
    Calls DrawWheel(0) to draw the roulette wheel at its default rotation.
    Calls the .mainloop() function on the root variable to enter the runtime loop and keep the program running.
    """
    global root, canvas, messageText, cashDisplayText, betField
    global betButtons, spinButton, restartButton, selectedBet, wagerSpin

    # Initialize the root Tkinter object.

    root = tk.Tk()
    root.title("Roulette")
    root.geometry("900x650")
    root.resizable(False, False)
    root.configure(bg="#0e3b24")

    # Initializes the main frame that contains the roulette wheel.

    main_frame = tk.Frame(root, bg="#0e3b24")
    main_frame.pack(fill="both", expand=True)
    main_frame.grid_columnconfigure(0, weight=2)
    main_frame.grid_columnconfigure(1, weight=1)

    # Initializes the divisions of the window that holds the roulette wheel graphic (left) and options interface (right).

    left = tk.Frame(main_frame, bg="#0e3b24")
    left.grid(row=0, column=0, padx=12, pady=12)
    right = tk.Frame(main_frame, width=288, bg="#0e3b24")
    right.grid(row=0, column=1, padx=(0, 12), pady=12, sticky="n")
    right.grid_propagate(False)

    # Initializes the canvas that is used when drawing the roulette wheel.

    canvas = tk.Canvas(left, width=600, height=600, bg="#0e3b24", highlightthickness=0)
    canvas.pack()

    # Initializes the information message label and creates the object representing the displayed message, assigns it to messageText.

    messageText = tk.StringVar(value="Select a bet and spin!")

    tk.Label(left, textvariable=messageText, bg="#0e3b24", fg="white",
             font=("Helvetica", 14, "bold"), wraplength=480).pack(pady=(8, 0))

    # Initializes the cash display label and creates the object representing the displayed cash amount, assigns it to cashDisplayText.

    cashDisplayText = tk.StringVar(value=f"Cash: {cash}")

    tk.Label(right, textvariable=cashDisplayText, bg="#0e3b24", fg="#ffd700",
             font=("Helvetica", 20, "bold")).pack(pady=(0, 8), anchor="center")

    # Initialization for the right aligned control panel.
    
    # Creates the "Choose a bet" label, above the bet selection buttons.

    tk.Label(right, text="Choose a bet", bg="#0e3b24", fg="white",
             font=("Helvetica", 12, "bold")).pack(anchor="center")

    # Set up for the bet selections buttons.

    betVar = tk.StringVar(value="evens")
    selectedBet = TestEvens     # Initializes the selected bet to be on evens.
    betButtons = []
    bet_grid = tk.Frame(right, bg="#0e3b24")
    bet_grid.pack(pady=4, anchor="center")
    bet_grid.grid_columnconfigure(0, weight=1)
    bet_grid.grid_columnconfigure(1, weight=1)

    # Defines each bet selection button, their value (used by tkinter), and their callback function (SetGoalToX). 

    bet_layout = [
        ("evens", "Evens", SetGoalToEvens),
        ("odds", "Odds", SetGoalToOdds),
        ("reds", "Reds", SetGoalToReds),
        ("blacks", "Blacks", SetGoalToBlacks),
    ]

    # Creates each button defined in "bet_layout".

    for index, (value, label, command) in enumerate(bet_layout):
        row, column = divmod(index, 2)
        button = tk.Radiobutton(
            bet_grid,
            text=label,
            variable=betVar,
            value=value,
            command=command,
            indicatoron=False,
            width=9,
            font=("Helvetica", 9, "bold"),
            selectcolor="#ffd700",
            bg="#1d6b43",
            fg="white",
            activebackground="#2a8a58",
            pady=4,
        )
        button.grid(row=row, column=column, padx=2, pady=2, sticky="ew")
        betButtons.append(button)

    # Initializes the Wager label and entry box.

    wager_row = tk.Frame(right, bg="#0e3b24")
    wager_row.pack(pady=(12, 4), anchor="center")

    tk.Label(wager_row, text="Wager $", bg="#0e3b24", fg="white",
             font=("Helvetica", 12)).pack(side="left")
    
    betField = tk.StringVar(value=str(INITIAL_BET))     # Initialization the field that the bet amount is retrieved from in the Spin function.

    wagerSpin = tk.Spinbox(
        wager_row,
        from_=1,
        to=1_000_000,
        width=7,
        textvariable=betField,
        font=("Helvetica", 12),
    )
    wagerSpin.pack(side="left")

    # Initializes the spin button and assigns the Spin function to it.

    spinButton = tk.Button(
        right,
        text="SPIN",
        command=Spin,
        font=("Helvetica", 16, "bold"),
        bg="#ffd700",
        activebackground="#ffe44d",
        width=12,
        pady=6,
    )
    spinButton.pack(pady=10, anchor="center")

    # Initializes the restart game button.

    restartButton = tk.Button(right, text="New game", command=RestartGame)
    restartButton.pack(anchor="center")

    #

    # Draw the roulette wheel graphic idle.

    DrawWheel(0)

    # Enter the runtime loop.

    root.mainloop()



if __name__ == "__main__":
    Main()
