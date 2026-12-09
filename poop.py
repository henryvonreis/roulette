import math
import random
import time
import tkinter as tk
from tkinter import ttk


STARTING_CASH = 100
INITIAL_BET = 10

SPIN_DURATION = 5.5     # Seconds the spin animation lasts.
FRAME_DELAY_MS = 16     # Roughly 60 frames per second.
BALL_DROP_POINT = 0.70  # Fraction of the spin after which the ball drops off the track into a pocket.

cash = STARTING_CASH
selectedBet = None
spinResult = 0
spinning = False        # True while the spin animation is running (blocks double spins).

wheelAngle = 0          # Current rotation of the wheel, in degrees (counter-clockwise).
ballRest = None         # Angle of the resting ball relative to the wheel, or None if there is no ball.
highlightIndex = None   # Index in POCKETS of the winning pocket to highlight, or None.
afterId = None          # Id of the pending root.after call for the animation.

root = None
canvas = None
# The following variables are objects that represent the text that is displayed in the their respective labels.
messageText = None
cashDisplayText = None
resultText = None
# An object that represents the value in the bet entry box.
betField = None
# An object that represents which bet button is currently selected.
betChoice = None
resultLabel = None
controls = []           # Widgets that are disabled while the wheel is spinning.


RED_NUMBERS = {
    1, 3, 5, 7, 9, 12, 14, 16, 18,
    19, 21, 23, 25, 27, 30, 32, 34, 36,
}

# The order of the pockets around a real (European) roulette wheel.
POCKETS = [
    0, 32, 15, 19, 4, 21, 2, 25, 17, 34, 6, 27, 13, 36, 11, 30, 8, 23, 10, 5, 24, 16, 33,
    1, 20, 14, 31, 9, 22, 18, 29, 7, 28, 12, 35, 3, 26,
]
SLOT_ANGLE = 360 / len(POCKETS)


def NumberColor(number):
    """
    Returns the color name ("green", "red" or "black") of the given roulette number.
    """
    if number == 0:
        return "green"
    return "red" if number in RED_NUMBERS else "black"


COLOR_HEX = {"green": "#17733a", "red": "#c62828", "black": "#202020"}


def WheelRadius():
    """
    Returns the radius, in pixels, of the pocket ring of the wheel.
    """
    width = int(canvas.cget("width"))
    height = int(canvas.cget("height"))
    return min(width, height) // 2 - 45


def ReadBet():
    """
    Returns the bet entered by the player as an integer, or None if the entry is not a whole number.
    """
    try:
        return int(betField.get())
    except (ValueError, tk.TclError):
        return None


def SetControlsEnabled(enabled):
    """
    Enables or disables the buttons and the bet entry (they are locked while the wheel is spinning).
    """
    for widget in controls:
        widget.state(["!disabled"] if enabled else ["disabled"])


def Spin():
    """
    Executes the following spin procedure:
    Checks that the bet is a valid whole number greater than zero, that it is not greater than the player's cash, and that a bet type is selected. Otherwise, notifies the player and returns.
    Generates a random integer between 0 and 36 and assigns it to the "spinResult" variable.
    Starts an animation (driven by root.after so the window stays responsive) in which the wheel spins one way, a ball rolls around the edge the other way, and then drops into the pocket corresponding with the value of "spinResult".
    When the animation ends, FinishSpin is called to pay out or take the bet.
    """
    global spinResult, spinning, ballRest, highlightIndex, afterId

    if spinning:
        return

    bet = ReadBet()

    if bet is None:
        messageText.set("Please enter a whole number for your bet.")
        return

    if bet <= 0:
        messageText.set("Please choose a bet greater than zero.")
        return

    if bet > cash:
        messageText.set("Please choose a bet that is not greater than the amount of cash you currently have.")
        return

    if selectedBet is None:
        messageText.set("Please select a bet before spinning the wheel.")
        return

    spinResult = random.randint(0, 36)
    spinning = True
    ballRest = None
    highlightIndex = None
    SetControlsEnabled(False)

    messageText.set("The wheel is spinning...")
    resultText.set("Spinning...")
    resultLabel.config(bg="#444444")

    # Where the ball has to end up, measured relative to the wheel (the centre of the winning pocket).
    targetRel = ((POCKETS.index(spinResult) + 0.5) * SLOT_ANGLE) % 360
    relStart = random.uniform(0, 360)

    state = {
        "start": time.monotonic(),
        "wheelStart": wheelAngle,
        "wheelTotal": random.uniform(540, 900),                   # The wheel turns counter-clockwise...
        "relStart": relStart,
        "relEnd": targetRel - 360 * random.randint(5, 7),         # ...and the ball laps it clockwise, finishing exactly on the pocket.
        "bet": bet,
    }
    AnimateSpin(state)


