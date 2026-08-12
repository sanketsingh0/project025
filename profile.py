import customtkinter as ctk
from tkinter import messagebox
import subprocess
import sys
import os 
import sqlite3
user_email = ""

if len(sys.argv) > 1:
    user_email = sys.argv[1]

def save_profile():

    profession = profession_combo.get()
    monthly_income = income_entry.get().strip()
    if monthly_income:

        if not monthly_income.isdigit():
            messagebox.showerror(
                "Invalid Input",
                "Monthly Income must contain numbers only."
            )
            return
    income_source = source_combo.get()
    financial_goal = goal_entry.get().strip()

    phone = phone_entry.get().strip()
    dob = dob_entry.get().strip()
    risk_profile = risk_combo.get()
    currency = currency_combo.get()

    conn = sqlite3.connect("users.db")
    cursor = conn.cursor()
    cursor.execute(
        """
        UPDATE users
        SET
            phone = ?,
            dob = ?,
            profession = ?,
            monthly_income = ?,
            income_source = ?,
            financial_goal = ?,
            risk_profile = ?,
            currency = ?
        WHERE email = ?
        """,
        (
            phone,
            dob,
            profession,
            monthly_income,
            income_source,
            financial_goal,
            risk_profile,
            currency,
            user_email
        )
    )


    conn.commit()

    conn.close()
    messagebox.showinfo(
        "Success",
        "Profile Updated Successfully!"
    )

def load_profile():

    conn = sqlite3.connect("users.db")
    import os
    print("Profile DB:", os.path.abspath("users.db"))


    cursor = conn.cursor()

    cursor.execute(
        """
        SELECT
        name,
        email,
        phone,
        dob,
        profession,
        monthly_income,
        income_source,
        financial_goal,
        risk_profile,
        currency

    FROM users
    WHERE email=?     
         """,
        (user_email,)
    )

    user = cursor.fetchone()

    conn.close()

    if user:

        # Name
        name_entry.configure(state="normal")
        name_entry.delete(0, "end")
        name_entry.insert(0, user[0])
        name_entry.configure(state="disabled")

        # Email
        email_entry.configure(state="normal")
        email_entry.delete(0, "end")
        email_entry.insert(0, user[1])
        email_entry.configure(state="disabled")

        # Phone
        if user[2]:
            phone_entry.insert(0, user[2])

        # DOB
        if user[3]:
            dob_entry.insert(0, user[3])

        # Profession
        if user[4]:
            profession_combo.set(user[4])

        # Monthly Income
        if user[5] is not None:
            income_entry.insert(0, str(user[5]))

        # Income Source
        if user[6]:
            source_combo.set(user[6])

        # Financial Goal
        if user[7]:
            goal_entry.insert(0, user[7])

        # Risk Profile
        if user[8]:
            risk_combo.set(user[8])

        # Currency
        if user[9]:
            currency_combo.set(user[9])

ctk.set_appearance_mode("light")
ctk.set_default_color_theme("blue")

app = ctk.CTk()

app.title("My Profile")
app.geometry("700x700")
app.resizable(True, True)
app.minsize(600, 500)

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

#\\\\\\\\\\\\\\\\\\\\\\\\\\\\\\\\\\\\\\\\\\

#---------adding nheading------------------

#\\\\\\\\\\\\\\\\\\\\\\\\\\\\\\\\\\\\\\\\\\\
heading = ctk.CTkLabel(
    app,
    text="👤 My Profile",
    font=("Arial", 30, "bold"),
    text_color="#1565C0"
)

heading.pack(pady=(10, 15))

#||||||||||||||||||||||||||||||||||||||||||||||||||

#_________create main frame ____________________________

#||||||||||||||||||||||||||||||||||||||||||||||||||||||
 #------ add ctk.ctkscrollableframe for scrol the frame up and down 

profile_frame = ctk.CTkScrollableFrame(
    app,
    width=600,
    corner_radius=15
)

profile_frame.pack(pady=10, padx=20, fill="both", expand=True)

#-----------name_____

name_label = ctk.CTkLabel(
    profile_frame,
    text="Name",
    font=("Arial",15,"bold")
)

name_label.pack(anchor="w", padx=25, pady=(20,5))

name_entry = ctk.CTkEntry(
    profile_frame,
    width=500
)

