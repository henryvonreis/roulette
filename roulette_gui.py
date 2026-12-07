import math
import random
import time
import tkinter as tk
from tkinter import ttk


STARTING_CASH = 100
startingCash = STARTING_CASH
cash = STARTING_CASH
bet = 10
selected = None
selectedBet = None
spinResult = 0

root = None
canvas = None
messageText = None
cashLabel = None
betEntry = None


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
    global cash, bet, spinResult

    if bet > cash:
        DisplayMessage(
            "Please choose a bet that is not greater than the amount "
            "of cash you currently have."
        )
        return
    if bet <= 0:
        DisplayMessage("Please choose a bet greater than zero.")
        return

    spinResult = random.randint(0, 36)
    DisplayMessage("The wheel is spinning...")

    if canvas is not None:
        for step in range(24):
            DrawWheel(step * 15)
            if root is not None:
                root.update()
            time.sleep(0.02)
        DrawWheel(spinResult * 10)
        if root is not None:
            root.update()

    test = selected if selected is not None else (
        selectedBet if selectedBet is not None else TestEvens
    )
    multiplier = test(spinResult)

    if multiplier > 0:
        cash += bet * multiplier
        DisplayMessage(
            "You won! The wheel landed on %d. Cash: %d" % (spinResult, cash)
        )
    else:
        cash -= bet
        if cash == 0:
            DisplayMessage(
                "You have lost the game. The wheel landed on %d." % spinResult
            )
            RestartGame()
        else:
            DisplayMessage(
                "You lost the bet. The wheel landed on %d. Cash: %d"
                % (spinResult, cash)
            )
    UpdateCashDisplay()


def DrawWheel(angle):
    """
    Draws a roulette wheel graphic, centered, in the left two thirds of the window, rotated by an angle specified by the angle parameter.
    """
    if canvas is None:
        return

    canvas.delete("all")
    width = int(canvas.cget("width"))
    height = int(canvas.cget("height"))
    cx = width // 2
    cy = height // 2
    radius = min(cx, cy) - 45

    canvas.create_oval(
        cx - radius - 12, cy - radius - 12,
        cx + radius + 12, cy + radius + 12,
        fill="#5a3609", outline="#d9b382", width=4,
    )

    for number in range(37):
        start_angle = -angle + number * 360 / 37
        end_angle = start_angle + 360 / 37
        if number == 0:
            color = "#17733a"
        elif number in RED_NUMBERS:
            color = "#c62828"
        else:
            color = "#202020"
        canvas.create_arc(
            cx - radius, cy - radius,
            cx + radius, cy + radius,
            start=start_angle, extent=end_angle - start_angle,
            fill=color, outline="#d9b382", width=1,
        )

        middle = math.radians(start_angle + (end_angle - start_angle) / 2)
        text_radius = radius * 0.78
        canvas.create_text(
            cx + math.cos(middle) * text_radius,
            cy - math.sin(middle) * text_radius,
            text=str(number), fill="white", font=("TkDefaultFont", 9, "bold"),
        )

    canvas.create_oval(
        cx - radius * 0.42, cy - radius * 0.42,
        cx + radius * 0.42, cy + radius * 0.42,
        fill="#b58a55", outline="#d9b382", width=3,
    )
    canvas.create_oval(
        cx - 8, cy - 8, cx + 8, cy + 8,
        fill="#d9b382", outline="#4a2f12",
    )

    ball_angle = math.radians(-angle)
    ball_radius = radius - 18
    ball_x = cx + math.cos(ball_angle) * ball_radius
    ball_y = cy - math.sin(ball_angle) * ball_radius
    canvas.create_oval(
        ball_x - 7, ball_y - 7,
        ball_x + 7, ball_y + 7,
        fill="#f8f8f0", outline="#777777",
    )


def SetGoalToEvens():
    """
    Sets the selected bet global variable to the respective bet test function.
    """
    global selected, selectedBet
    selected = TestEvens
    selectedBet = TestEvens
    DisplayMessage("Bet selected: evens")


