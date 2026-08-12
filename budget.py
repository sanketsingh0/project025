import customtkinter as ctk
from tkinter import ttk, messagebox
import sqlite3
import sys
from datetime import datetime
from launcher import launch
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
# Load Categories
# -------------------------------------------------

def load_categories():

    cursor.execute("""
    SELECT category_name
    FROM expense_categories
    ORDER BY category_name
    """)

    rows = cursor.fetchall()

    return [row[0] for row in rows]

# -------------------------------------------------
# Current Month & Year
# -------------------------------------------------

current_month = datetime.now().month
current_year = datetime.now().year

# -------------------------------------------------
# Clear Fields
# -------------------------------------------------

def clear_fields():

    budget_entry.delete(0,"end")

    category_combo.set(category_list[0])

# -------------------------------------------------
# Load Budgets
# -------------------------------------------------
def load_budget():

    # Clear existing rows
    for item in budget_table.get_children():
        budget_table.delete(item)

    # Get current user's budgets
    cursor.execute(
        """
        SELECT
            budget_id,
            category,
            budget_amount,
            month,
            year
        FROM budgets
        WHERE user_email = ?
        ORDER BY budget_id DESC
        """,
        (user_email,)
    )

    rows = cursor.fetchall()

    # Insert into Treeview
    for row in rows:
        budget_table.insert("", "end", values=row)

# -------------------------------------------------
# Add Budget
# -------------------------------------------------

def add_budget():

    amount = budget_entry.get().strip()

    category = category_combo.get()

    if amount == "":

        messagebox.showerror(
            "Error",
            "Budget Amount Required"
        )
        return

    try:

        amount=float(amount)

    except:

        messagebox.showerror(
            "Error",
            "Budget must be numeric."
        )

        return

    cursor.execute("""

    INSERT INTO budgets(

        user_email,
        category,
        budget_amount,
        month,
        year,
        created_at

    )

    VALUES(?,?,?,?,?,?)

    """,(

            user_email,

            category,

            amount,

            current_month,

            current_year,

            datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        )
    )
    conn.commit()

    load_budget()

    clear_fields()

    messagebox.showinfo(
        "Success",
        "Budget Added Successfully."
    )

# -------------------------------------------------
# Window
# -------------------------------------------------

ctk.set_appearance_mode("light")
ctk.set_default_color_theme("blue")

app=ctk.CTk()

app.title("Budget Management")

app.geometry("1100x720")

# -------------------------------------------------
# Back Button
# -------------------------------------------------

def go_back():
    app.destroy()
    conn = sqlite3.connect(database_path())
    cursor = conn.cursor()
    cursor.execute("SELECT name, email, role, last_login FROM users WHERE email=?", (user_email,))
    row = cursor.fetchone()
    conn.close()
    if row:
        launch("dashboard.py", row[0], row[3] if row[3] else "Not Available", row[1], row[2] if row[2] else "user")
    else:
        launch("dashboard.py", "User", "Not Available", user_email, "user")

top_frame = ctk.CTkFrame(app, fg_color="transparent")
top_frame.pack(fill="x", padx=10, pady=(10, 0))

back_btn = ctk.CTkButton(
    top_frame, text="⬅ Back to Dashboard", width=160, height=32,
    font=("Arial", 12, "bold"), fg_color="#546E7A", hover_color="#37474F",
    command=go_back
)
back_btn.pack(side="left")

heading=ctk.CTkLabel(
    app,
    text="💵 Budget Management",
    font=("Arial",30,"bold"),
    text_color="#1565C0"
)

heading.pack(pady=(5, 15))

main_frame=ctk.CTkFrame(app)

main_frame.pack(
    fill="both",
    expand=True,
    padx=20,
    pady=10
)

# -------------------------------------------------
# Budget Amount
# -------------------------------------------------

budget_label = ctk.CTkLabel(
    main_frame,
    text="Budget Amount",
    font=("Arial",15,"bold")
)

budget_label.grid(
    row=0,
    column=0,
    padx=20,
    pady=15,
    sticky="w"
)

budget_entry = ctk.CTkEntry(
    main_frame,
    width=250,
    placeholder_text="Enter Budget Amount"
)

budget_entry.grid(
    row=0,
    column=1,
    padx=10,
    pady=15
)

# -------------------------------------------------
# Category
# -------------------------------------------------

category_label = ctk.CTkLabel(
    main_frame,
    text="Category",
    font=("Arial",15,"bold")
)

category_label.grid(
    row=1,
    column=0,
    padx=20,
    pady=15,
    sticky="w"
)

category_list = load_categories()

category_combo = ctk.CTkComboBox(
    main_frame,
    values=category_list,
    width=250
)

category_combo.grid(
    row=1,
    column=1,
    padx=10,
    pady=15
)

category_combo.set(category_list[0])

# -------------------------------------------------
# Month
# -------------------------------------------------

month_label = ctk.CTkLabel(
    main_frame,
    text="Month",
    font=("Arial",15,"bold")
)

month_label.grid(
    row=2,
    column=0,
    padx=20,
    pady=15,
    sticky="w"
)

month_entry = ctk.CTkEntry(
    main_frame,
    width=250
)

month_entry.grid(
    row=2,
    column=1,
    padx=10,
    pady=15
)

