import tkinter as tk
from tkinter import messagebox
import sqlite3
import bcrypt
from datetime import datetime
from launcher import launch
from app_paths import database_path



# -----------------------------
# Login Function
# -----------------------------
def login():

    email = email_entry.get()
    password = password_entry.get()
    selected_login = login_type.get()

    if email == "" or password == "":
        messagebox.showerror("Error", "All fields are required")
        return

    conn = sqlite3.connect(database_path())
    cursor = conn.cursor()

    cursor.execute(
        "SELECT * FROM users WHERE email=?",
        (email,)
    )

    user = cursor.fetchone()

    if user:

        role = user[14]
        stored_password = user[3]

        if bcrypt.checkpw(
            password.encode("utf-8"),
            stored_password.encode("utf-8")
        ):

            # Check Login Type
            if selected_login != role:

                if role == "admin":
                    messagebox.showerror(
                        "Access Denied",
                        "This is an Admin account.\nPlease select Admin Login."
                    )
                else:
                    messagebox.showerror(
                        "Access Denied",
                        "This is a User account.\nPlease select User Login."
                    )

                conn.close()
                return

            # Current Login Time
            current_time = datetime.now().strftime("%d-%m-%Y %I:%M:%S %p")

            cursor.execute(
                """
                INSERT INTO login_history
                (user_email, login_time)
                VALUES (?, ?)
                """,
                (email, current_time)
            )

            cursor.execute(
                "UPDATE users SET last_login=? WHERE email=?",
                (current_time, email)
            )

            conn.commit()

            messagebox.showinfo("Success", "Login Successful")

            launch(
                "dashboard.py",
                user[1],      # Name
                current_time, # Last Login
                user[2],      # Email
                role          # Role
            )

            root.destroy()

        else:
            messagebox.showerror(
                "Error",
                "Invalid Email or Password"
            )

    else:
        messagebox.showerror(
            "Error",
            "Invalid Email or Password"
        )

    conn.close()
# -----------------------------
# Open Registration Window
# -----------------------------
def open_register():
    launch("register.py")


# -----------------------------
# Open Forgot Password Window
# -----------------------------
def open_forgot_password():
    launch("forget_password.py")


# -----------------------------
# Main Window
# -----------------------------
root = tk.Tk()

login_type = tk.StringVar(value="user")


root.title("Login")
root.geometry("420x430")
root.resizable(False, False)


# -----------------------------
# Heading
# -----------------------------
heading = tk.Label(
    root,
    text="USER LOGIN",
    font=("Arial", 18, "bold")
)

heading.pack(pady=20)


#______________ADDING USER CHANGE OPTION___________+
# -----------------------------
# Login Type
# -----------------------------
login_frame = tk.Frame(root)
login_frame.pack(pady=5)

tk.Label(
    login_frame,
    text="Login As:",
    font=("Arial", 11, "bold")
).pack(side="left", padx=10)

tk.Radiobutton(
    login_frame,
    text="👤 User",
    variable=login_type,
    value="user"
).pack(side="left", padx=5)

tk.Radiobutton(
    login_frame,
    text="👨‍💼 Admin",
    variable=login_type,
    value="admin"
).pack(side="left", padx=5)


# -----------------------------
# Email
# -----------------------------
tk.Label(root, text="Email").pack()

email_entry = tk.Entry(root, width=35)
email_entry.pack(pady=5)


# -----------------------------
# Password
# -----------------------------
tk.Label(root, text="Password").pack()

password_frame = tk.Frame(root)
password_frame.pack(pady=5)

password_entry = tk.Entry(
    password_frame,
    show="*",
    width=30
)

password_entry.pack(side="left")

password_entry.bind("<Return>", lambda event: login())



show_password = tk.BooleanVar()

show_checkbox = tk.Checkbutton(
    password_frame,
    text="Show",
    variable=show_password,
    command=lambda: password_entry.config(
        show="" if show_password.get() else "*"
    )
)

show_checkbox.pack(side="left", padx=5)

# -----------------------------
# Login Button
# -----------------------------
login_button = tk.Button(
    root,
    text="Login",
    command=login,
    bg="green",
    fg="white",
    width=20
)

login_button.pack(pady=15)


# -----------------------------
# Register Button
# -----------------------------
register_button = tk.Button(
    root,
    text="Create Account",
    command=open_register,
    fg="blue",
    cursor="hand2"
)

register_button.pack()


# ________________________Forgot Password Button____________________
forgot_button = tk.Button(
    root,
    text="Forgot Password",
    command=open_forgot_password,
    fg="blue",
    cursor="hand2"
)

forgot_button.pack(pady=5)

root.mainloop()