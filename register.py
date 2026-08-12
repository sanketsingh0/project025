import tkinter as tk
from tkinter import messagebox
from email.message import EmailMessage
import smtplib
from email_config import EMAIL, APP_PASSWORD
import sqlite3
import re
import bcrypt
from launcher import launch
from app_paths import database_path

#______________CHECK PASSWORD STRENGTH____________________

def check_password_strength(event=None):

    password = password_entry.get()

    score = 0

    if len(password) >= 8:
        score += 1

    if any(c.islower() for c in password):
        score += 1

    if any(c.isupper() for c in password):
        score += 1

    if any(c.isdigit() for c in password):
        score += 1

    if any(c in "@$!%*?&" for c in password):
        score += 1

    if score <= 2:
        strength_label.config(
            text="Strength: Weak 🔴",
            fg="red"
        )

    elif score == 3 or score == 4:
        strength_label.config(
            text="Strength: Medium 🟡",
            fg="orange"
        )

    else:
        strength_label.config(
            text="Strength: Strong 🟢",
            fg="green"
        )

# -----------------------------
# Send Welcome Email
# -----------------------------
def send_welcome_email(user_name, email):

    try:

        msg = EmailMessage()

        msg["Subject"] = "🎉 Welcome to Smart Finance Insights"
        msg["From"] = EMAIL
        msg["To"] = email

        msg.set_content(
f"""
Hello {user_name},

Welcome to SMART FINANCE INSIGHTS!

Your account has been created successfully.

You can now:

• Track your income
• Manage your expenses
• View financial reports
• Monitor your savings
• Access your personal dashboard

Thank you for choosing Smart Finance Insights.

If you did not create this account, please contact our support team immediately.

Regards,

Smart Finance Insights Team
"""
        )

        with smtplib.SMTP_SSL("smtp.gmail.com", 465) as smtp:

            smtp.login(
                EMAIL,
                APP_PASSWORD
            )

            smtp.send_message(msg)

        return True

    except Exception as e:

        print("Welcome Email Error:", e)
        return False

#_____________REGISTER_FUNCTION_FOR_USER___________________________________________________________
def register():

    #_________TAKE DATA____________________________
    name = name_entry.get()
    email = email_entry.get()
    password = password_entry.get()
    confirm = confirm_entry.get()

   #__________CHECK_EMPTY_BOX______________________________________
    if name == "" or email == "" or password == "" or confirm == "":
        messagebox.showerror("Error", "All fields are required")
        return

    # Validate email
    email_pattern = r"^[\w\.-]+@[\w\.-]+\.\w+$"

    if not re.match(email_pattern, email):
        messagebox.showerror("Error", "Invalid Email Address")
        return
    
    #_______________STRONG_PASSWORD_VALIDATION___________________
    password_pattern = (
        r"^(?=.*[a-z])"
        r"(?=.*[A-Z])"
        r"(?=.*\d)"
        r"(?=.*[@$!%*?&])"
        r"[A-Za-z\d@$!%*?&]{8,}$"
    )
    
    #___________NOT_FULFILL_PASSWORD_CRITERIA____________________________
    if not re.match(password_pattern, password):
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
    
    #___________CHECK_CONFIRM_PASSWORD___________________________
    if password != confirm:
        messagebox.showerror("Error", "Passwords do not match")
        return

    # Connect to database
    conn = sqlite3.connect(database_path())
    cursor = conn.cursor()
#____________INSERT DATA__________________________________
    try:
        # Insert data
       # Hash the password
        hashed_password = bcrypt.hashpw(
            password.encode('utf-8'),
            bcrypt.gensalt()
        ).decode('utf-8')

        cursor.execute(
            """
            INSERT INTO users
            (name, email, password, role)
            VALUES (?, ?, ?, ?)
            """,
            (
                name,
                email,
                hashed_password,
                "user"
            )
        )

        conn.commit()

        # Send Welcome Email
        send_welcome_email(name, email)

        messagebox.showinfo(
            "Success",
            "Registration Successful!"
        )


        # Clear entry boxes
        name_entry.delete(0, tk.END)
        email_entry.delete(0, tk.END)
        password_entry.delete(0, tk.END)
        confirm_entry.delete(0, tk.END)

    except sqlite3.IntegrityError:
        messagebox.showerror("Error", "Email already exists")

    finally:
        conn.close()

#____________open_forget_password________________

def open_forget_password():
    launch("forget_password.py")

#______________OPEN_LOGIN_FILE____________________
def open_login():
    launch("login.py")




#_______________MAIN_WINDOW_STYLE__________________
root = tk.Tk()

root.title("User Registration Form")
root.geometry("500x450")
root.resizable(False, False)


#________________HEADING_OF_WINDOW____________________
heading = tk.Label(
    root,
    text="USER REGISTRATION",
    font=("Arial", 16, "bold")
)
heading.pack(pady=15)


#____________NAME_ENTRY_BOX_________________________________
tk.Label(root, text="Name").pack()

name_entry = tk.Entry(root, width=35)
name_entry.pack(pady=5)


#______________EMAIL_ENTRY_BOX________________________________
tk.Label(root, text="Email").pack()

email_entry = tk.Entry(root, width=35)
email_entry.pack(pady=5)


#_________PASSWORD_ENTRY_FRAME______________________________________
tk.Label(root, text="Password").pack()

password_frame = tk.Frame(root)
password_frame.pack(pady=10)
strength_label = tk.Label(
    root,
    text="Strength: ",
    font=("Arial", 8, "bold"),
    fg="gray"
)

strength_label.pack()

password_entry = tk.Entry(
    password_frame,
    show="*",
    width=24
)
password_entry.pack(side="left")

password_entry.bind("<KeyRelease>", check_password_strength)
#_______password_SHOW_METHOD_USE_BOOLENVAR_____________________________
show_password = tk.BooleanVar()

show_password_check = tk.Checkbutton(
    password_frame,
    text="Show",
    variable=show_password,
    command=lambda: password_entry.config(
        show="" if show_password.get() else "*"
    )
)

show_password_check.pack(side="left", padx=5)

# -----------------------------
# Confirm Password
# -----------------------------
tk.Label(root, text="Confirm Password").pack()

confirm_frame = tk.Frame(root)
confirm_frame.pack(pady=5)

confirm_entry = tk.Entry(
    confirm_frame,
    show="*",
    width=24
)
confirm_entry.pack(side="left")

confirm_entry.bind("<Return>", lambda event: register())

show_confirm = tk.BooleanVar()

show_confirm_check = tk.Checkbutton(
    confirm_frame,
    text="Show",
    variable=show_confirm,
    command=lambda: confirm_entry.config(
        show="" if show_confirm.get() else "*"
    )
)

show_confirm_check.pack(side="left", padx=5)


#_____________REGISTER_COMMAND _ AND_BUTTON____________________
register_button = tk.Button(
    root,
    text="Register",
    command=register,
    width=20,
    bg="green",
    fg="white"
)

register_button.pack(pady=15)

#==================================

#already have account 

#===================================

account_label=tk.Label(
    root,
    text="Already have an account?"
)
account_label.pack()

#___________OPEN_LOGIN_BUTTON_____________________
login_button =tk.Button(
    root,
    text="Login",
    command=open_login,
    fg="blue",
    cursor="hand2",
    borderwidth=0
)
login_button.pack(pady=5)
#___RUN_APPLICATION____________________
root.mainloop()