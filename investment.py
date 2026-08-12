import os
import customtkinter as ctk
from tkinter import ttk, messagebox
import sqlite3
import subprocess
import sys
from datetime import datetime

# -------------------------------------------------
# Logged In User
# -------------------------------------------------

user_email = os.getenv("EMAIL", "")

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

    investment_type.set("Stock")

    name_entry.delete(0, "end")

    quantity_entry.delete(0, "end")

    buy_entry.delete(0, "end")

    current_entry.delete(0, "end")

    date_entry.delete(0, "end")

    date_entry.insert(
        0,
        datetime.now().strftime("%d/%m/%Y")
    )

# -------------------------------------------------
# Load Investments
# -------------------------------------------------

def load_investments():

    for row in investment_table.get_children():

        investment_table.delete(row)

    cursor.execute("""

    SELECT

        investment_id,

        investment_type,

        investment_name,

        quantity,

        buy_price,

        current_price

    FROM investments

    WHERE user_id=(

        SELECT id

        FROM users

        WHERE email=?

    )

    ORDER BY investment_id DESC

    """, (user_email,))

    rows = cursor.fetchall()

    for row in rows:

        investment_id = row[0]

        investment_type = row[1]

        investment_name = row[2]

        quantity = row[3]

        buy_price = row[4]

        current_price = row[5]

        current_value = quantity * current_price

        profit_loss = (current_price - buy_price) * quantity

        investment_table.insert(

            "",

            "end",

            values=(

                investment_id,

                investment_type,

                investment_name,

                quantity,

                buy_price,

                current_price,

                current_value,

                profit_loss

            )

        )

# -------------------------------------------------
# Delete Investment
# -------------------------------------------------

def delete_investment():

    selected = investment_table.selection()

    if not selected:

        messagebox.showerror(
            "Error",
            "Please select an investment to delete."
        )
        return

    if not messagebox.askyesno(
        "Confirm Delete",
        "Are you sure you want to delete this investment?"
    ):
        return

    item = investment_table.item(selected[0])
    investment_id = item["values"][0]

    cursor.execute(
        "DELETE FROM investments WHERE investment_id=?",
        (investment_id,)
    )
    conn.commit()

    load_investments()

    messagebox.showinfo(
        "Success",
        "Investment Deleted Successfully."
    )

# -------------------------------------------------
# Add Investment
# -------------------------------------------------

def add_investment():

    inv_type = investment_type.get()

    inv_name = name_entry.get().strip()

    quantity = quantity_entry.get().strip()

    buy_price = buy_entry.get().strip()

    current_price = current_entry.get().strip()

    purchase_date = date_entry.get().strip()

    # ---------------- Validation ----------------

    if (
        inv_name == "" or
        quantity == "" or
        buy_price == "" or
        current_price == ""
    ):

        messagebox.showerror(
            "Error",
            "All fields are required."
        )
        return

    try:

        quantity = float(quantity)
        buy_price = float(buy_price)
        current_price = float(current_price)

    except:

        messagebox.showerror(
            "Error",
            "Quantity and Prices must be numeric."
        )
        return

    # ---------------- Get User ID ----------------

    cursor.execute(
        """
        SELECT id
        FROM users
        WHERE email=?
        """,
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

    # ---------------- Save Investment ----------------

    cursor.execute(
        """
        INSERT INTO investments(

            user_id,

            investment_type,

            investment_name,

            quantity,

            buy_price,

            current_price,

            purchase_date,

            created_at

        )

        VALUES(?,?,?,?,?,?,?,?)
        """,

        (

            user_id,

            inv_type,

            inv_name,

            quantity,

            buy_price,

            current_price,

            purchase_date,

            datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        )

    )

    conn.commit()

    load_investments()

    clear_fields()

    messagebox.showinfo(

        "Success",

        "Investment Added Successfully."

    )

# -------------------------------------------------
# Window
# -------------------------------------------------

ctk.set_appearance_mode("light")

ctk.set_default_color_theme("blue")

app = ctk.CTk()

app.title("Investment Portfolio")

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

    text="📈 Investment Portfolio",

    font=("Arial", 30, "bold"),

    text_color="#1565C0"

)

heading.pack(pady=(5, 10))
# -------------------------------------------------
# Main Frame
# -------------------------------------------------

main_frame = ctk.CTkFrame(app)

main_frame.pack(

    padx=20,

    pady=10,

    fill="both",

    expand=True

)


# -------------------------------------------------
# Investment Type
# -------------------------------------------------

type_label = ctk.CTkLabel(

    main_frame,

    text="Investment Type",

    font=("Arial",15,"bold")

)

type_label.grid(

    row=0,

    column=0,

    padx=20,

    pady=15,

    sticky="w"

)

investment_type = ctk.CTkComboBox(

    main_frame,

    width=250,

    values=[

        "Stock",

        "Mutual Fund",

        "ETF",

        "Bond",

        "Gold",

        "Cryptocurrency",

        "Fixed Deposit",

        "Other"

    ]

)

