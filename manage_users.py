import customtkinter as ctk
from tkinter import messagebox
import sqlite3
import subprocess
import sys

logged_in_email = ""

if len(sys.argv) > 1:
    logged_in_email = sys.argv[1]

# -----------------------------
# Window
# -----------------------------
ctk.set_appearance_mode("light")
ctk.set_default_color_theme("blue")

app = ctk.CTk()
app.title("Manage Users")
app.geometry("900x650")
app.resizable(True, True)
app.minsize(700, 500)

search_var = ctk.StringVar()

# Back button
def go_back():
    app.destroy()

top_frame = ctk.CTkFrame(app, fg_color="transparent")
top_frame.pack(fill="x", padx=10, pady=(10, 0))

back_btn = ctk.CTkButton(
    top_frame, text="⬅ Back to Dashboard", width=160, height=32,
    font=("Arial", 12, "bold"), fg_color="#546E7A", hover_color="#37474F",
    command=go_back
)
back_btn.pack(side="left")

# -----------------------------
# Heading
# -----------------------------
title = ctk.CTkLabel(
    app,
    text="👥 Manage Users",
    font=("Arial", 28, "bold"),
    text_color="#1565C0"
)

title.pack(pady=(10, 15))


search_entry = ctk.CTkEntry(
    app,
    width=350,
    height=35,
    placeholder_text="🔍 Search by Name or Email",
    textvariable=search_var
)

search_entry.pack(pady=(0,15))

search_entry.bind(
    "<KeyRelease>",
    lambda event: load_users()
)


# -----------------------------
# Table Frame
# -----------------------------
table_frame = ctk.CTkFrame(
    app,
    fg_color="transparent"
)

table_frame.pack(
    fill="both",
    expand=True,
    padx=20,
    pady=10
)

def change_role(email):

    conn = sqlite3.connect("users.db")
    cursor = conn.cursor()

    cursor.execute(
        "SELECT role FROM users WHERE email=?",
        (email,)
    )

    current_role = cursor.fetchone()[0]

    if current_role == "user":
        new_role = "admin"
    else:
        new_role = "user"

    cursor.execute(
        "UPDATE users SET role=? WHERE email=?",
        (new_role, email)
    )

    conn.commit()
    conn.close()

    load_users()

#_______________ DELET THE USER____________________

def delete_user(email):

    answer = messagebox.askyesno(
        "Delete User",
        "Are you sure you want to delete this user?"
    )

    if not answer:
        return

    conn = sqlite3.connect("users.db")
    cursor = conn.cursor()

    cursor.execute(
        "DELETE FROM users WHERE email=?",
        (email,)
    )

    conn.commit()
    conn.close()

    messagebox.showinfo(
        "Success",
        "User deleted successfully."
    )

    load_users()


# -----------------------------
# Load Users
# -----------------------------
def load_users():

    # Clear previous table
    for widget in table_frame.winfo_children():
        widget.destroy()

    conn = sqlite3.connect("users.db")
    cursor = conn.cursor()

    search_text = search_var.get()

    cursor.execute(
        """
        SELECT name, email, role
        FROM users
        WHERE name LIKE ? OR email LIKE ?
        """,
        (
            f"%{search_text}%",
            f"%{search_text}%"
        )
    )

    users = cursor.fetchall()
    conn.close()

    # -----------------------------
    # Header
    # -----------------------------
    headers = ["Name", "Email", "Role", "Change Role", "Delete"]
    for col, header in enumerate(headers):

        lbl = ctk.CTkLabel(
            table_frame,
            text=header,
            font=("Arial",16,"bold"),
            width=250,
            anchor="center"
        )

        lbl.grid(
            row=0,
            column=col,
            padx=5,
            pady=10
        )

    # -----------------------------
    # User Data
    # -----------------------------
    row = 1

    for user in users:

        name_label = ctk.CTkLabel(
            table_frame,
            text=user[0],
            width=250
        )

        name_label.grid(
            row=row,
            column=0,
            padx=5,
            pady=8
        )

        #______ADD DETETE BUTTON________
        delete_btn = ctk.CTkButton(
            table_frame,
            text="🗑 Delete",
            width=100,
            fg_color="#D32F2F",
            hover_color="#B71C1C",
            command=lambda email=user[1]: delete_user(email)
        )

        # Prevent deleting yourself
        # Don't allow deleting any admin
        if user[2] == "admin":
            delete_btn.configure(
                state="disabled",
                text="Admin"
            )

        delete_btn.grid(
            row=row,
            column=4,
            padx=5,
            pady=8
        )

        email_label = ctk.CTkLabel(
            table_frame,
            text=user[1],
            width=250
        )

        email_label.grid(
            row=row,
            column=1,
            padx=5,
            pady=8
        )

        role_label = ctk.CTkLabel(
            table_frame,
            text=user[2],
            width=120
        )

        role_label.grid(
            row=row,
            column=2,
            padx=5,
            pady=8
        )
        change_btn = ctk.CTkButton(
            table_frame,
            text="Change Role",
            width=120,
            command=lambda email=user[1]: change_role(email)
        )

        # Disable button for logged-in admin
        if user[1] == logged_in_email:
            change_btn.configure(
                state="disabled",
                text="Current User"
            )

        change_btn.grid(
            row=row,
            column=3,
            padx=5,
            pady=8
        )

        row += 1


# -----------------------------
# Refresh Button
# -----------------------------
refresh_btn = ctk.CTkButton(
    app,
    text="🔄 Refresh",
    width=180,
    command=load_users
)

refresh_btn.pack(pady=15)

# -----------------------------
# Initial Load
# -----------------------------
load_users()

# -----------------------------
# Run
# -----------------------------
app.mainloop()