def AnimateSpin(state):
    """
    Draws one frame of the spin animation and schedules the next one.
    Both the wheel and the ball slow down smoothly. The ball rides on the outer track until BALL_DROP_POINT, then drops into the pocket with a small bounce.
    Because the ball's position is computed relative to the wheel, it always finishes in the winning pocket.
    """
    global wheelAngle, afterId

    u = min((time.monotonic() - state["start"]) / SPIN_DURATION, 1.0)
    ease = 1 - (1 - u) ** 2     # Ease-out: fast at first, then slows to a stop.

    angle = state["wheelStart"] + state["wheelTotal"] * ease
    rel = state["relStart"] + (state["relEnd"] - state["relStart"]) * ease

    radius = WheelRadius()
    trackRadius = radius * 0.93
    pocketRadius = radius * 0.80

    if u < BALL_DROP_POINT:
        ballRadius = trackRadius
    else:
        s = (u - BALL_DROP_POINT) / (1 - BALL_DROP_POINT)
        ballRadius = trackRadius + (pocketRadius - trackRadius) * (1 - (1 - s) ** 2)
        ballRadius += 9 * math.sin(s * math.pi * 3) * (1 - s) ** 1.5    # Little bounces as it settles.

    wheelAngle = angle % 360
    DrawWheel(angle, ball=(angle + rel, ballRadius))

    if u < 1.0:
        afterId = root.after(FRAME_DELAY_MS, AnimateSpin, state)
    else:
        afterId = None
        FinishSpin(state["bet"], rel % 360)


def FinishSpin(bet, restingRel):
    """
    Called when the animation ends. Leaves the ball resting in the winning pocket, highlights that pocket, then:
    Calls the test function specified by the global selected bet variable.
    If the result of the test function is more than 0, then use the result as the win multiplier and add the product of it and the bet amount to the player's cash.
    Otherwise, subtract the bet amount from the player's cash. If the player's cash is now 0, notify the player that they have lost the game and call RestartGame.
    """
    global spinning, ballRest, highlightIndex

    ballRest = restingRel
    highlightIndex = POCKETS.index(spinResult)
    DrawWheel(wheelAngle)

    color = NumberColor(spinResult)
    resultText.set(f"{spinResult} {color}")
    resultLabel.config(bg=COLOR_HEX[color] if color != "black" else "#000000")

    betResult = selectedBet(spinResult)

    if betResult > 0:   # Win condition.
        SetCash(cash + bet * betResult)

        messageText.set(f"You won {bet * betResult}! The wheel landed on {spinResult} ({color}). Cash: {cash}")
    else:               # Lose condition.
        SetCash(cash - bet)

        if cash == 0:
            messageText.set(f"You have lost the game. The wheel landed on {spinResult} ({color}). Your cash has been reset to {STARTING_CASH}.")

            RestartGame(keepMessage=True)
        else:
            messageText.set(f"You lost the bet. The wheel landed on {spinResult} ({color}). Cash: {cash}")

    spinning = False
    SetControlsEnabled(True)