investment_type.grid(

    row=0,

    column=1,

    padx=10,

    pady=15

)

investment_type.set("Stock")

# -------------------------------------------------
# Investment Name
# -------------------------------------------------

name_label = ctk.CTkLabel(

    main_frame,

    text="Investment Name",

    font=("Arial",15,"bold")

)

name_label.grid(

    row=1,

    column=0,

    padx=20,

    pady=15,

    sticky="w"

)

name_entry = ctk.CTkEntry(

    main_frame,

    width=250,

    placeholder_text="Example: TCS"

)

name_entry.grid(

    row=1,

    column=1,

    padx=10,

    pady=15

)


# -------------------------------------------------
# Quantity
# -------------------------------------------------

quantity_label = ctk.CTkLabel(

    main_frame,

    text="Quantity",

    font=("Arial",15,"bold")

)

quantity_label.grid(

    row=2,

    column=0,

    padx=20,

    pady=15,

    sticky="w"

)

quantity_entry = ctk.CTkEntry(

    main_frame,

    width=250,

    placeholder_text="Enter Quantity"

)

quantity_entry.grid(

    row=2,

    column=1,

    padx=10,

    pady=15

)

# -------------------------------------------------
# Buy Price
# -------------------------------------------------

buy_label = ctk.CTkLabel(

    main_frame,

    text="Buy Price",

    font=("Arial",15,"bold")

)

buy_label.grid(

    row=3,

    column=0,

    padx=20,

    pady=15,

    sticky="w"

)

buy_entry = ctk.CTkEntry(

    main_frame,

    width=250,

    placeholder_text="Purchase Price"

)

buy_entry.grid(

    row=3,

    column=1,

    padx=10,

    pady=15

)

# -------------------------------------------------
# Current Price
# -------------------------------------------------

current_label = ctk.CTkLabel(

    main_frame,

    text="Current Price",

    font=("Arial",15,"bold")

)

current_label.grid(

    row=4,

    column=0,

    padx=20,

    pady=15,

    sticky="w"

)

current_entry = ctk.CTkEntry(

    main_frame,

    width=250,

    placeholder_text="Current Market Price"

)

current_entry.grid(

    row=4,

    column=1,

    padx=10,

    pady=15

)
# -------------------------------------------------
# Purchase Date
# -------------------------------------------------

date_label = ctk.CTkLabel(

    main_frame,

    text="Purchase Date",

    font=("Arial",15,"bold")

)

date_label.grid(

    row=5,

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

    row=5,

    column=1,

    padx=10,

    pady=15

)

date_entry.insert(

    0,

    datetime.now().strftime("%d/%m/%Y")

)

# -------------------------------------------------
# Add Investment Button
# -------------------------------------------------

add_btn = ctk.CTkButton(

    main_frame,

    text="➕ Add Investment",
    command=add_investment,

    width=250,

    height=40,

    font=("Arial",15,"bold"),

    fg_color="#2E7D32",

    hover_color="#1B5E20"

)

add_btn.grid(

    row=6,

    column=0,

    columnspan=2,

    pady=(20,5)

)

# -------------------------------------------------
# Delete Investment Button
# -------------------------------------------------

delete_btn = ctk.CTkButton(

    main_frame,

    text="🗑️ Delete Investment",
    command=delete_investment,

    width=250,

    height=40,

    font=("Arial",15,"bold"),

    fg_color="#C62828",

    hover_color="#B71C1C"

)

delete_btn.grid(

    row=6,

    column=2,

    columnspan=2,

    pady=(20,5)

)

# -------------------------------------------------
# Investment History
# -------------------------------------------------

history_label = ctk.CTkLabel(

    main_frame,

    text="Investment History",

    font=("Arial",18,"bold")

)

history_label.grid(

    row=7,

    column=0,

    columnspan=8,

    pady=(20,10)

)

columns = (

    "ID",

    "Type",

    "Name",

    "Qty",

    "Buy Price",

    "Current Price",

    "Current Value",

    "Profit/Loss"

)

investment_table = ttk.Treeview(

    main_frame,

    columns=columns,

    show="headings",

    height=10

)

for col in columns:

    investment_table.heading(col, text=col)

investment_table.column("ID", width=60, anchor="center")
investment_table.column("Type", width=120, anchor="center")
investment_table.column("Name", width=150, anchor="center")
investment_table.column("Qty", width=80, anchor="center")
investment_table.column("Buy Price", width=120, anchor="center")
investment_table.column("Current Price", width=120, anchor="center")
investment_table.column("Current Value", width=140, anchor="center")
investment_table.column("Profit/Loss", width=140, anchor="center")

investment_table.grid(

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

    command=investment_table.yview

)

investment_table.configure(

    yscrollcommand=scrollbar.set

)

scrollbar.grid(

    row=7,

    column=8,

    sticky="ns"

)

load_investments()

app.mainloop()