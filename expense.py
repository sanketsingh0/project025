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

# -------------------------------------------------
# Database Connection
# -------------------------------------------------

conn = sqlite3.connect("users.db")
cursor = conn.cursor()

# Ensure receipt_type column exists
try:
    cursor.execute("ALTER TABLE expenses ADD COLUMN receipt_type TEXT DEFAULT 'Manual'")
    conn.commit()
except sqlite3.OperationalError:
    # Column already exists
    pass

# Ensure receipt_image column exists
try:
    cursor.execute("ALTER TABLE expenses ADD COLUMN receipt_image TEXT")
    conn.commit()
except sqlite3.OperationalError:
    # Column already exists
    pass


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
# Get Today's Date
# -------------------------------------------------

def today():

    return datetime.now().strftime("%Y-%m-%d")


# -------------------------------------------------
# Clear Fields
# -------------------------------------------------

def clear_fields():

    amount_entry.delete(0, "end")

    category_combo.set(category_list[0])

    payment_combo.set("Cash")

    receipt_type_combo.set("Manual")

    receipt_image_path.set("")

    receipt_image_entry.delete(0, "end")

    description_entry.delete(0, "end")

    date_entry.delete(0, "end")

    date_entry.insert(0, today())


# -------------------------------------------------
# Refresh Expense Table
# -------------------------------------------------

def load_expenses():

    for row in expense_table.get_children():

        expense_table.delete(row)

    cursor.execute("""

    SELECT
    expense_id,
    amount,
    category,
    description,
    payment_method,
    receipt_type,
    receipt_image,
    expense_date

    FROM expenses

    WHERE user_email = ?

    ORDER BY expense_id DESC

    """, (user_email,))
    records = cursor.fetchall()

    for row in records:

        expense_table.insert("", "end", values=row)


# -------------------------------------------------
# Add Expense
# -------------------------------------------------

