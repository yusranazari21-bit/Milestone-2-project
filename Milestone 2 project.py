#------------------------------------------------------------------------------
'''Group member names: Rebecca Kang, Yusra Nazari
   Programming Project: Milestone#2 (GUI version of Hanoi Towers)'''
#------------------------------------------------------------------------------


import pickle 
from graphics import *
from graphics import GraphicsError

SAVE_FILE = "game.p"
NUM_TOWERS = 3
BASE_Y = 450          # y position of the ground line
POLE_TOP = 250        # y position of the top of each pole
DISK_H = 16           # height of one disk
POLE_X = [200, 400, 600]


class Stack:
    
    """Represent one tower of disks."""

    def __init__(self):
        
        """
        Purpose: Initialize an empty tower
        Parameters: None
        Returns: None
        """
        self.items = []

    def push(self, disk):
        
        """
        Purpose: Put a disk on top of the tower
        Parameters:
            disk (int): Size of the disk
        Returns: None
        """
        self.items.append(disk)

    def pop(self):
        
        """
        Purpose: Remove and return the top disk
        Parameters: None
        Returns:
            int: Size of the removed disk
        """
        return self.items.pop()

    def peek(self):
        
        """
        Purpose: Return the top disk without removing it
        Parameters: None
        Returns:
            int: Size of the top disk
        """
        return self.items[-1]

    def is_empty(self):
        
        """
        Purpose: Check whether the tower has no disks
        Parameters: None
        Returns:
            bool: True if empty, otherwise False
        """
        return len(self.items) == 0

    def size(self):
        
        """
        Purpose: Count the disks on the tower
        Parameters: None
        Returns:
            int: Number of disks
        """
        return len(self.items)


class Button:
    
    """A clickable rectangle with a text label."""

    def __init__(self, win, center, width, height, label):
        
        """
        Purpose: Draw a button on the window
        Parameters:
            win (GraphWin): Window to draw on
            center (Point): Center of the button
            width (int): Button width
            height (int): Button height
            label (str): Text shown on the button
        Returns: None
        """
        cx, cy = center.getX(), center.getY()
        self.x1, self.x2 = cx - width / 2, cx + width / 2
        self.y1, self.y2 = cy - height / 2, cy + height / 2
        self.rect = Rectangle(Point(self.x1, self.y1),
                              Point(self.x2, self.y2))
        self.rect.draw(win)
        Text(center, label).draw(win)

    def clicked(self, p):
        
        """
        Purpose: Check whether a mouse click landed on the button
        Parameters:
            p (Point): Position of the click
        Returns:
            bool: True if the click is inside the button
        """
        return (self.x1 <= p.getX() <= self.x2 and
                self.y1 <= p.getY() <= self.y2)