def DrawWheel(angle, ball=None):
    """
    Draws a roulette wheel graphic, centered, in the left two thirds of the window, rotated by an angle (in degrees, counter-clockwise) specified by the angle parameter.
    The optional ball parameter is a tuple (absolute angle in degrees, distance from centre in pixels) for where to draw the ball.
    If it is omitted, the ball is drawn resting in the last winning pocket (if there is one).
    """
    canvas.delete("all")
    width = int(canvas.cget("width"))
    height = int(canvas.cget("height"))
    cx = width // 2
    cy = height // 2
    radius = WheelRadius()

    # Wooden bowl and the track the ball rolls on.
    canvas.create_oval(
        cx - radius - 14, cy - radius - 14,
        cx + radius + 14, cy + radius + 14,
        fill="#5a3609", outline="#d9b382", width=4,
    )
    canvas.create_oval(
        cx - radius, cy - radius,
        cx + radius, cy + radius,
        fill="#2b1a08", outline="#8a6a3a", width=2,
    )

    # Pockets.
    pocketRadius = radius * 0.86
    for index, number in enumerate(POCKETS):
        start_angle = angle + index * SLOT_ANGLE
        canvas.create_arc(
            cx - pocketRadius, cy - pocketRadius,
            cx + pocketRadius, cy + pocketRadius,
            start=start_angle, extent=SLOT_ANGLE,
            fill=COLOR_HEX[NumberColor(number)], outline="#d9b382", width=1,
        )

    # Numbers.
    for index, number in enumerate(POCKETS):
        middle = math.radians(angle + (index + 0.5) * SLOT_ANGLE)
        canvas.create_text(
            cx + math.cos(middle) * radius * 0.67,
            cy - math.sin(middle) * radius * 0.67,
            text=str(number), fill="white", font=("TkDefaultFont", 9, "bold"),
        )

    # Highlight the winning pocket.
    if highlightIndex is not None:
        canvas.create_arc(
            cx - pocketRadius, cy - pocketRadius,
            cx + pocketRadius, cy + pocketRadius,
            start=angle + highlightIndex * SLOT_ANGLE, extent=SLOT_ANGLE,
            style="arc", outline="#ffd54a", width=4,
        )

    # Centre hub with four spokes so the rotation is visible.
    canvas.create_oval(
        cx - radius * 0.5, cy - radius * 0.5,
        cx + radius * 0.5, cy + radius * 0.5,
        fill="#b58a55", outline="#d9b382", width=3,
    )
    canvas.create_oval(
        cx - radius * 0.3, cy - radius * 0.3,
        cx + radius * 0.3, cy + radius * 0.3,
        fill="#8c6a3c", outline="#d9b382", width=2,
    )
    for spoke in range(4):
        spokeAngle = math.radians(angle + spoke * 90)
        canvas.create_line(
            cx, cy,
            cx + math.cos(spokeAngle) * radius * 0.46,
            cy - math.sin(spokeAngle) * radius * 0.46,
            fill="#4a2f12", width=5, capstyle="round",
        )
    canvas.create_oval(
        cx - 10, cy - 10, cx + 10, cy + 10,
        fill="#d9b382", outline="#4a2f12", width=2,
    )

    # Ball.
    if ball is None and ballRest is not None:
        ball = (angle + ballRest, radius * 0.80)

    if ball is not None:
        ballAngle = math.radians(ball[0])
        ball_x = cx + math.cos(ballAngle) * ball[1]
        ball_y = cy - math.sin(ballAngle) * ball[1]

        canvas.create_oval(                                         # Shadow.
            ball_x - 6, ball_y - 4,
            ball_x + 10, ball_y + 12,
            fill="#000000", outline="", stipple="gray50",
        )
        canvas.create_oval(
            ball_x - 8, ball_y - 8,
            ball_x + 8, ball_y + 8,
            fill="#f8f8f0", outline="#777777",
        )
        canvas.create_oval(                                         # Shine.
            ball_x - 4, ball_y - 5,
            ball_x, ball_y - 1,
            fill="#ffffff", outline="",
        )


"""     Description of the SetGoalToX functions.
Sets the selected bet global variable to the respective bet test function.
"""


def SetGoalToEvens():
    global selectedBet

    selectedBet = TestEvens
    betChoice.set("evens")

    messageText.set("Bet selected: evens")


def SetGoalToOdds():
    global selectedBet

    selectedBet = TestOdds
    betChoice.set("odds")

    messageText.set("Bet selected: odds")


def SetGoalToReds():
    global selectedBet

    selectedBet = TestReds
    betChoice.set("reds")

    messageText.set("Bet selected: reds")


def SetGoalToBlacks():
    global selectedBet

    selectedBet = TestBlacks
    betChoice.set("blacks")

    messageText.set("Bet selected: blacks")


