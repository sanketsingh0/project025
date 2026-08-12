import tkinter as tk
from tkinter import messagebox
import sqlite3
import bcrypt
import re
import sys
from app_paths import database_path

# Get email from verify_otp.py
email = sys.argv[1]


def update_password():

    new_password = new_password_entry.get().strip()
    confirm_password = confirm_entry.get().strip()

    if new_password == "" or confirm_password == "":
        messagebox.showerror(
            "Error",
            "All fields are required."
        )
        return

    # Strong Password Validation
    password_pattern = (
        r"^(?=.*[a-z])"
        r"(?=.*[A-Z])"
        r"(?=.*\d)"
        r"(?=.*[@$!%*?&])"
        r"[A-Za-z\d@$!%*?&]{8,}$"
    )

    if not re.match(password_pattern, new_password):
        messagebox.showerror(
            "Weak Password",
            "Password must contain:\n\n"
            "• Minimum 8 characters\n"
            "• One uppercase letter\n"
            "• One lowercase letter\n"
            "• One number\n"
            "• One special character"
        )
        return

    if new_password != confirm_password:
        messagebox.showerror(
            "Error",
            "Passwords do not match."
        )
        return

    conn = sqlite3.connect(database_path())
    cursor = conn.cursor()

    hashed_password = bcrypt.hashpw(
        new_password.encode("utf-8"),
        bcrypt.gensalt()
    ).decode("utf-8")

    cursor.execute(
        "UPDATE users SET password=? WHERE email=?",
        (hashed_password, email)
    )

    conn.commit()
    conn.close()

    messagebox.showinfo(
        "Success",
        "Password Updated Successfully."
    )

    root.destroy()


# ---------------- Window ----------------

root = tk.Tk()

root.title("Reset Password")
root.geometry("420x320")
root.resizable(False, False)

heading = tk.Label(
    root,
    text="RESET PASSWORD",
    font=("Arial", 18, "bold")
)
heading.pack(pady=20)

tk.Label(
    root,
    text="New Password"
).pack()

new_password_frame = tk.Frame(root)
new_password_frame.pack()

new_password_entry = tk.Entry(
    new_password_frame,
    show="*",
    width=30
)
new_password_entry.pack(side="left")

show_new = tk.BooleanVar()

tk.Checkbutton(
    new_password_frame,
    text="Show",
    variable=show_new,
    command=lambda: new_password_entry.config(
        show="" if show_new.get() else "*"
    )
).pack(side="left", padx=5)

tk.Label(
    root,
    text="Confirm Password"
).pack(pady=(10, 0))

confirm_frame = tk.Frame(root)
confirm_frame.pack()

confirm_entry = tk.Entry(
    confirm_frame,
    show="*",
    width=30
)
confirm_entry.pack(side="left")

show_confirm = tk.BooleanVar()

tk.Checkbutton(
    confirm_frame,
    text="Show",
    variable=show_confirm,
    command=lambda: confirm_entry.config(
        show="" if show_confirm.get() else "*"
    )
).pack(side="left", padx=5)

confirm_entry.bind(
    "<Return>",
    lambda event: update_password()
)

tk.Button(
    root,
    text="Update Password",
    command=update_password,
    bg="green",
    fg="white",
    width=20
).pack(pady=25)

root.mainloop()