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
    pass



def DrawWheel(angle):
    """
    Draws a roulette wheel graphic, centered, in the left two thirds of the window, rotated by an angle specified by the angle parameter.
    """
    pass



def SetGoalToEvens():
    """
    Sets the selected bet global variable to the respective bet test function.
    """
    pass

def SetGoalToOdds():
    """
    Sets the selected bet global variable to the respective bet test function.
    """
    pass

def SetGoalToReds():
    """
    Sets the selected bet global variable to the respective bet test function.
    """
    pass

def SetGoalToBlacks():
    """
    Sets the selected bet global variable to the respective bet test function.
    """
    pass



def TestEvens(result):
    """
    The “result” parameter should be an integer representing which slot was chosen after spinning.
    Evaluates whether the value of “result” constitutes a win or loss.
    Returns the multiplier of the win if a win is evaluated or 0 if a loss is evaluated.
    """
    pass

def TestOdds(result):
    """
    The “result” parameter should be an integer representing which slot was chosen after spinning.
    Evaluates whether the value of “result” constitutes a win or loss.
    Returns the multiplier of the win if a win is evaluated or 0 if a loss is evaluated.
    """
    pass

def TestReds(result):
    """
    The “result” parameter should be an integer representing which slot was chosen after spinning.
    Evaluates whether the value of “result” constitutes a win or loss.
    Returns the multiplier of the win if a win is evaluated or 0 if a loss is evaluated.
    """
    pass

def TestBlacks(result):
    """
    The “result” parameter should be an integer representing which slot was chosen after spinning.
    Evaluates whether the value of “result” constitutes a win or loss.
    Returns the multiplier of the win if a win is evaluated or 0 if a loss is evaluated.
    """
    pass



def DisplayMessage(message):
    """
    The message parameter should be a string.
    Changes the text of the message text box to the string in the message parameter.
    """
    pass



def RestartGame():
    """
    Resets the value of the player's cash global variable to the starting amount.
    """
    pass



def Main():
    """
    Initializes the Tkinter root object and constructs the GUI and the menu with buttons to execute the SetGoalToX, Spin, and RestartGame functions in the right third of the screen. The menu also includes an interface to change the bet amount. Also, creates the message text box below where the roulette wheel sits. The message text box is used to notify the player (e.g. when the wheel is spinning, they have won or lost a bet, lost and restarted the game).
    Calls DrawWheel(0) to draw the roulette wheel at its default rotation.
    Calls the .mainloop() function on the root variable to enter the runtime loop and keep the program running.
    """
    pass