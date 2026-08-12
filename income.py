import customtkinter as ctk
from tkinter import ttk, messagebox
import sqlite3
import sys
from datetime import datetime
from app_paths import database_path

# -------------------------------------------------
# Logged In User
# -------------------------------------------------

user_email = ""

if len(sys.argv) > 1:
    user_email = sys.argv[1]

if not user_email:
    messagebox.showerror(
        "Error",
        "No logged-in user found."
    )
    sys.exit()

# -------------------------------------------------
# Database
# -------------------------------------------------

conn = sqlite3.connect(database_path())
cursor = conn.cursor()

# -------------------------------------------------
# Current Date
# -------------------------------------------------

def today():

    return datetime.now().strftime("%Y-%m-%d")


# -------------------------------------------------
# Clear Fields
# -------------------------------------------------

def clear_fields():

    source_combo.set("Salary")

    amount_entry.delete(0, "end")

    description_entry.delete(0, "end")

    recurring_combo.set("No")

    date_entry.delete(0, "end")

    date_entry.insert(0, today())

# -------------------------------------------------
# Add Income
# -------------------------------------------------

def add_income():

    source = source_combo.get()

    amount = amount_entry.get().strip()

    description = description_entry.get().strip()

    income_date = date_entry.get().strip()

    recurring = recurring_combo.get()

    if amount == "":

        messagebox.showerror(
            "Error",
            "Amount is required."
        )

        return

    try:

        amount = float(amount)

    except:

        messagebox.showerror(
            "Error",
            "Amount must be numeric."
        )

        return

    cursor.execute("""

    INSERT INTO income(

        user_email,

        source,

        amount,

        description,

        income_date,

        is_recurring,

        created_at

    )

    VALUES(?,?,?,?,?,?,?)

    """,(

        user_email,

        source,

        amount,

        description,

        income_date,

        recurring,

        datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    ))

    conn.commit()

    load_income()

    clear_fields()

    messagebox.showinfo(
        "Success",

        "Income Added Successfully."

    )

# -------------------------------------------------
# Load Income
# -------------------------------------------------

def load_income():

    for row in income_table.get_children():

        income_table.delete(row)

    cursor.execute("""

    SELECT

        income_id,

        source,

        amount,

        income_date,

        is_recurring

    FROM income

    WHERE user_email=?

    ORDER BY income_id DESC

    """,(user_email,))

    rows = cursor.fetchall()

    for row in rows:

        income_table.insert("", "end", values=row)

# -------------------------------------------------
# Window
# -------------------------------------------------

ctk.set_appearance_mode("light")
ctk.set_default_color_theme("blue")

app = ctk.CTk()

app.title("Income Management")

app.geometry("1100x720")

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
    text="💰 Income Management",
    font=("Arial",30,"bold"),
    text_color="#1565C0"
)

heading.pack(pady=(5, 15))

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
# Income Source
# -------------------------------------------------

source_label = ctk.CTkLabel(
    main_frame,
    text="Income Source",
    font=("Arial",15,"bold")
)

source_label.grid(
    row=0,
    column=0,
    padx=20,
    pady=15,
    sticky="w"
)

source_combo = ctk.CTkComboBox(
    main_frame,
    width=250,
    values=[
        "Salary",
        "Business",
        "Freelancing",
        "Scholarship",
        "Pocket Money",
        "Interest",
        "Other"
    ]
)

source_combo.grid(
    row=0,
    column=1,
    padx=10,
    pady=15
)

source_combo.set("Salary")

# -------------------------------------------------
# Amount
# -------------------------------------------------

amount_label = ctk.CTkLabel(
    main_frame,
    text="Amount",
    font=("Arial",15,"bold")
)

amount_label.grid(
    row=1,
    column=0,
    padx=20,
    pady=15,
    sticky="w"
)

amount_entry = ctk.CTkEntry(
    main_frame,
    width=250,
    placeholder_text="Enter Amount"
)

amount_entry.grid(
    row=1,
    column=1,
    padx=10,
    pady=15
)

# -------------------------------------------------
# Date
# -------------------------------------------------

date_label = ctk.CTkLabel(
    main_frame,
    text="Income Date",
    font=("Arial",15,"bold")
)

date_label.grid(
    row=2,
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
    row=2,
    column=1,
    padx=10,
    pady=15
)

date_entry.insert(0, today())

# -------------------------------------------------
# Description
# -------------------------------------------------

description_label = ctk.CTkLabel(
    main_frame,
    text="Description",
    font=("Arial",15,"bold")
)

description_label.grid(
    row=3,
    column=0,
    padx=20,
    pady=15,
    sticky="w"
)

description_entry = ctk.CTkEntry(
    main_frame,
    width=250,
    placeholder_text="Description"
)

description_entry.grid(
    row=3,
    column=1,
    padx=10,
    pady=15
)

# -------------------------------------------------
# Recurring
# -------------------------------------------------

recurring_label = ctk.CTkLabel(
    main_frame,
    text="Recurring",
    font=("Arial",15,"bold")
)

recurring_label.grid(
    row=4,
    column=0,
    padx=20,
    pady=15,
    sticky="w"
)

recurring_combo = ctk.CTkComboBox(
    main_frame,
    width=250,
    values=[
        "Yes",
        "No"
    ]
)

recurring_combo.grid(
    row=4,
    column=1,
    padx=10,
    pady=15
)

recurring_combo.set("No")


# -------------------------------------------------
# Add Income Button
# -------------------------------------------------

add_btn = ctk.CTkButton(

    main_frame,

    text="💰 Add Income",

    width=250,

    height=40,

    font=("Arial",15,"bold"),

    fg_color="#2E7D32",

    hover_color="#1B5E20",

    command=add_income

)

# -------------------------------------------------
# Income History
# -------------------------------------------------

history_label = ctk.CTkLabel(

    main_frame,

    text="Income History",

    font=("Arial",18,"bold")

)

history_label.grid(

    row=6,

    column=0,

    columnspan=4,

    pady=(20,10)

)
columns = (

    "ID",

    "Source",

    "Amount",

    "Date",

    "Recurring"

)
income_table = ttk.Treeview(

    main_frame,

    columns=columns,

    show="headings",

    height=12

)

for col in columns:

    income_table.heading(col, text=col)


income_table.column("ID",width=70,anchor="center")

income_table.column("Source",width=180,anchor="center")

income_table.column("Amount",width=120,anchor="center")

income_table.column("Date", width=150,anchor="center")

income_table.column("Recurring",width=120,anchor="center")

income_table.grid(

    row=7,

    column=0,

    columnspan=4,

    padx=20,

    pady=10,

    sticky="nsew"

)

scrollbar = ttk.Scrollbar(

    main_frame,

    orient="vertical",

    command=income_table.yview

)

income_table.configure(

    yscrollcommand=scrollbar.set

)

scrollbar.grid(

    row=7,

    column=4,

    sticky="ns"

)

add_btn.grid(

    row=5,

    column=0,

    columnspan=2,

    pady=20

)


load_income()


app.mainloop()