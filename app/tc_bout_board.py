#!/usr/bin/env python3
#
#     "TC BOUT BOARD" a wrestling Match Bout Board application for youth matches or tournaments
#     Copyright (C) 2016, 2026  Anthony Cetera
#
#     This program is free software: you can redistribute it and/or modify
#     it under the terms of the GNU General Public License as published by
#     the Free Software Foundation, either version 3 of the License, or
#     (at your option) any later version.
#
#     This program is distributed in the hope that it will be useful,
#     but WITHOUT ANY WARRANTY; without even the implied warranty of
#     MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
#     GNU General Public License for more details.
#
#     You should have received a copy of the GNU General Public License
#     along with this program.  If not, see <http://www.gnu.org/licenses/>.

from os import system
from platform import system as platform
from tkinter import END, Listbox, Menu, SINGLE, Spinbox, TclError, messagebox
import customtkinter as ctk
from PIL import Image

# Global Variables
meet = set([])

# Images
team_image = "bb_team_image.gif"

# Initialize bout board row text variables.  Global so they can be updated from both classes.
nw_text = []
od_text = []
dd_text = []
ith_text = []


class WrMat:
    """
    The WrMat class maintains the bout board data set.
    Each object is a mat number and a list of match numbers on that mat
    mat_bouts should always be added to the class as a list.
    """
    def __init__(self, mat_num, mat_bouts):
        self.mat_num = mat_num
        self.mat_bouts = mat_bouts

    def __str__(self):
        return str(self.mat_num) + "\n" + str(self.mat_bouts)

    def add_bout(self, bout_num):
        self.mat_bouts.append(bout_num)

    def finish_bout(self, bout_pos):
        return self.mat_bouts.pop(bout_pos)

    def insert_bout(self, bout_pos, bout_num):
        self.mat_bouts.insert(bout_pos, bout_num)

    def get_mat_num(self):
        return self.mat_num

    def get_mat_bouts(self):
        return self.mat_bouts


def help_about():
    """
    Posts version and license information.
    """
    messagebox.showinfo("About TC BOUT BOARD", "TC BOUT BOARD v1.2 Copyright (C) 2016, 2026 Anthony Cetera\n"
                                                 "This program comes with ABSOLUTELY NO WARRANTY;"
                                                 " for details click Help --> About\n\n"
                                                 "This is free software, and you are welcome to redistribute it "
                                                 "under certain conditions; "
                                                 "please check the beginning of the source code for license details.")


def get_mat(matnum):
    """
    Send in a mat number and get back the WrMat object containing that mat number.
    """
    global meet
    for eachmat in meet:
        if eachmat.get_mat_num() == matnum:
            return eachmat


def find_bout_mat(bout_num):
    """
    Return the mat number containing bout_num, or None if not present in the meet.
    """
    return next((each_mat.get_mat_num() for each_mat in meet if bout_num in each_mat.get_mat_bouts()), None)


def validate_match_spinbox(value):
    """
    Function checks that spinboxes contain integers between 1 and 99.
    First I tried making this a method in the Adminwin class but Pycharm complained.
    Made it static to avoid Pycharm error - I'm neurotic like that.
    """
    try:
        intval = int(value)
        if 0 < intval < 100:
            return True
        else:
            return False
    except ValueError:
        return False


def validate_insert_match(value):
    """
    Function checks limits the insert to 5 characters.
    """
    try:
        if len(value) < 6:
            return True
        else:
            return False
    except ValueError:
        return False


def update_grid(matnum):
    """
    StringVars for board grid labels are defined in class Boardwin.
    Function sets each of these stringvars based on the contents of the current WrMat match list.
    Function must be passed a mat number to update from.
    """
    curmat = get_mat(matnum)
    matboutlist = curmat.get_mat_bouts()

    try:
        nw_text[matnum].set(matboutlist[0])
    except IndexError:
        nw_text[matnum].set("*")

    try:
        od_text[matnum].set(matboutlist[1])
    except IndexError:
        od_text[matnum].set("*")

    try:
        dd_text[matnum].set(matboutlist[2])
    except IndexError:
        dd_text[matnum].set("*")

    try:
        ith_text[matnum].set(matboutlist[3])
    except IndexError:
        ith_text[matnum].set("*")