def add_expense():

    amount = amount_entry.get().strip()

    category = category_combo.get()

    payment = payment_combo.get()

    description = description_entry.get().strip()

    expense_date = date_entry.get().strip()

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

    INSERT INTO expenses(

        user_email,

        amount,
        category,

        description,

        payment_method,

        receipt_type,

        receipt_image,

        expense_date,

        created_at

    )

    VALUES(?,?,?,?,?,?,?,?,?)

    """,(

        user_email,

        amount,

        category,

        description,

        payment,

        receipt_type_combo.get(),

        receipt_image_path.get() if receipt_image_path.get() else None,

        expense_date,

        datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    ))

    conn.commit()

    load_expenses()

    clear_fields()

    messagebox.showinfo(

        "Success",

        "Expense Added Successfully."

    )


# -------------------------------------------------
# Window
# -------------------------------------------------

ctk.set_appearance_mode("light")

ctk.set_default_color_theme("blue")

app = ctk.CTk()

app.title("Expense Management")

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

    text="💰 Expense Management",

    font=("Arial", 30, "bold"),

    text_color="#1565C0"

)

heading.pack(pady=(5, 15))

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
# Amount
# -------------------------------------------------

amount_label = ctk.CTkLabel(

    main_frame,

    text="Amount",

    font=("Arial",15,"bold")

)

amount_label.grid(

    row=0,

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
# Payment Method
# -------------------------------------------------

payment_label = ctk.CTkLabel(
    main_frame,
    text="Payment Method",
    font=("Arial",15,"bold")
)

payment_label.grid(
    row=2,
    column=0,
    padx=20,
    pady=15,
    sticky="w"
)

payment_combo = ctk.CTkComboBox(
    main_frame,
    width=250,
    values=[
        "Cash",
        "UPI",
        "Debit Card",
        "Credit Card",
        "Net Banking"
    ]
)

payment_combo.grid(
    row=2,
    column=1,
    padx=10,
    pady=15
)

payment_combo.set("Cash")

# -------------------------------------------------
# Receipt Type
# -------------------------------------------------

receipt_type_label = ctk.CTkLabel(
    main_frame,
    text="Receipt Type",
    font=("Arial",15,"bold")
)

receipt_type_label.grid(
    row=2,
    column=2,
    padx=20,
    pady=15,
    sticky="w"
)

receipt_type_combo = ctk.CTkComboBox(
    main_frame,
    width=250,
    values=[
        "Manual",
        "Scan",
        "Autofill"
    ]
)

receipt_type_combo.grid(
    row=2,
    column=3,
    padx=10,
    pady=15
)

receipt_type_combo.set("Manual")

# -------------------------------------------------
# Receipt Image Upload
# -------------------------------------------------

receipt_image_label = ctk.CTkLabel(
    main_frame,
    text="Receipt Image",
    font=("Arial",15,"bold")
)

receipt_image_label.grid(
    row=3,
    column=2,
    padx=20,
    pady=15,
    sticky="w"
)

receipt_image_path = ctk.StringVar(value="")

def upload_receipt_image():
    from tkinter import filedialog
    file_path = filedialog.askopenfilename(
        title="Select Receipt Image",
        filetypes=[
            ("Image files", "*.png *.jpg *.jpeg *.bmp *.gif"),
            ("All files", "*.*")
        ]
    )
    if file_path:
        receipt_image_path.set(file_path)
        receipt_image_entry.delete(0, "end")
        receipt_image_entry.insert(0, file_path.split("/")[-1])

receipt_image_entry = ctk.CTkEntry(
    main_frame,
    width=250,
    textvariable=receipt_image_path,
    placeholder_text="No image selected"
)

receipt_image_entry.grid(
    row=3,
    column=3,
    padx=10,
    pady=15
)

upload_btn = ctk.CTkButton(
    main_frame,
    text="📁 Upload",
    command=upload_receipt_image,
    width=100,
    height=30,
    font=("Arial", 12, "bold"),
    fg_color="#1565C0",
    hover_color="#0D47A1"
)

upload_btn.grid(
    row=3,
    column=4,
    padx=(0, 10),
    pady=15
)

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
# Date
# -------------------------------------------------

date_label = ctk.CTkLabel(
    main_frame,
    text="Expense Date",
    font=("Arial",15,"bold")
)

date_label.grid(
    row=4,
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
    row=4,
    column=1,
    padx=10,
    pady=15
)

date_entry.insert(0, today())

# -------------------------------------------------
# Add Button
# -------------------------------------------------

add_btn = ctk.CTkButton(
    main_frame,
    text="➕ Add Expense",
    command=add_expense,
    width=250,
    height=40,
    font=("Arial",15,"bold"),
    fg_color="#2E7D32",
    hover_color="#1B5E20"
)

add_btn.grid(
    row=5,
    column=0,
    columnspan=2,
    pady=20
)

# -------------------------------------------------
# Expense History
# -------------------------------------------------

history_label = ctk.CTkLabel(
    main_frame,
    text="Expense History",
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
    "Amount",
    "Category",
    "Description",
    "Payment",
    "Receipt Type",
    "Receipt Image",
    "Date"
)

expense_table = ttk.Treeview(
    main_frame,
    columns=columns,
    show="headings",
    height=12
)

for col in columns:

    expense_table.heading(col, text=col)

expense_table.column("ID", width=70, anchor="center")
expense_table.column("Amount", width=120, anchor="center")
expense_table.column("Category", width=180, anchor="center")
expense_table.column("Description", width=250, anchor="w")
expense_table.column("Payment", width=170, anchor="center")
expense_table.column("Receipt Type", width=120, anchor="center")
expense_table.column("Receipt Image", width=200, anchor="w")
expense_table.column("Date", width=150, anchor="center")

expense_table.grid(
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
    command=expense_table.yview
)

expense_table.configure(
    yscrollcommand=scrollbar.set
)

scrollbar.grid(
    row=7,
    column=4,
    sticky="ns"
)



# -------------------------------------------------
# Selected Expense ID
# -------------------------------------------------

selected_expense = None


# -------------------------------------------------
# Select Row
# -------------------------------------------------

def select_expense(event):

    global selected_expense

    selected = expense_table.focus()

    if not selected:
        return

    values = expense_table.item(selected, "values")

    selected_expense = values[0]

    amount_entry.delete(0, "end")
    amount_entry.insert(0, values[1])

    category_combo.set(values[2])

    description_entry.delete(0, "end")
    description_entry.insert(0, values[3])

    payment_combo.set(values[4])

    receipt_type_combo.set(values[5])

    receipt_image_path.set(values[6] if values[6] else "")

    receipt_image_entry.delete(0, "end")
    receipt_image_entry.insert(0, values[6].split("/")[-1] if values[6] else "")

    date_entry.delete(0, "end")
    date_entry.insert(0, values[7])


expense_table.bind("<ButtonRelease-1>", select_expense)


# -------------------------------------------------
# Update Expense
# -------------------------------------------------

def update_expense():

    global selected_expense

    if selected_expense is None:

        messagebox.showwarning(
            "Warning",
            "Please select an expense."
        )

        return

    cursor.execute("""

    UPDATE expenses

    SET

    amount=?,
    category=?,
    description=?,
    payment_method=?,
    receipt_type=?,
    receipt_image=?,
    expense_date=?

    WHERE expense_id=?

    """, (

        amount_entry.get(),

        category_combo.get(),

        description_entry.get(),

        payment_combo.get(),

        receipt_type_combo.get(),

        receipt_image_path.get() if receipt_image_path.get() else None,

        date_entry.get(),

        selected_expense

    ))

    conn.commit()

    load_expenses()

    clear_fields()

    messagebox.showinfo(
        "Success",
        "Expense Updated Successfully."
    )


# -------------------------------------------------
# Delete Expense
# -------------------------------------------------

def delete_expense():

    global selected_expense

    if selected_expense is None:

        messagebox.showwarning(
            "Warning",
            "Please select an expense."
        )

        return

    answer = messagebox.askyesno(

        "Delete",

        "Delete selected expense?"

    )

    if not answer:

        return

    cursor.execute("""

    DELETE FROM expenses

    WHERE expense_id=?

    """, (selected_expense,))

    conn.commit()

    load_expenses()

    clear_fields()

    selected_expense = None

    messagebox.showinfo(
        "Deleted",
        "Expense Deleted Successfully."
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

    command=update_expense

)

update_btn.grid(row=0, column=0, padx=10)

delete_btn = ctk.CTkButton(

    button_frame,

    text="🗑 Delete",

    width=150,

    fg_color="red",

    hover_color="#b00020",

    command=delete_expense

)

delete_btn.grid(row=0, column=1, padx=10)

refresh_btn = ctk.CTkButton(

    button_frame,

    text="🔄 Refresh",

    width=150,

    command=load_expenses

)

refresh_btn.grid(row=0, column=2, padx=10)

clear_btn = ctk.CTkButton(

    button_frame,

    text="🧹 Clear",

    width=150,

    command=clear_fields

)

clear_btn.grid(row=0, column=3, padx=10)

load_expenses()

app.mainloop()