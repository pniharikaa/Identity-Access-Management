import tkinter as tk
from tkinter import messagebox
import sqlite3
import random
import time

# Function to create tables for users and user patterns
def create_tables():
    conn = sqlite3.connect('accounts.db')
    cursor = conn.cursor()

    # Create users table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL
        )
    ''')

    # Create user_patterns table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS user_patterns (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            color1 TEXT NOT NULL,
            color2 TEXT NOT NULL,
            color3 TEXT NOT NULL
        )
    ''')

    conn.commit()
    conn.close()

# Function to insert user data into the database
def insert_user(username, password):
    conn = sqlite3.connect('accounts.db')
    cursor = conn.cursor()
    cursor.execute('INSERT INTO users (username, password) VALUES (?, ?)', (username, password))
    conn.commit()
    conn.close()

# Function to insert user pattern data into the database
def insert_user_pattern(username, color1, color2, color3):
    conn = sqlite3.connect('accounts.db')
    cursor = conn.cursor()
    cursor.execute('INSERT INTO user_patterns (username, color1, color2, color3) VALUES (?, ?, ?, ?)',
                   (username, color1, color2, color3))
    conn.commit()
    conn.close()

# Function to retrieve user pattern data from the database
def get_user_pattern(username):
    conn = sqlite3.connect('accounts.db')
    cursor = conn.cursor()
    cursor.execute('SELECT color1, color2, color3 FROM user_patterns WHERE username=?', (username,))
    pattern = cursor.fetchone()
    conn.close()
    return pattern

# Function to validate the login using data from the database
def validate_login():
    global user_patterns
    global max_attempts
    global invalid_attempts

    username = username_entry.get()

    conn = sqlite3.connect('accounts.db')
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM users WHERE username=?', (username,))
    user = cursor.fetchone()

    if user and locked_out == 0:
        messagebox.showinfo("Login Successful", f"Welcome, {username}!")

        # Check if the user has set up a pattern during sign-up
        stored_pattern = get_user_pattern(username)

        if stored_pattern:
            show_pattern_verification_message(username)
        else:
            show_pattern_setup_message(username)
    else:
        handle_invalid_attempt()

    conn.close()

# Function to show pattern setup message
def show_pattern_setup_message(username):
    message = (
        "To provide better security and prevent the risk of forgetting passwords, "
        "choose this feature to not have to enter a password from your next login."
    )
    messagebox.showinfo("Setup Pattern", message, icon='info')
    create_pattern(username)

# Function to show pattern verification message
def show_pattern_verification_message(username):
    pattern_verification_window = tk.Toplevel(parent)
    pattern_verification_window.title("Pattern Verification")

    # Message
    message_label = tk.Label(pattern_verification_window, text="Enter the pattern:")
    message_label.pack(side=tk.TOP, pady=10)

    # Call the function to show the pattern entry message
    show_pattern_entry_message(username, pattern_verification_window)

# Function to show pattern entry message
def show_pattern_entry_message(username, parent_window):
    global pattern_input

    pattern_input = ""  # Reset the pattern input

    # Create a frame to hold the colored buttons
    color_frame = tk.Frame(parent_window)
    color_frame.pack(side=tk.TOP)

    # Create and place color selection buttons for pattern entry
    for color in ["Red", "Blue", "Green", "Yellow", "Brown", "Orange","Black"]:
        color_button = tk.Button(color_frame, text=color, bg=color.lower(), command=lambda c=color.lower(): add_color_to_pattern_entry(c))
        color_button.pack(side=tk.LEFT, padx=5, pady=5)

    # Create and place the confirm button for pattern entry
    confirm_button = tk.Button(parent_window, text="Confirm", command=lambda: validate_pattern(username, pattern_input))
    confirm_button.pack(side=tk.BOTTOM, pady=10)

