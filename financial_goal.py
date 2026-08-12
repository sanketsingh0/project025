import customtkinter as ctk
from tkinter import ttk, messagebox
import sqlite3
import subprocess
import sys
from datetime import datetime

# -------------------------------------------------
# Logged In User
# -------------------------------------------------

user_email = ""

if len(sys.argv) > 1:
    user_email = sys.argv[1]

if user_email == "":
    messagebox.showerror(
        "Error",
        "No logged-in user found."
    )
    sys.exit()


# -------------------------------------------------
# Database
# -------------------------------------------------

conn = sqlite3.connect("users.db")

cursor = conn.cursor()


# -------------------------------------------------
# Clear Fields
# -------------------------------------------------

def clear_fields():

    goal_entry.delete(0, "end")

    target_entry.delete(0, "end")

    saved_entry.delete(0, "end")

    priority_combo.set("Medium")

    date_entry.delete(0, "end")

    date_entry.insert(
        0,
        datetime.now().strftime("%d/%m/%Y")
    )


# -------------------------------------------------
# Load Goals
# -------------------------------------------------

def load_goals():

    for row in goal_table.get_children():

        goal_table.delete(row)

    cursor.execute("""

    SELECT

        goal_id,

        goal_name,

        target_amount,

        saved_amount,

        priority,

        status

    FROM financial_goals

    WHERE user_id=(

        SELECT id

        FROM users

        WHERE email=?

    )

    ORDER BY goal_id DESC

    """, (user_email,))

    rows = cursor.fetchall()

    for row in rows:

        goal_id = row[0]

        goal_name = row[1]

        target = row[2]

        saved = row[3]

        priority = row[4]

        status = row[5]

        remaining = target - saved

        progress = (saved / target) * 100 if target > 0 else 0

        goal_table.insert(

            "",

            "end",

            values=(

                goal_id,

                goal_name,

                target,

                saved,

                remaining,

                f"{progress:.1f}%",

                priority,

                status

            )

        )

# -------------------------------------------------
# Save Goal
# -------------------------------------------------

def save_goal():

    goal = goal_entry.get().strip()

    target = target_entry.get().strip()

    saved = saved_entry.get().strip()

    target_date = date_entry.get().strip()

    priority = priority_combo.get()

    if goal == "" or target == "" or saved == "":

        messagebox.showerror(
            "Error",
            "All fields are required."
        )

        return

    try:

        target = float(target)

        saved = float(saved)

    except:

        messagebox.showerror(
            "Error",
            "Amounts must be numeric."
        )

        return

    cursor.execute(
        "SELECT id FROM users WHERE email=?",
        (user_email,)
    )

    row = cursor.fetchone()

    if row is None:

        messagebox.showerror(
            "Error",
            "Logged-in user not found."
        )

        return

    user_id = row[0]

    cursor.execute("""

    INSERT INTO financial_goals(

        user_id,

        goal_name,

        target_amount,

        saved_amount,

        target_date,

        priority,

        created_at

    )

    VALUES(?,?,?,?,?,?,?)

    """, (

        user_id,

        goal,

        target,

        saved,

        target_date,

        priority,

        datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    ))

    conn.commit()

    load_goals()

    clear_fields()

    messagebox.showinfo(

        "Success",

        "Goal Saved Successfully."

    )



# -------------------------------------------------
# Window
# -------------------------------------------------

ctk.set_appearance_mode("light")

ctk.set_default_color_theme("blue")

app = ctk.CTk()

app.title("Financial Goal Planning")

app.geometry("1200x750")

app.resizable(True, True)

# -------------------------------------------------
# Back Button
# -------------------------------------------------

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

# -------------------------------------------------
# Heading
# -------------------------------------------------

heading = ctk.CTkLabel(

    app,

    text="🎯 Financial Goal Planning",

    font=("Arial",30,"bold"),

    text_color="#1565C0"

)

heading.pack(pady=(5, 10))

# -------------------------------------------------
# Main Frame
# -------------------------------------------------

main_frame = ctk.CTkFrame(app)

main_frame.pack(

    fill="both",

    expand=True,

    padx=20,

    pady=10

)

# -------------------------------------------------
# Goal Name
# -------------------------------------------------

goal_label = ctk.CTkLabel(
    main_frame,
    text="Goal Name",
    font=("Arial", 15, "bold")
)

goal_label.grid(
    row=0,
    column=0,
    padx=20,
    pady=15,
    sticky="w"
)

