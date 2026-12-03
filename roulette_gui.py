#!/usr/bin/env python3
"""European Roulette with an animated spinning wheel (tkinter, standard library only)."""
#Comment 3 addition.
import math
import random
import time
import tkinter as tk
from tkinter import messagebox

# Real European wheel order, clockwise from the zero
WHEEL = [0, 32, 15, 19, 4, 21, 2, 25, 17, 34, 6, 27, 13, 36, 11, 30, 8, 23, 10,
         5, 24, 16, 33, 1, 20, 14, 31, 9, 22, 18, 29, 7, 28, 12, 35, 3, 26]
STEP = 360 / len(WHEEL)
RED = {1, 3, 5, 7, 9, 12, 14, 16, 18, 19, 21, 23, 25, 27, 30, 32, 34, 36}
COLORS = {"red": "#c0392b", "black": "#1b1b1b", "green": "#0b7a35"}
START_BALANCE = 9000
SIZE = 500
CX = CY = SIZE // 2
R_RIM = 240
R_TRACK = 214
R_OUT = 196
R_IN = 132
R_TEXT = 166
R_BALL_REST = 181

# key: (label, payout multiplier, win test)
BETS = {
    "red": ("Red", 1, lambda r: r in RED),
    "black": ("Black", 1, lambda r: r != 0 and r not in RED),
    "even": ("Even", 1, lambda r: r != 0 and r % 2 == 0),
    "odd": ("Odd", 1, lambda r: r % 2 == 1),
    "low": ("Low 1-18", 1, lambda r: 1 <= r <= 18),
    "high": ("High 19-36", 1, lambda r: 19 <= r <= 36),
    "dozen1": ("1st Dozen (1-12)", 2, lambda r: 1 <= r <= 12),
    "dozen2": ("2nd Dozen (13-24)", 2, lambda r: 13 <= r <= 24),
    "dozen3": ("3rd Dozen (25-36)", 2, lambda r: 25 <= r <= 36),
    "col1": ("Column 1", 2, lambda r: r != 0 and r % 3 == 1),
    "col2": ("Column 2", 2, lambda r: r != 0 and r % 3 == 2),
    "col3": ("Column 3", 2, lambda r: r != 0 and r % 3 == 0),
}


def color_of(n):
    if n == 0:
        return "green"
    return "red" if n in RED else "black"


def oval(state, r, **kwargs):
    canvas = state["canvas"]
    return canvas.create_oval(CX - r, CY - r, CX + r, CY + r, **kwargs)


def polar(r, deg):
    angle = math.radians(deg)
    return CX + r * math.cos(angle), CY - r * math.sin(angle)


def update_labels(state):
    state["balance_var"].set(f"Balance: ${state['balance']}")
    for widget in state["history_frame"].winfo_children():
        widget.destroy()
    for number in state["history"][-12:]:
        tk.Label(state["history_frame"], text=str(number), width=3,
                 bg=COLORS[color_of(number)], fg="white",
                 font=("Helvetica", 10, "bold")).pack(side="left", padx=1)


def draw_static(state):
    canvas = state["canvas"]
    oval(state, R_RIM, fill="#4a2c12", outline="#2b1607", width=3)
    oval(state, R_RIM - 10, fill="#6b4220", outline="")
    oval(state, R_TRACK + 10, fill="#2b2b2b", outline="#b8860b", width=2)
    oval(state, R_OUT + 4, fill="#d4af37", outline="")
    x, y = CX, CY - R_RIM + 2
    canvas.create_polygon(x - 10, y - 12, x + 10, y - 12, x, y + 16,
                          fill="#ffd700", outline="#7a5c00", width=2, tags="pointer")


def draw_wheel(state):
    canvas = state["canvas"]
    canvas.delete("wheel")

    for index, number in enumerate(WHEEL):
        center = state["angle"] + index * STEP
        canvas.create_arc(CX - R_OUT, CY - R_OUT, CX + R_OUT, CY + R_OUT,
                          start=center - STEP / 2, extent=STEP, style="pieslice",
                          fill=COLORS[color_of(number)], outline="#d4af37", width=1,
                          tags="wheel")

    base = oval(state, R_IN, fill="#3a1f0c", outline="#d4af37", width=2)
    canvas.addtag_withtag("wheel", base)
    hub = oval(state, R_IN - 22, fill="#5c3a1c", outline="#d4af37", width=2)
    hub2 = oval(state, 34, fill="#d4af37", outline="#7a5c00", width=2)
    canvas.addtag_withtag("wheel", hub)
    canvas.addtag_withtag("wheel", hub2)

    for spoke in range(4):
        angle = state["angle"] + spoke * 90
        x1, y1 = polar(34, angle)
        x2, y2 = polar(R_IN - 22, angle)
        canvas.create_line(x1, y1, x2, y2, fill="#d4af37", width=4, tags="wheel")
        kx, ky = polar(R_IN - 22, angle)
        canvas.create_oval(kx - 6, ky - 6, kx + 6, ky + 6, fill="#d4af37",
                           outline="#7a5c00", tags="wheel")

    for index, number in enumerate(WHEEL):
        center = state["angle"] + index * STEP
        x, y = polar(R_TEXT, center)
        kwargs = dict(text=str(number), fill="white",
                      font=("Helvetica", 10, "bold"), tags="wheel")
        if state["can_rotate_text"]:
            kwargs["angle"] = center - 90
        canvas.create_text(x, y, **kwargs)

    if state["highlight"] is not None:
        center = state["angle"] + state["highlight"] * STEP
        canvas.create_arc(CX - R_OUT, CY - R_OUT, CX + R_OUT, CY + R_OUT,
                          start=center - STEP / 2, extent=STEP, style="arc",
                          outline="#ffffff", width=4, tags="wheel")

    canvas.delete("ball")
    if state["ball_visible"]:
        bx, by = polar(state["ball_radius"], state["ball_angle"])
        canvas.create_oval(bx - 7, by - 7, bx + 7, by + 7, fill="#f5f5f5",
                           outline="#888", width=1, tags="ball")
        canvas.create_oval(bx - 4, by - 5, bx - 1, by - 2, fill="white",
                           outline="", tags="ball")
    canvas.tag_raise("pointer")