def SetGoalToOdds():
    """
    Sets the selected bet global variable to the respective bet test function.
    """
    global selected, selectedBet
    selected = TestOdds
    selectedBet = TestOdds
    DisplayMessage("Bet selected: odds")


def SetGoalToReds():
    """
    Sets the selected bet global variable to the respective bet test function.
    """
    global selected, selectedBet
    selected = TestReds
    selectedBet = TestReds
    DisplayMessage("Bet selected: reds")


def SetGoalToBlacks():
    """
    Sets the selected bet global variable to the respective bet test function.
    """
    global selected, selectedBet
    selected = TestBlacks
    selectedBet = TestBlacks
    DisplayMessage("Bet selected: blacks")


def TestEvens(result):
    """
    The “result” parameter should be an integer representing which slot was chosen after spinning.
    Evaluates whether the value of “result” constitutes a win or loss.
    Returns the multiplier of the win if a win is evaluated or 0 if a loss is evaluated.
    """
    return 1 if isinstance(result, int) and result != 0 and result % 2 == 0 else 0


def TestOdds(result):
    """
    The “result” parameter should be an integer representing which slot was chosen after spinning.
    Evaluates whether the value of “result” constitutes a win or loss.
    Returns the multiplier of the win if a win is evaluated or 0 if a loss is evaluated.
    """
    return 1 if isinstance(result, int) and result != 0 and result % 2 == 1 else 0


def TestReds(result):
    """
    The “result” parameter should be an integer representing which slot was chosen after spinning.
    Evaluates whether the value of “result” constitutes a win or loss.
    Returns the multiplier of the win if a win is evaluated or 0 if a loss is evaluated.
    """
    return 1 if isinstance(result, int) and result in RED_NUMBERS else 0


def TestBlacks(result):
    """
    The “result” parameter should be an integer representing which slot was chosen after spinning.
    Evaluates whether the value of “result” constitutes a win or loss.
    Returns the multiplier of the win if a win is evaluated or 0 if a loss is evaluated.
    """
    return (
        1
        if isinstance(result, int) and result != 0 and result not in RED_NUMBERS
        else 0
    )


def DisplayMessage(message):
    """
    The message parameter should be a string.
    Changes the text of the message text box to the string in the message parameter.
    """
    if not isinstance(message, str):
        message = str(message)

    widget = globals().get("messageText")
    if widget is None:
        return

    if hasattr(widget, "set"):
        widget.set(message)
    elif hasattr(widget, "config"):
        try:
            widget.config(text=message)
        except tk.TclError:
            try:
                widget.delete("1.0", "end")
                widget.insert("1.0", message)
            except tk.TclError:
                pass


def UpdateCashDisplay():
    if cashLabel is not None:
        try:
            cashLabel.config(text="Cash: %d" % cash)
        except tk.TclError:
            pass


def RestartGame():
    """
    Resets the value of the player's cash global variable to the starting amount.
    """
    global cash
    cash = startingCash
    UpdateCashDisplay()


def _update_bet(*_args):
    global bet
    if betEntry is None:
        return
    try:
        value = betEntry.get()
        bet = int(value)
    except (tk.TclError, ValueError):
        pass


def Main():
    """
    Initializes the Tkinter root object and constructs the GUI and the menu with buttons to execute the SetGoalToX, Spin, and RestartGame functions in the right third of the screen. The menu also includes an interface to change the bet amount. Also, creates the message text box below where the roulette wheel sits. The message text box is used to notify the player (e.g. when the wheel is spinning, they have won or lost a bet, lost and restarted the game).
    Calls DrawWheel(0) to draw the roulette wheel at its default rotation.
    Calls the .mainloop() function on the root variable to enter the runtime loop and keep the program running.
    """
    global root, canvas, messageText, cashLabel, betEntry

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

    cashLabel = ttk.Label(menu, text="Cash: %d" % cash, font=("TkDefaultFont", 12))
    cashLabel.pack(pady=5)

    ttk.Label(menu, text="Choose a bet:").pack(pady=(15, 5))
    betVariable = tk.StringVar(value=str(bet))
    betEntry = tk.Entry(menu, textvariable=betVariable, width=10)
    betEntry.pack()
    betVariable.trace_add("write", _update_bet)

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