month_entry.insert(0, current_month)

# -------------------------------------------------
# Year
# -------------------------------------------------

year_label = ctk.CTkLabel(
    main_frame,
    text="Year",
    font=("Arial",15,"bold")
)

year_label.grid(
    row=3,
    column=0,
    padx=20,
    pady=15,
    sticky="w"
)

year_entry = ctk.CTkEntry(
    main_frame,
    width=250
)

year_entry.grid(
    row=3,
    column=1,
    padx=10,
    pady=15
)

year_entry.insert(0, current_year)

# -------------------------------------------------
# Save Button
# -------------------------------------------------

save_btn = ctk.CTkButton(
    main_frame,
    text="💾 Save Budget",
    width=250,
    height=40,
    command=add_budget,
    font=("Arial",15,"bold"),
    fg_color="#2E7D32",
    hover_color="#1B5E20"
)

save_btn.grid(
    row=4,
    column=0,
    columnspan=2,
    pady=20
)

# -------------------------------------------------
# Budget History
# -------------------------------------------------

history_label = ctk.CTkLabel(
    main_frame,
    text="Budget History",
    font=("Arial",18,"bold")
)

history_label.grid(
    row=5,
    column=0,
    columnspan=4,
    pady=(20,10)
)

columns = (
    "ID",
    "Category",
    "Budget",
    "Month",
    "Year"
)

budget_table = ttk.Treeview(
    main_frame,
    columns=columns,
    show="headings",
    height=12
)

for col in columns:

    budget_table.heading(col, text=col)

budget_table.column("ID", width=70, anchor="center")
budget_table.column("Category", width=200, anchor="center")
budget_table.column("Budget", width=140, anchor="center")
budget_table.column("Month", width=120, anchor="center")
budget_table.column("Year", width=120, anchor="center")

budget_table.grid(
    row=6,
    column=0,
    columnspan=4,
    padx=20,
    pady=10,
    sticky="nsew"
)

scrollbar = ttk.Scrollbar(
    main_frame,
    orient="vertical",
    command=budget_table.yview
)

budget_table.configure(
    yscrollcommand=scrollbar.set
)

scrollbar.grid(
    row=6,
    column=4,
    sticky="ns"
)

load_budget()

# -------------------------------------------------
# Selected Budget
# -------------------------------------------------

selected_budget = None


# -------------------------------------------------
# Select Budget
# -------------------------------------------------

def select_budget(event):

    global selected_budget

    selected = budget_table.focus()

    if not selected:
        return

    values = budget_table.item(selected, "values")

    selected_budget = values[0]

    budget_entry.delete(0, "end")
    budget_entry.insert(0, values[2])

    category_combo.set(values[1])

    month_entry.delete(0, "end")
    month_entry.insert(0, values[3])

    year_entry.delete(0, "end")
    year_entry.insert(0, values[4])


budget_table.bind("<ButtonRelease-1>", select_budget)


# -------------------------------------------------
# Update Budget
# -------------------------------------------------

def update_budget():

    global selected_budget

    if selected_budget is None:

        messagebox.showwarning(
            "Warning",
            "Please select a budget."
        )
        return

    cursor.execute(
        """
        UPDATE budgets
        SET
            category=?,
            budget_amount=?,
            month=?,
            year=?
        WHERE budget_id=?
        """,
        (
            category_combo.get(),
            budget_entry.get(),
            month_entry.get(),
            year_entry.get(),
            selected_budget
        )
    )

    conn.commit()

    load_budget()

    clear_fields()

    messagebox.showinfo(
        "Success",
        "Budget Updated Successfully."
    )


# -------------------------------------------------
# Delete Budget
# -------------------------------------------------

def delete_budget():

    global selected_budget

    if selected_budget is None:

        messagebox.showwarning(
            "Warning",
            "Please select a budget."
        )
        return

    answer = messagebox.askyesno(
        "Delete",
        "Delete selected budget?"
    )

    if not answer:
        return

    cursor.execute(
        """
        DELETE FROM budgets
        WHERE budget_id=?
        """,
        (selected_budget,)
    )

    conn.commit()

    load_budget()

    clear_fields()

    selected_budget = None

    messagebox.showinfo(
        "Deleted",
        "Budget Deleted Successfully."
    )


# -------------------------------------------------
# Buttons
# -------------------------------------------------

button_frame = ctk.CTkFrame(app)

button_frame.pack(pady=10)

update_btn = ctk.CTkButton(
    button_frame,
    text="✏ Update",
    width=150,
    command=update_budget
)

update_btn.grid(row=0, column=0, padx=10)

delete_btn = ctk.CTkButton(
    button_frame,
    text="🗑 Delete",
    width=150,
    fg_color="red",
    hover_color="#b00020",
    command=delete_budget
)

delete_btn.grid(row=0, column=1, padx=10)

refresh_btn = ctk.CTkButton(
    button_frame,
    text="🔄 Refresh",
    width=150,
    command=load_budget
)

refresh_btn.grid(row=0, column=2, padx=10)

clear_btn = ctk.CTkButton(
    button_frame,
    text="🧹 Clear",
    width=150,
    command=clear_fields
)

clear_btn.grid(row=0, column=3, padx=10)


# -------------------------------------------------
# Start Window
# -------------------------------------------------

app.mainloop()