def set_controls(state, enabled):
    control_state = "normal" if enabled else "disabled"
    state["spin_btn"].config(state=control_state)
    state["reset_btn"].config(state=control_state)
    state["wager_spin"].config(state=control_state)
    state["num_spin"].config(state=control_state)
    for button in state["bet_buttons"]:
        button.config(state=control_state)


def current_bet(state):
    key = state["bet_var"].get()
    if key == "num":
        try:
            number = int(state["num_var"].get())
        except ValueError:
            raise ValueError("Pick a number from 0 to 36.")
        if not 0 <= number <= 36:
            raise ValueError("Pick a number from 0 to 36.")
        return f"number {number}", 35, (lambda result, number=number: result == number)
    label, payout, test = BETS[key]
    return label, payout, test


def finish_spin(state):
    state["angle"] = 90 - state["result_idx"] * STEP
    state["ball_angle"] = 90
    state["ball_radius"] = R_BALL_REST
    state["highlight"] = state["result_idx"]
    draw_wheel(state)

    description, payout, test, wager = state["bet"]
    number = state["result"]
    heading = f"{number} {color_of(number).upper()}"
    if test(number):
        win = wager * payout
        state["balance"] += win
        state["result_var"].set(f"{heading} - You win ${win} on {description}!")
    else:
        state["balance"] -= wager
        state["result_var"].set(f"{heading} - You lose ${wager} on {description}.")

    state["history"].append(number)
    update_labels(state)
    state["spinning"] = False
    set_controls(state, True)

    if state["balance"] <= 0:
        messagebox.showinfo("Game over", "You're out of money! Starting a new game.")
        reset_game(state)


def animate(state):
    elapsed = min(1.0, (time.time() - state["t0"]) / state["duration"])
    ease = 1 - (1 - elapsed) ** 3

    state["angle"] = state["a0"] - state["total_wheel"] * ease
    state["ball_angle"] = 90 - state["total_ball"] * (1 - ease)

    if elapsed < 0.7:
        state["ball_radius"] = R_TRACK
    else:
        smooth = (elapsed - 0.7) / 0.3
        smooth = smooth * smooth * (3 - 2 * smooth)
        state["ball_radius"] = R_TRACK - (R_TRACK - R_BALL_REST) * smooth
        if elapsed < 1.0:
            state["ball_radius"] += math.sin(elapsed * 90) * 4 * (1 - smooth)

    draw_wheel(state)
    if elapsed < 1.0:
        state["root"].after(16, lambda: animate(state))
    else:
        finish_spin(state)


def spin(state):
    if state["spinning"]:
        return
    try:
        description, payout, test = current_bet(state)
        wager = int(state["wager_var"].get())
    except ValueError as error:
        message = str(error)
        if "invalid literal" in message:
            message = "Enter a whole-dollar wager."
        messagebox.showwarning("Check your bet", message)
        return

    if wager < 1 or wager > state["balance"]:
        messagebox.showwarning(
            "Check your bet",
            f"Your wager must be between $1 and ${state['balance']}."
        )
        return

    state["bet"] = (description, payout, test, wager)
    state["spinning"] = True
    set_controls(state, False)
    state["highlight"] = None
    state["result_var"].set("No more bets... spinning!")

    state["result"] = random.randint(0, 36)
    state["result_idx"] = WHEEL.index(state["result"])

    target = 90 - state["result_idx"] * STEP
    state["a0"] = state["angle"]
    state["total_wheel"] = 4 * 360 + ((state["a0"] - target) % 360)
    state["total_ball"] = 7 * 360
    state["duration"] = 6.0
    state["t0"] = time.time()
    state["ball_visible"] = True
    animate(state)


def reset_game(state):
    if state["spinning"]:
        return
    state["balance"] = START_BALANCE
    state["history"].clear()
    state["highlight"] = None
    state["ball_visible"] = False
    state["result_var"].set("Place your bet and spin!")
    update_labels(state)
    draw_wheel(state)