class Game:
    
    """The Hanoi Towers game with its graphical interface."""

    def __init__(self, win):
        
        """
        Purpose: Build the window contents and start a default game
        Parameters:
            win (GraphWin): The game window
        Returns: None
        """
        self.win = win
        self.towers = []
        self.num_disks = 3
        self.target = 3
        self.moves = 0
        self.over = False
        self.disk_shapes = []
        self.build_inputs()
        self.build_buttons()
        self.build_board()
        self.new_game(3, 3)

    #  function for building the window 
    
    def make_entry(self, x, y, text):
        
        """
        Purpose: Create a small grey input box
        Parameters:
            x (int): x position of the box
            y (int): y position of the box
            text (str): Initial content
        Returns:
            Entry: The input box that was drawn
        """
        box = Entry(Point(x, y), 2)
        box.setText(text)
        box.setFill("grey")
        box.draw(self.win)
        return box

    def build_inputs(self):
        
        """
        Purpose: Create the labels and input boxes
        Parameters: None
        Returns: None
        """
        
        Text(Point(230, 40), "Number of Disks? "
             "(Enter a positive int: 3 by default)").draw(self.win)
        Text(Point(230, 70), "Target Tower? "
             "(Enter a positive int: 3 by default)").draw(self.win)
        self.disk_entry = self.make_entry(445, 40, "3")
        self.target_entry = self.make_entry(445, 70, "3")
        Text(Point(70, 545), "From tower?").draw(self.win)
        Text(Point(185, 545), "To tower?").draw(self.win)
        self.from_entry = self.make_entry(125, 545, "1")
        self.to_entry = self.make_entry(232, 545, "3")

    def build_buttons(self):
        
        """
        Purpose: Create the Reset, Move Disk, Quit, Save and Load buttons
        Parameters: None
        Returns: None
        """
        self.reset_btn = Button(self.win, Point(60, 110), 60, 25, "Reset")
        self.move_btn = Button(self.win, Point(320, 545), 80, 25, "Move Disk")                     
        self.quit_btn = Button(self.win, Point(740, 50), 60, 25, "Quit")
        self.save_btn = Button(self.win, Point(740, 95), 60, 25, "Save")
        self.load_btn = Button(self.win, Point(740, 140), 60, 25, "Load")

    def build_board(self):
        
        """
        Purpose: Draw the ground, the poles and the message areas
        Parameters: None
        Returns: None
        """
        Line(Point(100, BASE_Y), Point(700, BASE_Y)).draw(self.win)
        for x in POLE_X:
            pole = Rectangle(Point(x - 2, POLE_TOP), Point(x + 2, BASE_Y))
            pole.setFill("red")
            pole.setOutline("red")
            pole.draw(self.win)
        self.status = Text(Point(400, 190), "")
        self.status.setSize(16)
        self.status.setTextColor("green4")
        self.status.draw(self.win)
        self.message = Text(Point(400, 490), "")
        self.message.setSize(10)
        self.message.setTextColor("red")
        self.message.draw(self.win)

    # Helper functions 
    
    def get_int(self, box, low, high, default):
        
        """
        Purpose: Read a whole number from an input box. An invalid entry is
                 replaced by the default and the box turns yellow.
        Parameters:
            box (Entry): The input box to read
            low (int): Smallest valid number
            high (int): Largest valid number
            default (int): Value used when the input is invalid
        Returns:
            int: The valid number or the default
        """
        
        text = box.getText().strip()
        if text.isdigit() and low <= int(text) <= high:
            box.setFill("grey")
            return int(text)
        box.setText(str(default))
        box.setFill("yellow")
        return default

    def show_message(self, text):
        
        """
        Purpose: Display a message in red below the towers
        Parameters:
            text (str): The message ("" clears it)
        Returns: None
        """
        self.message.setText(text)

    def refresh_status(self):
        
        """
        Purpose: Show the game settings, or the congratulations message
        Parameters: None
        Returns: None
        """
        
        if self.over:
            self.status.setText("Congratulations! All disks have been moved "
                                "to tower " + str(self.target) + " in " +
                                str(self.moves) + " steps.")
        else:
            self.status.setText("Disks = " + str(self.num_disks) +
                                ". Target Tower = " + str(self.target))

    def draw_disks(self):
        
        """
        Purpose: Redraw every disk on every tower
        Parameters: None
        Returns: None
        """
        for shape in self.disk_shapes:
            shape.undraw()
        self.disk_shapes = []
        for t in range(NUM_TOWERS):
            for level in range(self.towers[t].size()):
                size = self.towers[t].items[level]
                half = (20 * size + 14) / 2
                bottom = BASE_Y - level * DISK_H
                disk = Rectangle(Point(POLE_X[t] - half, bottom - DISK_H),
                                 Point(POLE_X[t] + half, bottom))
                disk.setFill("blue")
                disk.setOutline("blue")
                disk.draw(self.win)
                self.disk_shapes.append(disk)

   
    def new_game(self, disks, target):
        
        """
        Purpose: Start a new game with all disks on the first tower
        Parameters:
            disks (int): Number of disks
            target (int): Target tower number
        Returns: None
        """
        self.num_disks = disks
        self.target = target
        self.moves = 0
        self.over = False
        self.towers = []
        for t in range(NUM_TOWERS):
            self.towers.append(Stack())
        for size in range(disks, 0, -1):
            self.towers[0].push(size)
        self.from_entry.setText("1")
        self.from_entry.setFill("grey")
        self.to_entry.setText(str(NUM_TOWERS))
        self.to_entry.setFill("grey")
        self.show_message("")
        self.refresh_status()
        self.draw_disks()

    def reset(self):
        
        """
        Purpose: Handle the Reset button using the typed (or default) values
        Parameters: None
        Returns: None
        """
        disks = self.get_int(self.disk_entry, 3, 5, 3)
        target = self.get_int(self.target_entry, 2, NUM_TOWERS, NUM_TOWERS)
        self.new_game(disks, target)

    def move_disk(self, source, dest):
        
        """
        Purpose: Move a disk if the move respects the rules
        Parameters:
            source (int): Number of the source tower (1-3)
            dest (int): Number of the destination tower (1-3)
        Returns:
            str: An error message, or "" if the move was made
        """
        
        src, dst = self.towers[source - 1], self.towers[dest - 1]
        if source == dest:
            return "ERROR: the towers must be different. Please try again!"
        if src.is_empty():
            return "ERROR: the source tower is empty. Please try again!"
        if not dst.is_empty() and src.peek() > dst.peek():
            return ("ERROR: can't put bigger disk on a smaller one. "
                    "Please try again!")
        dst.push(src.pop())
        self.moves += 1
        return ""

    def check_win(self):
        
        """
        Purpose: Check whether all disks are on the target tower
        Parameters: None
        Returns:
            bool: True if the game is won
        """
        
        return self.towers[self.target - 1].size() == self.num_disks

    def move(self):
        
        """
        Purpose: Handle the Move Disk button
        Parameters: None
        Returns: None
        """
        self.show_message("")
        if self.over:
            self.show_message("Game is over. Click Reset to play again.")
            return
        source = self.get_int(self.from_entry, 1, NUM_TOWERS, 1)
        dest = self.get_int(self.to_entry, 1, NUM_TOWERS, NUM_TOWERS)
        error = self.move_disk(source, dest)
        if error:
            self.show_message(error)
            return
        self.draw_disks()
        self.over = self.check_win()
        self.refresh_status()

    # Helper function for saving and loading the game
    
    def save(self):
        
        """
        Purpose: Save the current game to the file game.p
        Parameters: None
        Returns: None
        """
        
        data = {"towers": [t.items for t in self.towers],
                "disks": self.num_disks,
                "target": self.target,
                "moves": self.moves}
        file = open(SAVE_FILE, "wb")
        pickle.dump(data, file)
        file.close()
        self.show_message("Game saved.")

    def load(self):
        
        """
        Purpose: Load a game from the file game.p
        Parameters: None
        Returns: None
        """
        try:
            file = open(SAVE_FILE, "rb")
        except FileNotFoundError:
            self.show_message("Can't load a saved game or no game has been saved.")                      
            return
        
        data = pickle.load(file)
        file.close()
        self.towers = []
        for items in data["towers"]:
            tower = Stack()
            for size in items:
                tower.push(size)
            self.towers.append(tower)
        self.num_disks = data["disks"]
        self.target = data["target"]
        self.moves = data["moves"]
        self.finish_load()

    def finish_load(self):
        
        """
        Purpose: Update the window after a game has been loaded
        Parameters: None
        Returns: None
        """
        self.disk_entry.setText(str(self.num_disks))
        self.disk_entry.setFill("grey")
        self.target_entry.setText(str(self.target))
        self.target_entry.setFill("grey")
        self.over = self.check_win()
        self.refresh_status()
        self.draw_disks()
        self.show_message("Game loaded.")

    
    def handle_click(self, p):
        
        """
        Purpose: Run the action of the button that was clicked
        Parameters:
            p(Point): Position of the mouse click
        Returns:
            bool: False if the player chose Quit, otherwise True
        """
        
        if self.quit_btn.clicked(p):
            return False
        if self.reset_btn.clicked(p):
            self.reset()
        elif self.move_btn.clicked(p):
            self.move()
        elif self.save_btn.clicked(p):
            self.save()
        elif self.load_btn.clicked(p):
            self.load()
        return True

    def run(self):
        
        """
        Purpose: Wait for mouse clicks until the player quits
        Parameters: None
        Returns: None
        """
        running = True
        while running:
            try:
                running = self.handle_click(self.win.getMouse())
            except GraphicsError:
                return
        self.win.close()


def main():
    
    """
    Purpose: Entry point of the graphical Hanoi Towers game
    Parameters: None
    Returns: None
    """
    win = GraphWin("Hanoi Towers Game", 800, 600)
    game = Game(win)
    game.run()


main()