name_entry.pack(padx=25)

#_________EMAIL________________________

email_label = ctk.CTkLabel(
    profile_frame,
    text="Email",
    font=("Arial",15,"bold")
)

email_label.pack(anchor="w", padx=25, pady=(15,5))

email_entry = ctk.CTkEntry(
    profile_frame,
    width=500
)

email_entry.pack(padx=25)

#__________PROFESSION____________________

#__________PHONE____________________

phone_label = ctk.CTkLabel(
    profile_frame,
    text="Phone Number",
    font=("Arial",15,"bold")
)
phone_label.pack(anchor="w", padx=25, pady=(15,5))

phone_entry = ctk.CTkEntry(
    profile_frame,
    width=500,
    placeholder_text="Enter Phone Number"
)
phone_entry.pack(padx=25)

#__________DATE OF BIRTH____________________

dob_label = ctk.CTkLabel(
    profile_frame,
    text="Date of Birth",
    font=("Arial",15,"bold")
)
dob_label.pack(anchor="w", padx=25, pady=(15,5))

dob_entry = ctk.CTkEntry(
    profile_frame,
    width=500,
    placeholder_text="DD/MM/YYYY"
)
dob_entry.pack(padx=25)

profession_label = ctk.CTkLabel(
    profile_frame,
    text="Profession",
    font=("Arial",15,"bold")
)
profession_label.pack(anchor="w", padx=25, pady=(15,5))

profession_combo = ctk.CTkComboBox(
    profile_frame,
    width=500,
    values=[
        "Student",
        "Employee",
        "Business",
        "Freelancer",
        "Other"
    ]
)
profession_combo.pack(padx=25)

#____________MONTHLY INCOME______________

income_label = ctk.CTkLabel(
    profile_frame,
    text="Monthly Income",
    font=("Arial",15,"bold")
)
income_label.pack(anchor="w", padx=25, pady=(15,5))

income_entry = ctk.CTkEntry(
    profile_frame,
    width=500,
    placeholder_text="Enter Monthly Income"
)
income_entry.pack(padx=25)

#__________INCOME SOURCE_______________________
source_label = ctk.CTkLabel(
    profile_frame,
    text="Income Source",
    font=("Arial",15,"bold")
)
source_label.pack(anchor="w", padx=25, pady=(15,5))

source_combo = ctk.CTkComboBox(
    profile_frame,
    width=500,
    values=[
        "Salary",
        "Business",
        "Internship",
        "Scholarship",
        "Freelancing",
        "Pocket Money",
        "Other"
    ]
)
source_combo.pack(padx=25)

#__________FINANCIAL GOAL____________
goal_label = ctk.CTkLabel(
    profile_frame,
    text="Financial Goal",
    font=("Arial",15,"bold")
)
goal_label.pack(anchor="w", padx=25, pady=(15,5))

goal_entry = ctk.CTkEntry(
    profile_frame,
    width=500,
    placeholder_text="Example: Buy Laptop"
)
goal_entry.pack(padx=25)

#__________RISK PROFILE__________________

risk_label = ctk.CTkLabel(
    profile_frame,
    text="Risk Profile",
    font=("Arial",15,"bold")
)
risk_label.pack(anchor="w", padx=25, pady=(15,5))

risk_combo = ctk.CTkComboBox(
    profile_frame,
    width=500,
    values=[
        "Low",
        "Medium",
        "High"
    ]
)
risk_combo.pack(padx=25)

#__________CURRENCY__________________

currency_label = ctk.CTkLabel(
    profile_frame,
    text="Preferred Currency",
    font=("Arial",15,"bold")
)
currency_label.pack(anchor="w", padx=25, pady=(15,5))

currency_combo = ctk.CTkComboBox(
    profile_frame,
    width=500,
    values=[
        "INR",
        "USD",
        "EUR",
        "GBP"
    ]
)
currency_combo.pack(padx=25)

#__________SAVE BUTTON________________

save_btn = ctk.CTkButton(
    profile_frame,
    text="💾 Save Profile",
    command=save_profile,
    width=250,
    height=45,
    font=("Arial",16,"bold"),
    fg_color="#2E7D32",
    hover_color="#1B5E20"
)
save_btn.pack(pady=30)

#___CALLING----------
load_profile()

app.mainloop()
