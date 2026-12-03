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


class RouletteApp:
    SIZE = 500
    CX = CY = SIZE // 2
    R_RIM = 240        # outer wooden rim
    R_TRACK = 214      # ball track
    R_OUT = 196        # outer edge of pockets
    R_IN = 132         # inner edge of pockets
    R_TEXT = 166       # where the numbers sit
    R_BALL_REST = 181  # where the ball sits in a pocket

    def __init__(self, root):
        self.root = root
        root.title("Python Roulette")
        root.configure(bg="#0e3b24")
        root.resizable(False, False)

        self.balance = START_BALANCE
        self.angle = 90.0           # rotation of the wheel (degrees)
        self.ball_angle = 90.0
        self.ball_radius = self.R_TRACK
        self.ball_visible = False
        self.highlight = None       # index of the winning pocket
        self.spinning = False
        self.history = []

        # Check whether this Tk supports rotated text (Tk 8.6+)
        self.can_rotate_text = True
        try:
            t = tk.Canvas(root)
            t.create_text(0, 0, text="x", angle=10)
            t.destroy()
        except tk.TclError:
            self.can_rotate_text = False

        self._build_ui()
        self._draw_static()
        self._draw_wheel()
        self._update_labels()

    # ------------------------------------------------------------------ UI
    def _build_ui(self):
        left = tk.Frame(self.root, bg="#0e3b24")
        left.grid(row=0, column=0, padx=12, pady=12)
        right = tk.Frame(self.root, bg="#0e3b24")
        right.grid(row=0, column=1, padx=(0, 12), pady=12, sticky="n")

        self.canvas = tk.Canvas(left, width=self.SIZE, height=self.SIZE,
                                bg="#0e3b24", highlightthickness=0)
        self.canvas.pack()

        self.result_var = tk.StringVar(value="Place your bet and spin!")
        tk.Label(left, textvariable=self.result_var, bg="#0e3b24", fg="white",
                 font=("Helvetica", 14, "bold"), wraplength=480).pack(pady=(8, 0))

        self.history_frame = tk.Frame(left, bg="#0e3b24")
        self.history_frame.pack(pady=6)

        self.balance_var = tk.StringVar()
        tk.Label(right, textvariable=self.balance_var, bg="#0e3b24", fg="#ffd700",
                 font=("Helvetica", 20, "bold")).pack(pady=(0, 8))

        tk.Label(right, text="Choose your bet", bg="#0e3b24", fg="white",
                 font=("Helvetica", 12, "bold")).pack()

        self.bet_var = tk.StringVar(value="red")
        self.bet_buttons = []
        grid = tk.Frame(right, bg="#0e3b24")
        grid.pack(pady=4)

        layout = [["red", "black"], ["even", "odd"], ["low", "high"],
                  ["dozen1", "dozen2", "dozen3"], ["col1", "col2", "col3"]]
        for r, row in enumerate(layout):
            for c, key in enumerate(row):
                label = BETS[key][0]
                span = 6 // len(row)
                btn = tk.Radiobutton(
                    grid, text=label, variable=self.bet_var, value=key,
                    indicatoron=False, width=9 if len(row) == 2 else 6,
                    wraplength=70, font=("Helvetica", 9, "bold"),
                    selectcolor="#ffd700", bg="#1d6b43", fg="white",
                    activebackground="#2a8a58", pady=4)
                btn.grid(row=r, column=c * span, columnspan=span,
                         padx=2, pady=2, sticky="ew")
                self.bet_buttons.append(btn)

        # Straight-up number bet
        num_row = tk.Frame(right, bg="#0e3b24")
        num_row.pack(pady=6)
        rb = tk.Radiobutton(num_row, text="Number:", variable=self.bet_var,
                            value="num", indicatoron=False, width=9,
                            font=("Helvetica", 9, "bold"), selectcolor="#ffd700",
                            bg="#1d6b43", fg="white", activebackground="#2a8a58")
        rb.pack(side="left", padx=2)
        self.bet_buttons.append(rb)
        self.num_var = tk.StringVar(value="17")
        self.num_spin = tk.Spinbox(num_row, from_=0, to=36, width=4,
                                   textvariable=self.num_var,
                                   command=lambda: self.bet_var.set("num"))
        self.num_spin.pack(side="left", padx=2)
        self.num_spin.bind("<Key>", lambda e: self.bet_var.set("num"))

        tk.Label(right, text="Payouts: number 35:1 · dozen/column 2:1 · others 1:1",
                 bg="#0e3b24", fg="#a7d4bb", font=("Helvetica", 8)).pack()

        wager_row = tk.Frame(right, bg="#0e3b24")
        wager_row.pack(pady=(12, 4))
        tk.Label(wager_row, text="Wager $", bg="#0e3b24", fg="white",
                 font=("Helvetica", 12)).pack(side="left")
        self.wager_var = tk.StringVar(value="10")
        self.wager_spin = tk.Spinbox(wager_row, from_=1, to=1_000_000, width=7,
                                     textvariable=self.wager_var,
                                     font=("Helvetica", 12))
        self.wager_spin.pack(side="left")

        self.spin_btn = tk.Button(right, text="SPIN", command=self.spin,
                                  font=("Helvetica", 16, "bold"), bg="#ffd700",
                                  activebackground="#ffe44d", width=12, pady=6)
        self.spin_btn.pack(pady=10)

        self.reset_btn = tk.Button(right, text="New game", command=self.reset)
        self.reset_btn.pack()

    def _update_labels(self):
        self.balance_var.set(f"Balance: ${self.balance}")
        for w in self.history_frame.winfo_children():
            w.destroy()
        for n in self.history[-12:]:
            tk.Label(self.history_frame, text=str(n), width=3,
                     bg=COLORS[color_of(n)], fg="white",
                     font=("Helvetica", 10, "bold")).pack(side="left", padx=1)

    # ------------------------------------------------------------- drawing
    def _oval(self, r, **kw):
        return self.canvas.create_oval(self.CX - r, self.CY - r,
                                       self.CX + r, self.CY + r, **kw)

    def _polar(self, r, deg):
        a = math.radians(deg)
        return self.CX + r * math.cos(a), self.CY - r * math.sin(a)

    def _draw_static(self):
        c = self.canvas
        self._oval(self.R_RIM, fill="#4a2c12", outline="#2b1607", width=3)
        self._oval(self.R_RIM - 10, fill="#6b4220", outline="")
        self._oval(self.R_TRACK + 10, fill="#2b2b2b", outline="#b8860b", width=2)
        self._oval(self.R_OUT + 4, fill="#d4af37", outline="")
        # Pointer marker at the top
        x, y = self.CX, self.CY - self.R_RIM + 2
        c.create_polygon(x - 10, y - 12, x + 10, y - 12, x, y + 16,
                         fill="#ffd700", outline="#7a5c00", width=2, tags="pointer")

    def _draw_wheel(self):
        c = self.canvas
        c.delete("wheel")
        cx, cy = self.CX, self.CY

        for i, n in enumerate(WHEEL):
            center = self.angle + i * STEP
            c.create_arc(cx - self.R_OUT, cy - self.R_OUT,
                         cx + self.R_OUT, cy + self.R_OUT,
                         start=center - STEP / 2, extent=STEP, style="pieslice",
                         fill=COLORS[color_of(n)], outline="#d4af37", width=1,
                         tags="wheel")

        # Inner hub covers the pie tips
        base = self._oval(self.R_IN, fill="#3a1f0c", outline="#d4af37", width=2)
        c.addtag_withtag("wheel", base)
        hub = self._oval(self.R_IN - 22, fill="#5c3a1c", outline="#d4af37", width=2)
        hub2 = self._oval(34, fill="#d4af37", outline="#7a5c00", width=2)
        c.addtag_withtag("wheel", hub)
        c.addtag_withtag("wheel", hub2)
        # Spokes on the hub
        for k in range(4):
            a = self.angle + k * 90
            x1, y1 = self._polar(34, a)
            x2, y2 = self._polar(self.R_IN - 22, a)
            c.create_line(x1, y1, x2, y2, fill="#d4af37", width=4, tags="wheel")
            kx, ky = self._polar(self.R_IN - 22, a)
            c.create_oval(kx - 6, ky - 6, kx + 6, ky + 6, fill="#d4af37",
                          outline="#7a5c00", tags="wheel")

        # Numbers
        for i, n in enumerate(WHEEL):
            center = self.angle + i * STEP
            x, y = self._polar(self.R_TEXT, center)
            kw = dict(text=str(n), fill="white", font=("Helvetica", 10, "bold"),
                      tags="wheel")
            if self.can_rotate_text:
                kw["angle"] = center - 90
            c.create_text(x, y, **kw)

        # Highlight the winning pocket
        if self.highlight is not None:
            center = self.angle + self.highlight * STEP
            c.create_arc(cx - self.R_OUT, cy - self.R_OUT,
                         cx + self.R_OUT, cy + self.R_OUT,
                         start=center - STEP / 2, extent=STEP, style="arc",
                         outline="#ffffff", width=4, tags="wheel")

        # Ball and pointer stay on top
        c.delete("ball")
        if self.ball_visible:
            bx, by = self._polar(self.ball_radius, self.ball_angle)
            c.create_oval(bx - 7, by - 7, bx + 7, by + 7, fill="#f5f5f5",
                          outline="#888", width=1, tags="ball")
            c.create_oval(bx - 4, by - 5, bx - 1, by - 2, fill="white",
                          outline="", tags="ball")
        c.tag_raise("pointer")

    # ---------------------------------------------------------------- game
    def _set_controls(self, enabled):
        state = "normal" if enabled else "disabled"
        self.spin_btn.config(state=state)
        self.reset_btn.config(state=state)
        self.wager_spin.config(state=state)
        self.num_spin.config(state=state)
        for b in self.bet_buttons:
            b.config(state=state)

    def _current_bet(self):
        key = self.bet_var.get()
        if key == "num":
            try:
                n = int(self.num_var.get())
            except ValueError:
                raise ValueError("Pick a number from 0 to 36.")
            if not 0 <= n <= 36:
                raise ValueError("Pick a number from 0 to 36.")
            return f"number {n}", 35, (lambda r, n=n: r == n)
        label, payout, test = BETS[key]
        return label, payout, test

    def spin(self):
        if self.spinning:
            return
        try:
            desc, payout, test = self._current_bet()
            wager = int(self.wager_var.get())
        except ValueError as e:
            msg = str(e)
            if "invalid literal" in msg:
                msg = "Enter a whole-dollar wager."
            messagebox.showwarning("Check your bet", msg)
            return
        if wager < 1 or wager > self.balance:
            messagebox.showwarning("Check your bet",
                                   f"Your wager must be between $1 and ${self.balance}.")
            return

        self.bet = (desc, payout, test, wager)
        self.spinning = True
        self._set_controls(False)
        self.highlight = None
        self.result_var.set("No more bets... spinning!")

        self.result = random.randint(0, 36)
        idx = WHEEL.index(self.result)
        self.result_idx = idx

        # Wheel turns clockwise (angle decreases) and stops with the winning
        # pocket under the pointer at the top (90 degrees).
        target = 90 - idx * STEP
        self.a0 = self.angle
        self.total_wheel = 4 * 360 + ((self.a0 - target) % 360)
        # Ball circles the other way and ends at the top, too.
        self.total_ball = 7 * 360
        self.duration = 6.0
        self.t0 = time.time()
        self.ball_visible = True
        self._animate()

    def _animate(self):
        t = min(1.0, (time.time() - self.t0) / self.duration)
        e = 1 - (1 - t) ** 3  # ease-out: fast start, slow finish

        self.angle = self.a0 - self.total_wheel * e
        self.ball_angle = 90 - self.total_ball * (1 - e)

        # Ball stays on the rim track, then drops into the pockets
        if t < 0.7:
            self.ball_radius = self.R_TRACK
        else:
            k = (t - 0.7) / 0.3
            k = k * k * (3 - 2 * k)  # smoothstep
            self.ball_radius = self.R_TRACK - (self.R_TRACK - self.R_BALL_REST) * k
            # Little rattle as it settles
            if t < 1.0:
                self.ball_radius += math.sin(t * 90) * 4 * (1 - k)

        self._draw_wheel()
        if t < 1.0:
            self.root.after(16, self._animate)
        else:
            self._finish()

    def _finish(self):
        self.angle = 90 - self.result_idx * STEP
        self.ball_angle = 90
        self.ball_radius = self.R_BALL_REST
        self.highlight = self.result_idx
        self._draw_wheel()

        desc, payout, test, wager = self.bet
        n = self.result
        head = f"{n} {color_of(n).upper()}"
        if test(n):
            win = wager * payout
            self.balance += win
            self.result_var.set(f"{head} - You win ${win} on {desc}!")
        else:
            self.balance -= wager
            self.result_var.set(f"{head} - You lose ${wager} on {desc}.")

        self.history.append(n)
        self._update_labels()
        self.spinning = False
        self._set_controls(True)

        if self.balance <= 0:
            messagebox.showinfo("Game over", "You're out of money! Starting a new game.")
            self.reset()

    def reset(self):
        if self.spinning:
            return
        self.balance = START_BALANCE
        self.history.clear()
        self.highlight = None
        self.ball_visible = False
        self.result_var.set("Place your bet and spin!")
        self._update_labels()
        self._draw_wheel()


def main():
    root = tk.Tk()
    RouletteApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
