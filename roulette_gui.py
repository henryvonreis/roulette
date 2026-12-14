# Henry von Reis, Kylar Springer, WIlliam Rheinfield
# 12/7/2026
# Cpts 111, Fall 2026
# Roulette
# We made py code to run European Roulette, except you have to spin it yourself. 
#tkinter, math(used to draw the wheel), random(finding the winning number), time(used for spinning animation), tkingter ttk(themed widgets for tkinter, used for labels and buttons)


import math
import random
import time
import tkinter as tk
from tkinter import ttk



STARTING_CASH = 100
INITIAL_BET = 10

cash = STARTING_CASH
selectedBet = None
spinResult = 0

root = None
canvas = None
# The following variables are objects that represent the text that is displayed in the their respective labels.
messageText = None
cashDisplayText = None
# An object that represents the value in the bet entry box.
betField = None



RED_NUMBERS = {
    1, 3, 5, 7, 9, 12, 14, 16, 18,
    19, 21, 23, 25, 27, 30, 32, 34, 36,
}



def Spin():
    """
    Executes the following spin procedure:
    If the value of the global cash variable is less than than the value of the global bet variable, then notify the player that they need to choose a bet that is not less than the amount of cash they currently have and return.
    Generates a random integer between 0 and 36 and assigns it to the “spinResult” variable.
    Animates the roulette wheel to spin, roll a ball around the edge of the wheel, and then land on the slot corresponding with the value of “spinResult”.
    Calls the test function specified by the global selected bet variable.
    If the result of the test function is more than 0, then use the result as the win multiplier and add the product of it and the global bet amount to the player's cash global variable.
    Otherwise, subtract the global bet amount from the player's cash global variable. If the player's cash is now 0, notify the player that they have lost the game and call RestartGame.
    """
    global cash, spinResult

    bet = int(betField.get())



    if bet > cash:
        messageText.set("Please choose a bet that is not greater than the amount of cash you currently have.")
        return
    
    if bet <= 0:
        messageText.set("Please choose a bet greater than zero.")
        return

    if selectedBet is None:
        messageText.set("Please select a bet before spinning the wheel.")

        return



    spinResult = random.randint(0, 36)



    messageText.set("The wheel is spinning...")



    wheelOrder = [
        0, 32, 15, 19, 4, 21, 2, 25, 17,
        34, 6, 27, 13, 36, 11, 30, 8, 23,
        10, 5, 24, 16, 33, 1, 20, 14, 31,
        9, 22, 18, 29, 7, 28, 12, 35, 3, 26
    ]

    startTime = time.monotonic()

    while time.monotonic() - startTime < 10:
        elapsed = time.monotonic() - startTime
        DrawWheel(elapsed * 216, 90 + elapsed * 324)
        root.update_idletasks()
        time.sleep(0.02)

    winningIndex = wheelOrder.index(spinResult)
    DrawWheel(0, 90 - winningIndex * 360 / 37, 0.64)


    
    betResult = selectedBet(spinResult)



    if betResult > 0:   # Win condition.
        SetCash(cash + bet * betResult)

        messageText.set(f"You won! The wheel landed on {spinResult}. Cash: {cash}")
    else:               # Lose condition.
        SetCash(cash - bet)

        if cash == 0:
            messageText.set(f"You have lost the game. The wheel landed on {spinResult}.")

            RestartGame()
        else:
            messageText.set(f"You lost the bet. The wheel landed on {spinResult}. Cash: {cash}")



def DrawWheel(angle, ballAngle=90, ballPosition=0.94):
    """
    Draws a roulette wheel graphic, centered, in the left two thirds of the window, rotated by an angle specified by the angle parameter.
    """
    canvas.delete("all")
    width = int(canvas.cget("width"))
    height = int(canvas.cget("height"))
    cx = width // 2
    cy = height // 2
    radius = min(cx, cy) - 45

    wheelOrder = [
        0, 32, 15, 19, 4, 21, 2, 25, 17,
        34, 6, 27, 13, 36, 11, 30, 8, 23,
        10, 5, 24, 16, 33, 1, 20, 14, 31,
        9, 22, 18, 29, 7, 28, 12, 35, 3, 26
    ]

    slotAngle = 360 / 37



    canvas.create_oval(
        cx - radius - 15, cy - radius - 15,
        cx + radius + 15, cy + radius + 15,
        fill="#5a3609", outline="#d9b382", width=5,
    )

    canvas.create_oval(
        cx - radius, cy - radius,
        cx + radius, cy + radius,
        fill="#302015", outline="#d9b382", width=3,
    )

    pocketRadius = radius * 0.87



    for index, number in enumerate(wheelOrder):
        start_angle = 90 - angle - (index + 0.5) * slotAngle
        end_angle = start_angle + slotAngle

        if number == 0:
            color = "#00843d"
        elif number in RED_NUMBERS:
            color = "#c81025"
        else:
            color = "#161616"

        canvas.create_arc(
            cx - pocketRadius, cy - pocketRadius,
            cx + pocketRadius, cy + pocketRadius,
            start=start_angle,
            extent=end_angle - start_angle,
            fill=color, outline="#d9b382", width=1,
        )

        middle = math.radians(
            start_angle + (end_angle - start_angle) / 2
        )

        text_radius = radius * 0.79

        canvas.create_text(
            cx + math.cos(middle) * text_radius,
            cy - math.sin(middle) * text_radius,
            text=str(number),
            fill="white",
            font=("TkDefaultFont", 10, "bold"),
        )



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



    ball_angle = math.radians(ballAngle)
    ball_radius = radius * ballPosition

    ball_x = cx + math.cos(ball_angle) * ball_radius
    ball_y = cy - math.sin(ball_angle) * ball_radius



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