def build_ui(root, state):
    left = tk.Frame(root, bg="#0e3b24")
    left.grid(row=0, column=0, padx=12, pady=12)
    right = tk.Frame(root, bg="#0e3b24")
    right.grid(row=0, column=1, padx=(0, 12), pady=12, sticky="n")

    state["canvas"] = tk.Canvas(left, width=SIZE, height=SIZE,
                                bg="#0e3b24", highlightthickness=0)
    state["canvas"].pack()

    state["result_var"] = tk.StringVar(value="Place your bet and spin!")
    tk.Label(left, textvariable=state["result_var"], bg="#0e3b24", fg="white",
             font=("Helvetica", 14, "bold"), wraplength=480).pack(pady=(8, 0))

    state["history_frame"] = tk.Frame(left, bg="#0e3b24")
    state["history_frame"].pack(pady=6)

    state["balance_var"] = tk.StringVar()
    tk.Label(right, textvariable=state["balance_var"], bg="#0e3b24", fg="#ffd700",
             font=("Helvetica", 20, "bold")).pack(pady=(0, 8))

    tk.Label(right, text="Choose your bet", bg="#0e3b24", fg="white",
             font=("Helvetica", 12, "bold")).pack()

    state["bet_var"] = tk.StringVar(value="red")
    state["bet_buttons"] = []
    grid = tk.Frame(right, bg="#0e3b24")
    grid.pack(pady=4)

    layout = [["red", "black"], ["even", "odd"], ["low", "high"],
              ["dozen1", "dozen2", "dozen3"], ["col1", "col2", "col3"]]
    for row_index, row in enumerate(layout):
        for column_index, key in enumerate(row):
            label = BETS[key][0]
            span = 6 // len(row)
            button = tk.Radiobutton(
                grid, text=label, variable=state["bet_var"], value=key,
                indicatoron=False, width=9 if len(row) == 2 else 6,
                wraplength=70, font=("Helvetica", 9, "bold"),
                selectcolor="#ffd700", bg="#1d6b43", fg="white",
                activebackground="#2a8a58", pady=4)
            button.grid(row=row_index, column=column_index * span,
                        columnspan=span, padx=2, pady=2, sticky="ew")
            state["bet_buttons"].append(button)

    number_row = tk.Frame(right, bg="#0e3b24")
    number_row.pack(pady=6)
    number_button = tk.Radiobutton(
        number_row, text="Number:", variable=state["bet_var"], value="num",
        indicatoron=False, width=9, font=("Helvetica", 9, "bold"),
        selectcolor="#ffd700", bg="#1d6b43", fg="white",
        activebackground="#2a8a58")
    number_button.pack(side="left", padx=2)
    state["bet_buttons"].append(number_button)

    state["num_var"] = tk.StringVar(value="17")
    state["num_spin"] = tk.Spinbox(
        number_row, from_=0, to=36, width=4, textvariable=state["num_var"],
        command=lambda: state["bet_var"].set("num"))
    state["num_spin"].pack(side="left", padx=2)
    state["num_spin"].bind("<Key>", lambda event: state["bet_var"].set("num"))

    tk.Label(right, text="Payouts: number 35:1 · dozen/column 2:1 · others 1:1",
             bg="#0e3b24", fg="#a7d4bb", font=("Helvetica", 8)).pack()

    wager_row = tk.Frame(right, bg="#0e3b24")
    wager_row.pack(pady=(12, 4))
    tk.Label(wager_row, text="Wager $", bg="#0e3b24", fg="white",
             font=("Helvetica", 12)).pack(side="left")
    state["wager_var"] = tk.StringVar(value="10")
    state["wager_spin"] = tk.Spinbox(
        wager_row, from_=1, to=1_000_000, width=7,
        textvariable=state["wager_var"], font=("Helvetica", 12))
    state["wager_spin"].pack(side="left")

    state["spin_btn"] = tk.Button(
        right, text="SPIN", command=lambda: spin(state),
        font=("Helvetica", 16, "bold"), bg="#ffd700",
        activebackground="#ffe44d", width=12, pady=6)
    state["spin_btn"].pack(pady=10)

    state["reset_btn"] = tk.Button(
        right, text="New game", command=lambda: reset_game(state))
    state["reset_btn"].pack()


def main():
    root = tk.Tk()
    root.title("Python Roulette")
    root.configure(bg="#0e3b24")
    root.resizable(False, False)

    state = {
        "root": root,
        "balance": START_BALANCE,
        "angle": 90.0,
        "ball_angle": 90.0,
        "ball_radius": R_TRACK,
        "ball_visible": False,
        "highlight": None,
        "spinning": False,
        "history": [],
        "can_rotate_text": True,
    }

    try:
        test_canvas = tk.Canvas(root)
        test_canvas.create_text(0, 0, text="x", angle=10)
        test_canvas.destroy()
    except tk.TclError:
        state["can_rotate_text"] = False

    build_ui(root, state)
    draw_static(state)
    draw_wheel(state)
    update_labels(state)
    root.mainloop()


if __name__ == "__main__":
    main()