class Adminwin:
    """
    All administrative window functions are defined here.
    """
    def __init__(self, master):
        # Define the maximum number of mats the application will support
        # Update this if you want to try running more than 6 mats.  Not tested with integers > 6.
        self.maxmats = 6

        # Define lists needed to hold each listbox object
        # One needed for the mats, mat labels, and mat scrollbars
        self.mat = []
        self.matlabel = []
        self.sbmat = []

        # Define variables needed to start the additional board window
        self.board_window = None
        self.start_board_window = None
        # Establish that the bout board isn't running
        self.board_running = False

        # Define meet setup variables before initializing
        self.init_mat_num = None
        self.init_mat_optmenu = None
        self.init_mat_label = None
        self.init_button = None

        # Define list to hold spinboxes for match numbers
        self.match_num_spin = []
        self.match_spinner_label = []

        # Track the last removed bout as (mat_num, bout_pos, bout_num) for single-step undo
        self.last_removed = None

        # Init cleanup flag
        # This is used to decide if we should cleanup the information frame after initializing the meet set.
        self.wipe_mat_optmenu = False

        # Set starting rows for mat grid
        mat_start_row = 0
        mat_button_row = 0

        # Deal with initial focus problem on OSX
        if platform() == 'Darwin':  # How Mac OS X is identified by Python
            system('''/usr/bin/osascript -e 'tell app "Finder" to set frontmost of process "Python" to true' ''')

        # Set up root of parent window as master
        self.master = master
        self.master.title("BOUT BOARD ADMIN")

        # Draw a frame in the grid for a border
        self.adminframe = ctk.CTkFrame(self.master, border_width=2, corner_radius=8)
        self.adminframe.grid(column=0, row=0, padx=8, pady=8, sticky="nsew")
        self.adminframe.grid_rowconfigure(0, weight=1)
        self.adminframe.grid_columnconfigure(0, weight=1)

        # Menu block
        # Build menu for one time options
        self.menubar = Menu(self.master)
        self.init_menu = Menu(self.menubar, tearoff=0)
        self.init_menu.add_command(label="Setup Meet", command=self.draw_init_dialogs)
        self.init_menu.add_command(label="Show Board", command=self.start_board)
        self.menubar.add_cascade(label="Get Started", menu=self.init_menu)
        # Quit Menu
        self.quit_menu = Menu(self.menubar, tearoff=0)
        self.quit_menu.add_command(label="Close Board", command=self.stop_board)
        self.quit_menu.add_command(label="Quit!", command=self.master.quit)
        self.menubar.add_cascade(label="Quit Menu", menu=self.quit_menu)
        # Help Menu
        self.help_menu = Menu(self.menubar, tearoff=0)
        self.help_menu.add_command(label="About", command=help_about)
        self.menubar.add_cascade(label="Help", menu=self.help_menu)

        # Populate the menu bar with options above
        self.master.config(menu=self.menubar)

        # Build grid of up to 6 potential mats
        for i in range(self.maxmats):
            matnum = i + 1
            matcol = (i % 3) * 2
            matlabelrow = ((i // 3) * 2) + mat_start_row
            matrow = matlabelrow + 1
            scrollcol = matcol + 1
            self.matlabel.append(
                ctk.CTkLabel(
                    self.adminframe,
                    text="MAT " + str(matnum),
                    font=ctk.CTkFont(weight="bold"),
                )
            )
            self.sbmat.append(
                ctk.CTkScrollbar(
                    self.adminframe,
                    orientation="vertical",
                    width=16,
                    height=180,
                    corner_radius=4,
                    fg_color=("gray80", "gray18"),
                    button_color=("#3B8ED0", "#1F6AA5"),
                    button_hover_color=("#36719F", "#144870"),
                )
            )
            self.mat.append(
                Listbox(
                    self.adminframe,
                    selectmode=SINGLE,
                    yscrollcommand=self.sbmat[i].set,
                    borderwidth=1,
                    highlightthickness=1,
                )
            )
            self.sbmat[i].configure(command=self.mat[i].yview)
            self.matlabel[i].grid(sticky="nw", column=matcol, row=matlabelrow, padx=(8, 0), pady=(6, 0))
            self.mat[i].grid(sticky="nsew", column=matcol, row=matrow, padx=(8, 0), pady=(0, 8))
            self.sbmat[i].grid(sticky="ns", column=scrollcol, row=matrow, padx=(2, 8), pady=(0, 8))

        # Draw interactive area
        self.interactframe = ctk.CTkFrame(self.master, border_width=2, corner_radius=8)
        self.interactframe.grid(sticky="ew", column=0, columnspan=2, row=1, padx=8, pady=(0, 8))

        # Remove a match
        self.rm_button = ctk.CTkButton(self.interactframe, text="Remove Match", command=self.rm_bout)
        self.rm_button.grid(sticky="w", column=0, row=mat_button_row, padx=8, pady=(8, 4))
        self.undo_button = ctk.CTkButton(
            self.interactframe,
            text="Undo Remove",
            command=self.undo_rm_bout,
            state="disabled",
        )
        self.undo_button.grid(sticky="w", column=1, row=mat_button_row, padx=4, pady=(8, 4))
        self.last_removed_text = ctk.StringVar(value="Last Removed: None")
        self.last_removed_label = ctk.CTkLabel(
            self.interactframe,
            text="",
            textvariable=self.last_removed_text,
            fg_color=("gray85", "gray25"),
            border_width=1,
            border_color=("gray60", "gray45"),
            corner_radius=6,
            padx=8,
        )
        self.last_removed_label.grid(sticky="w", column=2, row=mat_button_row, padx=(4, 8), pady=(8, 4))

        # Assign validation function to master for spinbox input validation
        # Each time a change is made inside the entry box of the spinner, the contents are evaluated against this.
        validate_insert_cmd = self.master.register(validate_insert_match)

        # Insert a match
        self.add_button = ctk.CTkButton(
            self.interactframe,
            text="Add Match at Selection",
            width=160,
            command=self.add_bout,
        )
        self.add_button.grid(sticky="w", column=0, row=mat_button_row + 1, padx=8, pady=(4, 8))
        self.add_dialog = ctk.CTkEntry(
            self.interactframe,
            validate="all",
            validatecommand=(validate_insert_cmd, "%P"),
            border_width=2,
        )
        self.add_dialog.grid(sticky="w", column=2, row=mat_button_row + 1, padx=(4, 8), pady=(4, 8))

        # Draw information message area
        self.infoframe = ctk.CTkFrame(self.master, border_width=2, corner_radius=8)
        self.infoframe.grid(sticky="ns", column=1, row=0, padx=(0, 8), pady=8)
        self.infoframe.grid_columnconfigure(0, minsize=220)
        self.infoframe.grid_columnconfigure(1, minsize=90)
        self.infolabel = ctk.CTkLabel(
            self.infoframe,
            text="Information Area",
            text_color=("#1f538d", "#66b2ff"),
            font=ctk.CTkFont(weight="bold"),
        )
        self.infolabel.grid(sticky="ew", column=0, row=0, columnspan=2, padx=8, pady=(8, 4))

    def cleanup_init(self):
        """
        This method destroys all the widgets that were created during the meet setup phase.
        However, we can also call this every time we need to redraw the bouts per mat spinners if the user
        selects a new number of mats.
        """
        if self.wipe_mat_optmenu:
            self.init_mat_optmenu.destroy()
            self.init_mat_label.destroy()
            self.wipe_mat_optmenu = False

        for count in range(len(self.match_num_spin)):
            self.match_spinner_label[count].destroy()
            self.match_num_spin[count].destroy()

        # wipe button because it doesn't seem to destroy after it's pushed down the grid
        self.init_button.destroy()

        # wipe lists that hold spinner widgets
        self.match_num_spin = []
        self.match_spinner_label = []

    def meet_init(self):
        """
        This function generates the meet set by iterating through each mat that the user chose a number of matches for.
        A WrMat object is added to the set one by one until the entire meet is stored.
        """
        global meet

        # wipe current meet.  meet should contain current set of WrMat objects.
        meet = set([])

        # Time to get the user input for the number of mats running today.
        mat_qty = int(self.init_mat_num.get())

        # Create each list of matches and add them to the meet.
        for count in range(mat_qty):
            mat_num = count + 1
            mat_bouts = self.match_num_spin[count].get()
            temp_bouts = list(range(mat_num * 100 + 1, mat_num * 100 + int(mat_bouts) + 1))
            temp_bouts_str = []
            for bout_num in temp_bouts:
                temp_bouts_str.append(str(bout_num))
            temp_mat = WrMat(mat_num, temp_bouts_str)
            meet.add(temp_mat)

        # Clear any prior undo state for the new meet
        self.reset_undo_state()

        # Destroy all widgets associated with setting up a new board by calling the cleanup function.
        self.wipe_mat_optmenu = True
        self.cleanup_init()

        # Draw everything now that the meet set is created
        self.draw_lists()

    def draw_matchnum_spin(self, matsval):
        """
         Method generates spinboxes to input number of matches per mat.  Then, generates
         the list of match numbers from x01-x99.
        """
        matsval = int(matsval)
        # Assign validation function to master for spinbox input validation
        # Each time a change is made inside the entry box of the spinner, the contents are evaluated against this.
        validate_spin_cmd = self.master.register(validate_match_spinbox)

        # If number of mats changes we need to clear the existing spinboxes in the info frame
        # Also cleanup function should wipe the list containing the existing SB widgets
        # So check for widgets erase and redraw
        if self.match_num_spin:
            self.cleanup_init()

        # Create and draw the spinboxes based on the number of mats chosen.
        # These spinboxes allow the user to select the number of bouts per mat.
        for mat_num in range(1, matsval + 1):
            self.match_spinner_label.append(
                ctk.CTkLabel(self.infoframe, text="Number of bouts on MAT " + str(mat_num))
            )
            self.match_num_spin.append(Spinbox(self.infoframe,
                                               from_=1,
                                               to=99,
                                               width=6,
                                               validate='all',
                                               validatecommand=(validate_spin_cmd, '%P')))
            self.match_spinner_label[mat_num - 1].grid(column=0, row=mat_num + 1, padx=8, pady=2, sticky="w")
            self.match_num_spin[mat_num - 1].grid(column=1, row=mat_num + 1, padx=8, pady=2)

        # Button to init all values selected
        # Calls function to set up meet set and destroy init widgets.
        self.init_button = ctk.CTkButton(
            self.infoframe,
            text="Initialize Meet",
            fg_color="#c0392b",
            hover_color="#962d22",
            text_color="white",
            command=self.meet_init,
        )
        self.init_button.grid(column=0, row=self.maxmats + 2, padx=8, pady=(8, 8))

    def clear_listboxes(self):
        """
        Wipe the contents of the admin listboxes
        """
        for i in range(self.maxmats):
            self.mat[i].delete(0, END)

    def draw_init_dialogs(self):
        """
        Create a list from 1 to the maximum number of mats on the floor.
        This establishes the options for the Optionmenu of mats running this day
        """
        if messagebox.askyesno("Initialize", "Board will reset.\nAre you sure?"):
            # Create a list to hold the Optionmenu choices for the number of mats running
            mat_opts_list = [str(i) for i in range(1, self.maxmats + 1)]

            # Track the number of mats as a string for CTkOptionMenu.
            # Set the default to the 3rd value in the list ("3").
            self.init_mat_num = ctk.StringVar(value=mat_opts_list[2])

            # Create the drop down menu.
            self.init_mat_label = ctk.CTkLabel(self.infoframe, text="Number of mats running today?")
            self.init_mat_optmenu = ctk.CTkOptionMenu(
                self.infoframe,
                variable=self.init_mat_num,
                values=mat_opts_list,
                width=90,
                command=self.draw_matchnum_spin,
            )
            self.init_mat_label.grid(column=0, row=1, padx=8, pady=4, sticky="w")
            self.init_mat_optmenu.grid(sticky="ew", column=1, row=1, padx=8, pady=4)

            # Check to see if list of spinners has values
            # If not, generate some spinners with the default value of the Optionmenu
            if not self.match_num_spin:
                self.draw_matchnum_spin(self.init_mat_num.get())

            # Clean up any running boards
            self.stop_board()

            # Clear listboxes as to not confuse the user after the selected a new setup
            self.clear_listboxes()
            self.reset_undo_state()

    def reset_undo_state(self):
        """
        Clear saved removal info and reset the undo button and status label.
        """
        self.last_removed = None
        self.last_removed_text.set("Last Removed: None")
        self.undo_button.configure(state="disabled")

    def draw_lists(self):
        """
        Time to draw the listboxes in the admin window with the contents of the entire meet set
        We can also call this function to clear the boxes for a new init.
        Note: in that case it will not wipe the meet set but we will get a clean window.
        """
        global meet

        # Make sure boxes are cleared on subsequent runs
        self.clear_listboxes()

        # Iterate through each WrMat then iterate through the list of bouts in that mat object.
        # add each mat number to the list boxes.
        for temp_mat in meet:
            mn = temp_mat.get_mat_num() - 1
            for temp_bout in temp_mat.get_mat_bouts():
                self.mat[mn].insert(END, temp_bout)
            self.mat[mn].insert(END, "END of BOUTS")

    def rm_bout(self):
        """
        Iterate through all the list boxes and check for a selection.
        When a selection is found, delete the bout number from the listbox and remove the bout from the class.
        """
        for i in range(len(meet)):
            sel_bout = self.mat[i].curselection()
            # Check for a selection line number and that the line selected isn't the only one.
            if sel_bout and (self.mat[i].size() - 1) != sel_bout[0]:
                sel_bout_int = sel_bout[0]
                cur_mat = get_mat(i+1)
                removed_bout = cur_mat.finish_bout(sel_bout_int)
                self.mat[i].delete(sel_bout_int)
                # Make sure whatever the last selected position in listbox stays selected
                self.mat[i].selection_set(sel_bout_int)
                self.last_removed = (i + 1, sel_bout_int, removed_bout)
                self.last_removed_text.set(f"Last Removed: {removed_bout} (MAT {i + 1})")
                self.undo_button.configure(state="normal")
                if self.board_running:
                    update_grid(i + 1)

    def undo_rm_bout(self):
        """
        Restore the last removed bout back to its original mat and position.
        """
        if not self.last_removed:
            return

        matnum, bout_pos, bout_num = self.last_removed
        cur_mat = get_mat(matnum)
        if cur_mat is None:
            return

        dup_mat = find_bout_mat(bout_num)
        if dup_mat is not None:
            messagebox.showwarning(
                "Duplicate Bout",
                f"Cannot undo: Bout '{bout_num}' already exists on MAT {dup_mat}."
            )
            return

        mat_idx = matnum - 1
        insert_pos = min(bout_pos, len(cur_mat.get_mat_bouts()))
        cur_mat.insert_bout(insert_pos, bout_num)
        self.mat[mat_idx].insert(insert_pos, bout_num)
        self.mat[mat_idx].selection_clear(0, END)
        self.mat[mat_idx].selection_set(insert_pos)
        self.reset_undo_state()
        if self.board_running:
            update_grid(matnum)

    def add_bout(self):
        """
        Free form entry box to add bouts to the list.
        Checks all mats in the meet for duplicates and prevents duplicates from being entered.
        """
        box_val = self.add_dialog.get()
        if not box_val:
            return

        # Iterate through each admin listbox and check for a selection
        for i in range(len(meet)):
            matnum = i + 1
            sel_bout = self.mat[i].curselection()
            if not sel_bout:
                continue

            # Check all mats in the meet for duplicate bout numbers
            dup_mat = find_bout_mat(box_val)
            if dup_mat is not None:
                messagebox.showwarning(
                    "Duplicate Bout",
                    f"Bout '{box_val}' already exists on MAT {dup_mat}."
                )
                return

            sel_bout_int = sel_bout[0]
            cur_mat = get_mat(matnum)
            # First update the mat object from the class WrMat with the new bout number
            cur_mat.insert_bout(sel_bout_int, box_val)
            # Keep the corresponding list box in sync
            # by inserting the new bout into the box in the same position
            self.mat[i].insert(sel_bout_int, box_val)
            # Check to see if the board is being displayed by checking the flag
            # If so, call out to redraw based on the mat queue that changed
            if self.board_running:
                update_grid(matnum)

    def start_board(self):
        """
        Leverage the TopLevel function to start a new window as a child of the root
        Because this is intended to run on an XGA projector, set the dimensions to 1024
        The board_running flag needs to be maintained if we want to make sure multiple windows don't get spawned.
        """
        if not self.board_running and meet:
            self.board_running = True
            self.board_window = ctk.CTkToplevel(self.master)
            self.board_window.geometry('1024x768')

            # Capture destroy events.  This makes it board_running flag consistent no matter how window is destroyed.
            self.board_window.protocol("WM_DELETE_WINDOW", self.stop_board)

            # Make root resizable
            self.board_window.rowconfigure(0, weight=1)
            self.board_window.columnconfigure(0, weight=1)

            # Boardwin class deals with all functions of the actual bout board display
            self.start_board_window = Boardwin(self.board_window)

    def stop_board(self):
        """
        If the board needs to close for some reason, this function destroys the top level window.
        """
        if self.board_running:
            self.board_window.destroy()
            self.board_running = False


class Boardwin:
    """
    This class is defined specifically to start a second window to draw the board.
    It is called as a child window in the Adminwin class with the TopLevel function.
    """
    def __init__(self, master):
        """
        The entire window is managed in __init__
        The board makes use of a corner image that can be customized to whatever is placed in bb_team_image.gif
        Otherwise, there are a few tunable parameters like fonts, colors and boarder type.
        ToDo - organize the tunables such that that the variables containing them are all in one place.
        """
        # "text" globals hold the actual values that will be in each row of the grid
        global meet, nw_text, od_text, dd_text, ith_text, team_image

        # Reset StringVar lists when opening a new board window
        nw_text.clear()
        od_text.clear()
        dd_text.clear()
        ith_text.clear()

        # Set up the child window
        self.master = master
        self.master.title("BOUT BOARD")

        # Make the root resizable by giving the columns and rows a weight
        self.master.rowconfigure(0, weight=1)
        self.master.columnconfigure(0, weight=1)

        # Put a frame in the grid hold the bout board matrix
        self.boardframe = ctk.CTkFrame(self.master, border_width=4, corner_radius=0)
        self.boardframe.grid(sticky="nsew", column=0, row=0)

        # Determine number of mats for iterations of mats.
        self.active_mats = len(meet)

        # Number of columns is number of mats plus 1.  Again, for iterations of columns.
        max_x = len(meet) + 1

        # Board will always have 5 rows (Header, NW, OD, DD, ITH)
        max_y = 5

        # Initialize row Label variables
        self.header_row = []
        self.nw_label = []
        self.od_label = []
        self.dd_label = []
        self.ith_label = []

        # Attempt to define a variable to render the corner image.
        # If the attempt fails, skip this altogether.
        try:
            with Image.open(team_image) as pil_img:
                logo_img = pil_img.copy()
            corner_image = ctk.CTkImage(light_image=logo_img, dark_image=logo_img, size=logo_img.size)
        except (FileNotFoundError, OSError):
            corner_image = None

        # Make all the columns resizable
        # The 1st column will maintain 2/3 the width of the other ones.
        for x in range(max_x):
            if x == 0:
                self.boardframe.columnconfigure(x, weight=2, minsize=220)
            else:
                self.boardframe.columnconfigure(x, weight=3, uniform="matcol")

        # Make all the rows resizable
        # The 1st row will be 2/3 the height of the other rows.
        for y in range(max_y):
            if y == 0:
                self.boardframe.rowconfigure(y, weight=2, uniform="headerrow")
            else:
                self.boardframe.rowconfigure(y, weight=3, uniform="boutrow")

        cell_border_width = 2
        cell_border_color = "gray35"

        # Draw the first row of the grid
        # Create the column headers based on how many mats there are
        for mat_column in range(max_x):
            # Special handling of (0,0)
            # make it an image not text like the others
            if mat_column == 0:
                self.header_row.append(
                    ctk.CTkLabel(
                        self.boardframe,
                        text="",
                        image=corner_image,
                        fg_color="goldenrod",
                        border_width=cell_border_width,
                        border_color=cell_border_color,
                        corner_radius=0,
                    )
                )
                self.header_row[0].image = corner_image
            # The rest of the columns will display the mat number
            else:
                self.header_row.append(
                    ctk.CTkLabel(
                        self.boardframe,
                        text="MAT " + str(mat_column),
                        font=ctk.CTkFont(family="Helvetica", size=42, weight="bold"),
                        fg_color="goldenrod",
                        text_color="black",
                        border_width=cell_border_width,
                        border_color=cell_border_color,
                        corner_radius=0,
                    )
                )
            # Time to place the contents of the list instance into the first row of the grid
            self.header_row[mat_column].grid(sticky="nsew", column=mat_column, row=0)

        # Initialize the rest of the board with the following for loop
        for pos in range(max_x):
            # By setting up each list entry as a StringVar, changing them redraws the new value
            nw_text.append(ctk.StringVar())
            od_text.append(ctk.StringVar())
            dd_text.append(ctk.StringVar())
            ith_text.append(ctk.StringVar())

            if pos == 0:
                # Static row headers for column 0
                nw_text[pos].set("Now \nWrestling")
                od_text[pos].set("On \nDeck")
                dd_text[pos].set("Double \nDeck")
                ith_text[pos].set("In the \nHole")
            else:
                # update_grid will assign values to the newly assigned StringVar
                # Notice the function must be passed the mat number here indicated by a "pos"ition on the grid
                update_grid(pos)

            # Define formatting variables based on the column number being worked on
            if pos == 0:
                grid_color = "goldenrod"
                grid_font = ctk.CTkFont(family="Helvetica", size=40, weight="bold")
            else:
                grid_color = "light goldenrod"
                grid_font = ctk.CTkFont(family="Helvetica", size=60, weight="bold")

            # As each column position is updated establish a label widget for each row
            for row_idx, (label_list, text_var) in enumerate(
                (
                    (self.nw_label, nw_text[pos]),
                    (self.od_label, od_text[pos]),
                    (self.dd_label, dd_text[pos]),
                    (self.ith_label, ith_text[pos]),
                ),
                start=1,
            ):
                lbl = ctk.CTkLabel(
                    self.boardframe,
                    text="",
                    textvariable=text_var,
                    font=grid_font,
                    fg_color=grid_color,
                    text_color="black",
                    border_width=cell_border_width,
                    border_color=cell_border_color,
                    corner_radius=0,
                )
                lbl.grid(sticky="nsew", column=pos, row=row_idx)
                label_list.append(lbl)


def main():
    ctk.set_appearance_mode("System")
    ctk.set_default_color_theme("blue")
    root = ctk.CTk()
    app1 = Adminwin(root)
    root.mainloop()
    try:
        root.destroy()
    except TclError:
        pass

if __name__ == '__main__':
    main()