goal_entry = ctk.CTkEntry(
    main_frame,
    width=250,
    placeholder_text="Example: Buy Laptop"
)

goal_entry.grid(
    row=0,
    column=1,
    padx=10,
    pady=15
)

# -------------------------------------------------
# Target Amount
# -------------------------------------------------

target_label = ctk.CTkLabel(
    main_frame,
    text="Target Amount",
    font=("Arial", 15, "bold")
)

target_label.grid(
    row=1,
    column=0,
    padx=20,
    pady=15,
    sticky="w"
)

target_entry = ctk.CTkEntry(
    main_frame,
    width=250,
    placeholder_text="Enter Target Amount"
)

target_entry.grid(
    row=1,
    column=1,
    padx=10,
    pady=15
)

# -------------------------------------------------
# Saved Amount
# -------------------------------------------------

saved_label = ctk.CTkLabel(
    main_frame,
    text="Saved Amount",
    font=("Arial", 15, "bold")
)

saved_label.grid(
    row=2,
    column=0,
    padx=20,
    pady=15,
    sticky="w"
)

saved_entry = ctk.CTkEntry(
    main_frame,
    width=250,
    placeholder_text="Current Savings"
)

saved_entry.grid(
    row=2,
    column=1,
    padx=10,
    pady=15
)

# -------------------------------------------------
# Target Date
# -------------------------------------------------

date_label = ctk.CTkLabel(
    main_frame,
    text="Target Date",
    font=("Arial", 15, "bold")
)

date_label.grid(
    row=3,
    column=0,
    padx=20,
    pady=15,
    sticky="w"
)

date_entry = ctk.CTkEntry(
    main_frame,
    width=250
)

date_entry.grid(
    row=3,
    column=1,
    padx=10,
    pady=15
)

date_entry.insert(
    0,
    datetime.now().strftime("%d/%m/%Y")
)

# -------------------------------------------------
# Priority
# -------------------------------------------------

priority_label = ctk.CTkLabel(
    main_frame,
    text="Priority",
    font=("Arial", 15, "bold")
)

priority_label.grid(
    row=4,
    column=0,
    padx=20,
    pady=15,
    sticky="w"
)

priority_combo = ctk.CTkComboBox(
    main_frame,
    values=[
        "High",
        "Medium",
        "Low"
    ],
    width=250
)

priority_combo.grid(
    row=4,
    column=1,
    padx=10,
    pady=15
)

priority_combo.set("Medium")

# -------------------------------------------------
# Save Goal Button
# -------------------------------------------------

save_btn = ctk.CTkButton(
    main_frame,
    text="🎯 Save Goal",
    command=save_goal,
    width=250,
    height=40,
    font=("Arial", 15, "bold"),
    fg_color="#1565C0",
    hover_color="#0D47A1"
)

save_btn.grid(
    row=5,
    column=0,
    columnspan=2,
    pady=20
)

# -------------------------------------------------
# Goal History
# -------------------------------------------------

history_label = ctk.CTkLabel(
    main_frame,
    text="Goal History",
    font=("Arial",18,"bold")
)

history_label.grid(
    row=6,
    column=0,
    columnspan=8,
    pady=(20,10)
)

columns = (
    "ID",
    "Goal",
    "Target",
    "Saved",
    "Remaining",
    "Progress",
    "Priority",
    "Status"
)

goal_table = ttk.Treeview(
    main_frame,
    columns=columns,
    show="headings",
    height=12
)

for col in columns:
    goal_table.heading(col, text=col)

goal_table.column("ID", width=60, anchor="center")
goal_table.column("Goal", width=180, anchor="center")
goal_table.column("Target", width=120, anchor="center")
goal_table.column("Saved", width=120, anchor="center")
goal_table.column("Remaining", width=120, anchor="center")
goal_table.column("Progress", width=100, anchor="center")
goal_table.column("Priority", width=100, anchor="center")
goal_table.column("Status", width=120, anchor="center")

goal_table.grid(
    row=7,
    column=0,
    columnspan=8,
    padx=20,
    pady=10,
    sticky="nsew"
)

scrollbar = ttk.Scrollbar(
    main_frame,
    orient="vertical",
    command=goal_table.yview
)

goal_table.configure(
    yscrollcommand=scrollbar.set
)

scrollbar.grid(
    row=7,
    column=8,
    sticky="ns"
)

main_frame.grid_rowconfigure(7, weight=1)

for i in range(8):
    main_frame.grid_columnconfigure(i, weight=1)

load_goals()

app.mainloop()