# Function to validate the entered pattern
def validate_pattern(username, entered_pattern):
    global user_patterns
    global max_attempts
    global invalid_attempts

    # Check if the entered pattern matches the user's pattern
    stored_pattern = get_user_pattern(username)

    if stored_pattern and entered_pattern == ''.join(stored_pattern):
        messagebox.showinfo("Pattern Verification", "Pattern entered successfully!")
        pattern_verification_window.destroy()
        generate_random_password(username)
    else:
        messagebox.showerror("Pattern Verification", "Incorrect pattern. Try again.")
        invalid_attempts += 1

        if invalid_attempts == max_attempts:
            lock_user_account()

# Function to add a color to the pattern during entry
def add_color_to_pattern_entry(color):
    global pattern_input
    pattern_input += color

# Function to handle invalid attempts
def handle_invalid_attempt():
    global locked_out
    global invalid_attempts

    if invalid_attempts < 3:
        locked_out=0
    
    if invalid_attempts >= 3:
        messagebox.showerror("Account Locked", "You've been locked out of your account for the day for 3 invalid tries. Try logging in again later")
        
    else :
        invalid_attempts += 1
        messagebox.showwarning("Invalid Login", f"Invalid username or password. Attempts left: {max_attempts - invalid_attempts}")
    
    
    if invalid_attempts >= max_attempts and invalid_attempts == 3:
        lock_user_account()
        invalid_attempts += 1

# Function to lock the user account
def lock_user_account():
    global locked_out_time
    locked_out = 1

    locked_out_time = time.time() + 24 * 60 * 60  # Lock the account for 24 hours
    messagebox.showerror("Account Locked", "You've been locked out of your account for the day for 3 invalid tries. Try logging in again after 24 hours.")

# Function to reset invalid attempts
def reset_attempts():
    global invalid_attempts
    invalid_attempts = 0

# Function to handle sign up
def sign_up():
    global new_signup_window

    new_userid = new_username_entry.get()
    new_password = new_password_entry.get()

    if (not new_userid) or (not new_password):
        messagebox.showerror("Sign Up Failed", "Both username and password are required.")
    else:
        if is_duplicate_account(new_userid):
            messagebox.showerror("Sign Up Failed", "Account already exists. Please choose a different username and password.")
        else:
            insert_user(new_userid, new_password)
            messagebox.showinfo("Sign Up Successful", "Account created successfully")
            show_pattern_setup_message(new_userid)
            add_color_to_pattern(color)
            confirm_pattern_creation(new_userid)
            
            new_signup_window.destroy()
            create_signup_window()  # Recreate the signup window
            parent.deiconify()  # Show the main login window

# Function to check if the account already exists in the database
def is_duplicate_account(username):
    conn = sqlite3.connect('accounts.db')
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM users WHERE username=?', (username,))
    user = cursor.fetchone()
    conn.close()
    return user is not None

# Function to create a new signup window
def create_signup_window():
    global new_signup_window

    new_signup_window = tk.Toplevel(parent)
    new_signup_window.title("Sign Up")

    # Create and place the new username label and entry in the sign-up window
    new_username_label = tk.Label(new_signup_window, text="New Username:")
    new_username_label.pack()

    new_username_entry = tk.Entry(new_signup_window)
    new_username_entry.pack()

    # Create and place the new password label and entry in the sign-up window
    new_password_label = tk.Label(new_signup_window, text="New Password:")
    new_password_label.pack()

    new_password_entry = tk.Entry(new_signup_window, show="*")  # Show asterisks for password
    new_password_entry.pack()

    # Create and place the sign-up button in the sign-up window
    confirm_signup_button = tk.Button(new_signup_window, text="Confirm Sign Up", command=sign_up)
    confirm_signup_button.pack()

    # Hide the new sign-up window initially
    new_signup_window.withdraw()

