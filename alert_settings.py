"""
FinSight - Alert Settings Module
==================================
Configure notification preferences for budget alerts,
investment alerts, goal reminders, and monthly summaries.
"""

import customtkinter as ctk
from tkinter import messagebox
import sqlite3
import subprocess
import sys
from notification_system import get_alert_settings, save_alert_settings

user_email = ""
if len(sys.argv) > 1:
    user_email = sys.argv[1]

if not user_email:
    messagebox.showerror("Error", "No logged-in user found.")
    sys.exit()

ctk.set_appearance_mode("light")
ctk.set_default_color_theme("blue")

app = ctk.CTk()
app.title("⚙ Alert Settings")
app.geometry("550x650")
app.resizable(True, True)
app.minsize(500, 500)

# Back button frame
top_frame = ctk.CTkFrame(app, fg_color="transparent")
top_frame.pack(fill="x", padx=10, pady=(10, 0))

def go_back():
    app.destroy()

back_btn = ctk.CTkButton(
    top_frame, text="⬅ Back to Dashboard", width=160, height=32,
    font=("Arial", 12, "bold"), fg_color="#546E7A", hover_color="#37474F",
    command=go_back
)
back_btn.pack(side="left")

# Heading
heading = ctk.CTkLabel(app, text="⚙ Alert & Notification Settings",
                        font=("Arial", 24, "bold"), text_color="#1565C0")
heading.pack(pady=(10, 15))

settings = get_alert_settings(user_email)

# Scrollable main frame
scroll_frame = ctk.CTkScrollableFrame(app, fg_color="transparent")
scroll_frame.pack(fill="both", expand=True, padx=20, pady=(0, 10))

# Budget Alerts
budget_frame = ctk.CTkFrame(scroll_frame, fg_color="#FFF3E0", corner_radius=12)
budget_frame.pack(fill="x", pady=8)

ctk.CTkLabel(budget_frame, text="💵 Budget Alerts", font=("Arial", 16, "bold"),
             text_color="#E65100").pack(anchor="w", padx=20, pady=(10, 5))
ctk.CTkLabel(budget_frame, text="Get notified when you approach or exceed budget limits",
             font=("Arial", 11), text_color="gray").pack(anchor="w", padx=20)

budget_alerts_var = ctk.BooleanVar(value=settings["budget_alerts"])
budget_switch = ctk.CTkSwitch(budget_frame, text="Enable Budget Alerts",
                               variable=budget_alerts_var, font=("Arial", 12))
budget_switch.pack(anchor="w", padx=20, pady=(5, 10))

# Threshold
threshold_frame = ctk.CTkFrame(budget_frame, fg_color="transparent")
threshold_frame.pack(fill="x", padx=20, pady=(0, 10))

ctk.CTkLabel(threshold_frame, text="Alert Threshold (%):", font=("Arial", 11)).pack(side="left")
threshold_var = ctk.StringVar(value=str(int(settings["budget_threshold"])))
threshold_entry = ctk.CTkEntry(threshold_frame, width=60, textvariable=threshold_var)
threshold_entry.pack(side="left", padx=10)

ctk.CTkLabel(threshold_frame, text="Alert when budget usage exceeds this %",
             font=("Arial", 10), text_color="gray").pack(side="left", padx=5)

# Investment Alerts
invest_frame = ctk.CTkFrame(scroll_frame, fg_color="#F3E5F5", corner_radius=12)
invest_frame.pack(fill="x", pady=8)

ctk.CTkLabel(invest_frame, text="📈 Investment Alerts", font=("Arial", 16, "bold"),
             text_color="#6A1B9A").pack(anchor="w", padx=20, pady=(10, 5))
ctk.CTkLabel(invest_frame, text="Get notified about significant investment price changes",
             font=("Arial", 11), text_color="gray").pack(anchor="w", padx=20)

invest_alerts_var = ctk.BooleanVar(value=settings["investment_alerts"])
invest_switch = ctk.CTkSwitch(invest_frame, text="Enable Investment Alerts",
                               variable=invest_alerts_var, font=("Arial", 12))
invest_switch.pack(anchor="w", padx=20, pady=(5, 10))

# Goal Reminders
goal_frame = ctk.CTkFrame(scroll_frame, fg_color="#E8F5E9", corner_radius=12)
goal_frame.pack(fill="x", pady=8)

ctk.CTkLabel(goal_frame, text="🎯 Goal Reminders", font=("Arial", 16, "bold"),
             text_color="#2E7D32").pack(anchor="w", padx=20, pady=(10, 5))
ctk.CTkLabel(goal_frame, text="Get reminders for goal milestones and approaching deadlines",
             font=("Arial", 11), text_color="gray").pack(anchor="w", padx=20)

goal_reminders_var = ctk.BooleanVar(value=settings["goal_reminders"])
goal_switch = ctk.CTkSwitch(goal_frame, text="Enable Goal Reminders",
                             variable=goal_reminders_var, font=("Arial", 12))
goal_switch.pack(anchor="w", padx=20, pady=(5, 10))

# Monthly Summary
summary_frame = ctk.CTkFrame(scroll_frame, fg_color="#E3F2FD", corner_radius=12)
summary_frame.pack(fill="x", pady=8)

ctk.CTkLabel(summary_frame, text="📊 Monthly Summary", font=("Arial", 16, "bold"),
             text_color="#1565C0").pack(anchor="w", padx=20, pady=(10, 5))
ctk.CTkLabel(summary_frame, text="Receive a monthly financial summary report",
             font=("Arial", 11), text_color="gray").pack(anchor="w", padx=20)

summary_var = ctk.BooleanVar(value=settings["monthly_summary"])
summary_switch = ctk.CTkSwitch(summary_frame, text="Enable Monthly Summary",
                                variable=summary_var, font=("Arial", 12))
summary_switch.pack(anchor="w", padx=20, pady=(5, 10))

# Save button
def save_settings():
    try:
        threshold = float(threshold_var.get())
        if threshold < 1 or threshold > 100:
            messagebox.showerror("Error", "Threshold must be between 1 and 100")
            return
    except:
        messagebox.showerror("Error", "Threshold must be a number")
        return

    new_settings = {
        "budget_alerts": budget_alerts_var.get(),
        "investment_alerts": invest_alerts_var.get(),
        "goal_reminders": goal_reminders_var.get(),
        "monthly_summary": summary_var.get(),
        "budget_threshold": threshold
    }

    save_alert_settings(user_email, new_settings)
    messagebox.showinfo("Success", "Alert settings saved successfully!")

save_btn = ctk.CTkButton(scroll_frame, text="💾 Save Settings", command=save_settings,
                          width=250, height=45, font=("Arial", 16, "bold"),
                          fg_color="#2E7D32", hover_color="#1B5E20")
save_btn.pack(pady=20)

app.mainloop()