"""     Description of the TestX functions.
The "result" parameter should be an integer representing which slot was chosen after spinning.
Evaluates whether the value of "result" constitutes a win or loss.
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


def RestartGame(keepMessage=False):
    """
    Resets the values of necessary game variables to their initial values:
    resets the value of the player's cash global variable to the starting amount.
    Unless keepMessage is True (used when the game was just lost), also shows a restart message.
    """
    if spinning:
        return

    SetCash(STARTING_CASH)

    if not keepMessage:
        messageText.set(f"Game restarted. Cash: {STARTING_CASH}")


def OnClose():
    """
    Cancels any running animation before closing the window, so no callbacks fire on a destroyed window.
    """
    if afterId is not None:
        root.after_cancel(afterId)

    root.destroy()


def Main():
    """
    Initializes the Tkinter root object and constructs the GUI: the roulette wheel on the left and, on the right, a menu with the bet amount, bet type buttons, and buttons to execute the Spin and RestartGame functions. Also creates the message text box below where the roulette wheel sits. The message text box is used to notify the player (e.g. when the wheel is spinning, they have won or lost a bet, lost and restarted the game).
    Calls DrawWheel(0) to draw the roulette wheel at its default rotation.
    Calls the .mainloop() function on the root variable to enter the runtime loop and keep the program running.
    """
    global root, canvas, messageText, cashDisplayText, resultText, betField, betChoice, resultLabel

    root = tk.Tk()
    root.title("Roulette")
    root.geometry("900x650")
    root.resizable(False, False)
    root.protocol("WM_DELETE_WINDOW", OnClose)

    messageText = tk.StringVar(value="Select a bet and spin!")

    # The message bar is packed first so it always keeps its space at the bottom of the window.
    message_label = ttk.Label(
        root,
        textvariable=messageText,
        anchor="center",
        padding=(10, 8),
        font=("TkDefaultFont", 11),
    )
    message_label.pack(side="bottom", fill="x")

    main_frame = ttk.Frame(root)
    main_frame.pack(side="top", fill="both", expand=True)

    canvas = tk.Canvas(main_frame, width=600, height=600, bg="#0b5d2a", highlightthickness=0)
    canvas.pack(side="left")

    menu = ttk.Frame(main_frame, padding=20)
    menu.pack(side="right", fill="both", expand=True)

    ttk.Label(menu, text="Roulette", font=("TkDefaultFont", 20, "bold")).pack(pady=(5, 15))

    cashDisplayText = tk.StringVar(value=f"Cash: {cash}")
    ttk.Label(menu, textvariable=cashDisplayText, font=("TkDefaultFont", 14)).pack(pady=5)

    resultText = tk.StringVar(value="No spin yet")
    resultLabel = tk.Label(
        menu, textvariable=resultText, font=("TkDefaultFont", 13, "bold"),
        bg="#444444", fg="white", width=16, pady=6,
    )
    resultLabel.pack(pady=(10, 5))

    ttk.Label(menu, text="Choose a bet amount:").pack(pady=(15, 5))

    betField = tk.StringVar(value=str(INITIAL_BET))
    betEntry = ttk.Spinbox(menu, from_=1, to=1000000, textvariable=betField, width=10, justify="center")
    betEntry.pack()

    ttk.Label(menu, text="Choose a result:").pack(pady=(15, 5))

    betChoice = tk.StringVar(value="")
    controls.append(betEntry)
    for label, value, command in (
        ("Evens", "evens", SetGoalToEvens),
        ("Odds", "odds", SetGoalToOdds),
        ("Reds", "reds", SetGoalToReds),
        ("Blacks", "blacks", SetGoalToBlacks),
    ):
        button = ttk.Radiobutton(menu, text=label, value=value, variable=betChoice, command=command, style="Toolbutton")
        button.pack(fill="x", pady=2, ipady=3)
        controls.append(button)

    spinButton = ttk.Button(menu, text="Spin", command=Spin)
    spinButton.pack(fill="x", pady=(20, 2), ipady=6)
    restartButton = ttk.Button(menu, text="Restart Game", command=RestartGame)
    restartButton.pack(fill="x", pady=2, ipady=3)
    controls.extend([spinButton, restartButton])

    DrawWheel(0)
    root.mainloop()


if __name__ == "__main__":
    Main()