# Function to create the pattern
def create_pattern(username):
    global pattern_creation_window
    global user_patterns

    pattern_creation_window = tk.Toplevel(parent)
    pattern_creation_window.title("Pattern Setup")

    # Message
    message_label = tk.Label(pattern_creation_window, text="Choose 3 colors out of 6 to create a pattern:")
    message_label.pack(side=tk.TOP, pady=10)

    # Create and place color selection buttons for pattern creation
    for color in ["Red", "Blue", "Green", "Yellow", "Brown", "Orange","Black"]:
        color_button = tk.Button(pattern_creation_window, text=color, bg=color.lower(), command=lambda c=color.lower(): add_color_to_pattern(c))
        color_button.pack(side=tk.LEFT, padx=5, pady=5)

    # Create and place the confirm button for pattern creation
    confirm_button = tk.Button(pattern_creation_window, text="Confirm", command=lambda: confirm_pattern_creation(username))
    confirm_button.pack(side=tk.BOTTOM, pady=10)

    # List to store the selected colors for pattern creation
    user_patterns[username] = []

# Function to add a color to the pattern during creation
def add_color_to_pattern(color):
    global user_patterns

    # Limit the pattern to 3 colors
    if len(user_patterns[list(user_patterns.keys())[0]]) < 3:
        user_patterns[list(user_patterns.keys())[0]].append(color)

# Function to confirm the pattern creation
def confirm_pattern_creation(username):
    global user_patterns
    global pattern_creation_window

    # Check if the user has selected exactly 3 colors for the pattern
    if len(user_patterns[username]) == 3:
        insert_user_pattern(username, *user_patterns[username])  # Insert pattern into the database
        messagebox.showinfo("Pattern Setup", "Pattern created successfully!")
        pattern_creation_window.destroy()
        parent.deiconify()  # Show the main login window
    else:
        messagebox.showerror("Pattern Setup", "Please select exactly 3 colors for the pattern.")

# Function to verify the pattern
def verify_pattern(username):
    global user_patterns
    global max_attempts
    global invalid_attempts

    if username in user_patterns:
        pattern_verification_window = tk.Toplevel(parent)
        pattern_verification_window.title("Pattern Verification")

        # Message
        message_label = tk.Label(pattern_verification_window, text="Enter the pattern:")
        message_label.pack(side=tk.TOP, pady=10)

        # Call the function to show the pattern entry message
        show_pattern_entry_message(username, pattern_verification_window)
    else:
        # No pattern set up, generate a random password and log in
        generate_random_password(username)

# Function to generate a random password and log in
def generate_random_password(username):
    global pattern_verification_window

    # Generate a random password
    password_length = 12
    characters = "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789!@#$%^&*()-=_+"
    random_password = ''.join(random.choice(characters) for i in range(password_length))

    messagebox.showinfo("Password Generated", f"Random password generated: {random_password}")
    pattern_verification_window.destroy()

# At the start, create the database tables
create_tables()

# Create the main window
parent = tk.Tk()
parent.title("Login Form")

# List to store user patterns
user_patterns = {}

# Variables for pattern login
user_pattern = ""
max_attempts = 3
invalid_attempts = 0
locked_out_time = 0
pattern_input = ""
locked_out = 0

# Create and place the username label and entry
username_label = tk.Label(parent, text="Userid:")
username_label.pack()

username_entry = tk.Entry(parent)
username_entry.pack()


# Create and place the login button
login_button = tk.Button(parent, text="Login", command=validate_login)
login_button.pack()

# Create and place the sign-up button
signup_button = tk.Button(parent, text="Sign Up", command=lambda: new_signup_window.deiconify())
signup_button.pack()

# Create a new sign-up window
new_signup_window = tk.Toplevel(parent)
new_signup_window.title("Sign Up")

# Create and place the new username label and entry in the sign-up window
new_username_label = tk.Label(new_signup_window, text="New Username:")
new_username_label.pack()

new_username_entry = tk.Entry(new_signup_window)
new_username_entry.pack()

# Create and place the new password label and entry in the sign-up window
new_password_label = tk.Label(new_signup_window, text="New Password:")
new_password_label.pack()

new_password_entry = tk.Entry(new_signup_window, show="*")  # Show asterisks for password
new_password_entry.pack()

# Create and place the sign-up button in the sign-up window
confirm_signup_button = tk.Button(new_signup_window, text="Confirm Sign Up", command=sign_up)
confirm_signup_button.pack()

# Hide the new sign-up window initially
new_signup_window.withdraw()

# Start the Tkinter event loop
parent.mainloop()