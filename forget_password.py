import tkinter as tk
from datetime import datetime
from tkinter import messagebox
import sqlite3
import os
import random
import smtplib
from email.message import EmailMessage

from email_config import EMAIL, APP_PASSWORD
from launcher import launch
from app_paths import database_path


# -----------------------------
# Send OTP
# -----------------------------
def send_otp():

    email = email_entry.get().strip()

    if email == "":
        messagebox.showerror(
            "Error",
            "Please enter your email."
        )
        return

    # Database Connection
    conn = sqlite3.connect(database_path())
    cursor = conn.cursor()

    cursor.execute(
        "SELECT * FROM users WHERE email=?",
        (email,)
    )

    user = cursor.fetchone()

    conn.close()

    if user is None:
        messagebox.showerror(
            "Error",
            "Email is not registered."
        )
        return

    # Generate OTP
    generated_otp = str(random.randint(100000, 999999))

    otp_time = datetime.now()

    try:

        msg = EmailMessage()

        msg["Subject"] = "Password Reset OTP"
        msg["From"] = EMAIL
        msg["To"] = email

        msg.set_content(
f"""
Hello,
WELCOME TO SMART FINANCE INSIGHT

Your OTP for password reset is:

{generated_otp}
⚠ This OTP is valid for only 3 minutes.

Do not share this OTP with anyone.

Regards,
Smart Finance Insights
"""
        )

        with smtplib.SMTP_SSL(
            "smtp.gmail.com",
            465
        ) as smtp:

            smtp.login(
                EMAIL,
                APP_PASSWORD
            )

            smtp.send_message(msg)

        messagebox.showinfo(
            "Success",
            "OTP sent successfully."
        )

        root.destroy()

        launch(
            "verify_otp.py",
            email,
            generated_otp,
            otp_time.isoformat()
        )

    except Exception as e:

        messagebox.showerror(
            "Error",
            f"Failed to send OTP.\n\n{e}"
        )


# -----------------------------
# Main Window
# -----------------------------
root = tk.Tk()

root.title("Forgot Password")
root.geometry("420x220")
root.resizable(False, False)


heading = tk.Label(
    root,
    text="FORGOT PASSWORD",
    font=("Arial",18,"bold")
)

heading.pack(pady=20)


tk.Label(
    root,
    text="Registered Email"
).pack()

email_entry = tk.Entry(
    root,
    width=35
)

email_entry.pack(pady=10)


send_button = tk.Button(
    root,
    text="Send OTP",
    command=send_otp,
    bg="#1976D2",
    fg="white",
    font=("Arial",11,"bold"),
    width=20,
    cursor="hand2"
)

send_button.pack(pady=20)


root.mainloop()