"""     Description of the SetGoalToX functions.
Sets the selected bet global variable to the respective bet test function.
"""



def SetGoalToEvens():
    global selectedBet

    selectedBet = TestEvens

    messageText.set("Bet selected: evens")


def SetGoalToOdds():
    global selectedBet

    selectedBet = TestOdds

    messageText.set("Bet selected: odds")


def SetGoalToReds():
    global selectedBet

    selectedBet = TestReds

    messageText.set("Bet selected: reds")


def SetGoalToBlacks():
    global selectedBet

    selectedBet = TestBlacks

    messageText.set("Bet selected: blacks")



"""     Description of the TestX functions.
The “result” parameter should be an integer representing which slot was chosen after spinning.
Evaluates whether the value of “result” constitutes a win or loss.
Returns the multiplier of the win if a win is evaluated or 0 if a loss is evaluated.
"""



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



def RestartGame():
    """
    Resets the values of necessary game variables to their initial values:
    resets the value of the player's cash global variable to the starting amount.
    """
    SetCash(STARTING_CASH)



def Main():
    """
    Initializes the Tkinter root object and constructs the GUI and the menu with buttons to execute the SetGoalToX, Spin, and RestartGame functions in the right third of the screen. The menu also includes an interface to change the bet amount. Also, creates the message text box below where the roulette wheel sits. The message text box is used to notify the player (e.g. when the wheel is spinning, they have won or lost a bet, lost and restarted the game).
    Calls DrawWheel(0) to draw the roulette wheel at its default rotation.
    Calls the .mainloop() function on the root variable to enter the runtime loop and keep the program running.
    """
    global root, canvas, messageText, cashDisplayText, betField

    root = tk.Tk()
    root.title("Roulette")
    root.geometry("900x650")
    root.resizable(False, False)

    main_frame = ttk.Frame(root)
    main_frame.pack(fill="both", expand=True)

    canvas = tk.Canvas(main_frame, width=600, height=600, bg="#0b5d2a", highlightthickness=0)
    canvas.pack(side="left", fill="both")

    menu = ttk.Frame(main_frame, width=300, padding=20)
    menu.pack(side="right", fill="y")
    ttk.Label(menu, text="Roulette", font=("TkDefaultFont", 18, "bold")).pack(pady=(10, 20))



    cashDisplayText = tk.StringVar(value=f"Cash: {cash}")
    ttk.Label(menu, textvariable=cashDisplayText, font=("TkDefaultFont", 12)).pack(pady=5)



    ttk.Label(menu, text="Choose a bet:").pack(pady=(15, 5))

    betField = tk.StringVar(value=str(INITIAL_BET))
    tk.Entry(menu, textvariable=betField, width=10).pack()



    ttk.Label(menu, text="Choose a result:").pack(pady=(15, 5))
    ttk.Button(menu, text="Evens", command=SetGoalToEvens).pack(fill="x", pady=2)
    ttk.Button(menu, text="Odds", command=SetGoalToOdds).pack(fill="x", pady=2)
    ttk.Button(menu, text="Reds", command=SetGoalToReds).pack(fill="x", pady=2)
    ttk.Button(menu, text="Blacks", command=SetGoalToBlacks).pack(fill="x", pady=2)

    ttk.Button(menu, text="Spin", command=Spin).pack(fill="x", pady=(15, 2))
    ttk.Button(menu, text="Restart Game", command=RestartGame).pack(fill="x", pady=2)

    messageText = tk.StringVar(value="Select a bet and spin!")
    message_label = ttk.Label(
        root,
        textvariable=messageText,
        anchor="center",
        padding=(10, 8),
    )
    message_label.pack(side="bottom", fill="x")



    DrawWheel(0)
    root.mainloop()



if __name__ == "__main__":
    Main()
