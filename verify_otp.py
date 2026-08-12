import tkinter as tk
import sys
from tkinter import messagebox
from datetime import datetime
from launcher import launch

# Get email and OTP from forget_password.py
email = sys.argv[1]
generated_otp = sys.argv[2]
otp_time_str = sys.argv[3]
otp_time = datetime.fromisoformat(otp_time_str)


def verify_otp():

    # Get OTP entered by user
    entered_otp = otp_entry.get().strip()

    # Check if OTP field is empty
    if entered_otp == "":
        messagebox.showerror(
            "Error",
            "Please enter the OTP."
        )
        return

    current_time = datetime.now()
    time_difference = current_time - otp_time

    # OTP expires after 3 minutes
    if time_difference.total_seconds() > 180:
        messagebox.showerror(
            "OTP Expired",
            "Your OTP has expired.\nPlease request a new OTP."
        )

        root.destroy()

        launch("forget_password.py")

        return

    # Verify OTP
    if entered_otp != generated_otp:
        messagebox.showerror(
            "Error",
            "Invalid OTP."
        )
        return

    messagebox.showinfo(
        "Success",
        "OTP Verified Successfully."
    )

    root.destroy()

    launch(
        "reset_password.py",
        email
    )

# ---------------- Window ----------------

root = tk.Tk()
root.title("Verify OTP")
root.geometry("400x250")
root.resizable(False, False)

heading = tk.Label(
    root,
    text="VERIFY OTP",
    font=("Arial", 18, "bold")
)
heading.pack(pady=20)

tk.Label(
    root,
    text="Enter OTP"
).pack()

otp_entry = tk.Entry(
    root,
    width=30
)
otp_entry.pack(pady=10)

verify_button = tk.Button(
    root,
    text="Verify OTP",
    command=verify_otp,
    bg="green",
    fg="white",
    width=20
)

verify_button.pack(pady=20)

root.mainloop()