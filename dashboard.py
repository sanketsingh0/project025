"""
FinSight - Personal Finance & Investment Intelligence Platform
==============================================================
Main Dashboard integrating all modules.
"""

import customtkinter as ctk
from tkinter import messagebox
import sys
from launcher import launch
from analytics_engine import (
    calculate_health_score,
    get_financial_summary,
    run_full_analysis
)
from notification_system import (
    get_unread_count,
    open_notification_center,
    run_all_checks
)

# ----------------------------
# Theme
# ----------------------------
LIGHT = {
    "bg": "#F4F6F9",
    "card": "white",
    "text": "black",
    "subtext": "gray40",
    "blue": "#1565C0",
    "green": "#2E7D32"
}

DARK = {
    "bg": "#1E1E1E",
    "card": "#2B2B2B",
    "text": "white",
    "subtext": "#CCCCCC",
    "blue": "#64B5F6",
    "green": "#81C784"
}

current_theme = LIGHT
ctk.set_appearance_mode("light")
ctk.set_default_color_theme("blue")

# ----------------------------
# User Details
# ----------------------------
username = "User"
last_login = "Not Available"
user_email = ""
user_role = "user"

if len(sys.argv) > 1:
    username = sys.argv[1]
if len(sys.argv) > 2:
    last_login = sys.argv[2]
if len(sys.argv) > 3:
    user_email = sys.argv[3]
if len(sys.argv) > 4:
    user_role = sys.argv[4]


# ----------------------------
# Dashboard Statistics
# ----------------------------
def get_dashboard_data():
    if not user_email:
        return (0, 0, 0, 0, 0)
    
    summary = get_financial_summary(user_email)
    return (
        summary["total_income"],
        summary["total_expenses"],
        summary["balance"],
        summary["total_budget"],
        summary["budget_remaining"]
    )


(total_income, total_expenses, balance, total_budget, budget_remaining) = get_dashboard_data()


def refresh_dashboard():
    global total_income, total_expense, balance, total_budget, budget_remaining
    (total_income, total_expense, balance, total_budget, budget_remaining) = get_dashboard_data()
    
    income_value.configure(text=f"₹{total_income:,.2f}")
    expense_value.configure(text=f"₹{total_expense:,.2f}")
    balance_value.configure(text=f"₹{balance:,.2f}")
    budget_value.configure(text=f"₹{total_budget:,.2f}")
    budget_remaining_value.configure(text=f"₹{budget_remaining:,.2f}")
    
    # Refresh health score
    try:
        health = calculate_health_score(user_email)
        health_score_label.configure(text=f"{health['score']}/100")
        health_rating_label.configure(text=health['rating'])
    except:
        pass
    
    # Refresh notifications count
    try:
        unread = get_unread_count(user_email)
        notif_badge.configure(text=f"🔔 ({unread})" if unread > 0 else "🔔 Notifications")
        if unread > 0:
            notif_badge.configure(text_color="#FF6B6B")
        else:
            notif_badge.configure(text_color="white")
    except:
        pass


# ----------------------------
# Logout
# ----------------------------
def logout():
    choice = messagebox.askyesno("Logout", "Are you sure you want to logout?")
    if choice:
        app.destroy()
        launch("login.py")


def coming_soon(module):
    messagebox.showinfo(module, f"{module}\n\nComing in Version 2.0")


def open_manage_users():
    launch("manage_users.py", user_email)


def open_notifications():
    open_notification_center(user_email)


def open_analytics():
    launch("analytics_dashboard.py", user_email)


def open_reports():
    from reports import open_report_generator
    open_report_generator(user_email)


def open_income():
    launch("income.py", user_email)


def open_expense():
    launch("expense.py", user_email)


def open_budget():
    launch("budget.py", user_email)


def open_investment():
    launch("investment.py", user_email)


def open_goal():
    launch("financial_goal.py", user_email)


def open_profile():
    launch("profile.py", user_email)


def open_alert_settings():
    launch("alert_settings.py", user_email)


# ----------------------------
# Main Window
# ----------------------------
app = ctk.CTk()
app.title("FinSight - Personal Finance & Investment Platform")
app.geometry("1300x750")

# ----------------------------
# Sidebar
# ----------------------------
sidebar = ctk.CTkFrame(app, width=240, corner_radius=0, fg_color="#1E3A8A")
sidebar.pack(side="left", fill="y")

title = ctk.CTkLabel(sidebar, text="🏦\nFinSight", font=("Arial", 24, "bold"), text_color="white")
title.pack(pady=(25, 5))

subtitle = ctk.CTkLabel(sidebar, text="Finance Intelligence", font=("Arial", 12), text_color="#90CAF9")
subtitle.pack(pady=(0, 15))

welcome = ctk.CTkLabel(sidebar, text=f"👋 {username}", font=("Arial", 16, "bold"), text_color="white")
welcome.pack(pady=5)

role_label = ctk.CTkLabel(sidebar, text=f"Role: {user_role.capitalize()}", font=("Arial", 13), text_color="white")
role_label.pack(pady=(0, 5))

login_label = ctk.CTkLabel(sidebar, text=f"Last Login\n{last_login}", font=("Arial", 11), text_color="white")
login_label.pack(pady=5)

# Notification Button with Badge
notif_badge = ctk.CTkButton(
    sidebar,
    text="🔔 Notifications",
    font=("Arial", 13, "bold"),
    fg_color="#1565C0",
    hover_color="#0D47A1",
    width=200,
    height=40,
    command=open_notifications
)
notif_badge.pack(pady=10)

# Update notification count
try:
    unread = get_unread_count(user_email)
    if unread > 0:
        notif_badge.configure(text=f"🔔 ({unread})", text_color="#FF6B6B")
except:
    pass

# Health Score in sidebar
health_frame = ctk.CTkFrame(sidebar, fg_color="#0D47A1", corner_radius=10)
health_frame.pack(fill="x", padx=20, pady=10)

ctk.CTkLabel(health_frame, text="Financial Health", font=("Arial", 11), text_color="#90CAF9").pack(pady=(8, 2))

try:
    health = calculate_health_score(user_email)
    health_score_label = ctk.CTkLabel(health_frame, text=f"{health['score']}/100", font=("Arial", 22, "bold"), text_color="white")
    health_score_label.pack()
    health_rating_label = ctk.CTkLabel(health_frame, text=health['rating'], font=("Arial", 11), text_color="#81C784")
    health_rating_label.pack(pady=(0, 8))
except:
    ctk.CTkLabel(health_frame, text="N/A", font=("Arial", 16, "bold"), text_color="white").pack()
    ctk.CTkLabel(health_frame, text="Start tracking", font=("Arial", 10), text_color="gray").pack(pady=(0, 5))

# Theme Switch
mode_switch = ctk.CTkSwitch(sidebar, text="🌙 Dark Mode", command=lambda: None)
mode_switch.pack(pady=10)

# Logout Button
logout_btn = ctk.CTkButton(
    sidebar, text="🚪 Logout", fg_color="#D32F2F", hover_color="#B71C1C",
    font=("Arial", 16, "bold"), width=170, height=45, command=logout
)
logout_btn.pack(side="bottom", pady=40)

# ----------------------------
# Main Content
# ----------------------------
main_frame = ctk.CTkFrame(app, fg_color="#F4F6F9", corner_radius=0)
main_frame.pack(side="right", fill="both", expand=True)

# Header
header = ctk.CTkLabel(main_frame, text="📊 Dashboard", font=("Arial", 30, "bold"), text_color="#1E3A8A")
header.pack(anchor="w", padx=30, pady=(20, 10))

# Welcome Card
welcome_card = ctk.CTkFrame(main_frame, corner_radius=15, fg_color="white", height=100)
welcome_card.pack(fill="x", padx=30, pady=10)

welcome_title = ctk.CTkLabel(welcome_card, text=f"Welcome Back, {username} 👋", font=("Arial", 22, "bold"), text_color="#2E7D32")
welcome_title.pack(anchor="w", padx=20, pady=(15, 5))

welcome_sub = ctk.CTkLabel(welcome_card, text="Manage your personal finances with AI-powered insights.", font=("Arial", 13), text_color="gray40")
welcome_sub.pack(anchor="w", padx=20)

# Feature Cards
cards = ctk.CTkFrame(main_frame, fg_color="transparent")
cards.pack(pady=15)

# Row 1
card_configs = [
    ("💰\n\nAdd Income", "#4CAF50", "#388E3C", open_income),
    ("💸\n\nAdd Expense", "#F44336", "#D32F2F", open_expense),
    ("📋\n\nBudget", "#2196F3", "#1565C0", open_budget),
    ("📈\n\nInvestments", "#673AB7", "#512DA8", open_investment),
]

for i, (text, color, hover, cmd) in enumerate(card_configs):
    btn = ctk.CTkButton(cards, text=text, width=150, height=100, corner_radius=15,
                        font=("Arial", 18, "bold"), fg_color=color, hover_color=hover, command=cmd)
    btn.grid(row=0, column=i, padx=10, pady=10)

# Row 2
card_configs2 = [
    ("🎯\n\nGoals", "#FF7043", "#E64A19", open_goal),
    ("📊\n\nReports", "#9C27B0", "#7B1FA2", open_reports),
    ("📈\n\nAnalytics", "#FF9800", "#EF6C00", open_analytics),
    ("👤\n\nProfile", "#009688", "#00695C", open_profile),
]

for i, (text, color, hover, cmd) in enumerate(card_configs2):
    btn = ctk.CTkButton(cards, text=text, width=150, height=100, corner_radius=15,
                        font=("Arial", 18, "bold"), fg_color=color, hover_color=hover, command=cmd)
    btn.grid(row=1, column=i, padx=10, pady=10)

# Statistics Section
stats_frame = ctk.CTkFrame(main_frame, fg_color="transparent")
stats_frame.pack(fill="x", padx=30, pady=(5, 15))

stat_cards = [
    ("💰 Total Income", total_income, "#2E7D32", "#E8F5E9"),
    ("💸 Total Expense", total_expenses, "#C62828", "#FDECEA"),
    ("📈 Balance", balance, "#1565C0", "#E3F2FD"),
    ("💵 Total Budget", total_budget, "#EF6C00", "#FFF3E0"),
    ("🟢 Budget Remaining", budget_remaining, "#2E7D32", "#E8F5E9"),
]

for i, (label, value, text_color, bg_color) in enumerate(stat_cards):
    card = ctk.CTkFrame(stats_frame, width=220, height=90, corner_radius=12, fg_color=bg_color)
    card.pack(side="left", padx=6)
    card.pack_propagate(False)
    
    ctk.CTkLabel(card, text=label, font=("Arial", 11, "bold"), text_color=text_color).pack(pady=(10, 2))
    
    value_label = ctk.CTkLabel(card, text=f"₹{value:,.2f}", font=("Arial", 13, "bold"))
    value_label.pack()
    
    # Store reference for refresh
    if i == 0: income_value = value_label
    elif i == 1: expense_value = value_label
    elif i == 2: balance_value = value_label
    elif i == 3: budget_value = value_label
    elif i == 4: budget_remaining_value = value_label

# Refresh and actions
action_frame = ctk.CTkFrame(main_frame, fg_color="transparent")
action_frame.pack(pady=10)

refresh_btn = ctk.CTkButton(action_frame, text="🔄 Refresh Dashboard", width=200, height=40,
                            font=("Arial", 13, "bold"), fg_color="#1976D2", hover_color="#0D47A1",
                            command=refresh_dashboard)
refresh_btn.pack(side="left", padx=10)

check_alerts_btn = ctk.CTkButton(action_frame, text="🔔 Run Alert Checks", width=180, height=40,
                                 font=("Arial", 13, "bold"), fg_color="#FF6F00", hover_color="#E65100",
                                 command=lambda: run_all_checks(user_email) or refresh_dashboard())
check_alerts_btn.pack(side="left", padx=10)

alert_settings_btn = ctk.CTkButton(action_frame, text="⚙ Alert Settings", width=160, height=40,
                                   font=("Arial", 13, "bold"), fg_color="#546E7A", hover_color="#37474F",
                                   command=open_alert_settings)
alert_settings_btn.pack(side="left", padx=10)

# Admin Panel
if user_role == "admin":
    admin_frame = ctk.CTkFrame(main_frame, fg_color="#FFF3E0", corner_radius=12)
    admin_frame.pack(fill="x", padx=30, pady=(10, 15))

    ctk.CTkLabel(admin_frame, text="👨‍💼 Admin Panel", font=("Arial", 18, "bold"), text_color="#E65100").pack(anchor="w", padx=20, pady=(10, 5))
    ctk.CTkButton(admin_frame, text="👥 Manage Users", width=180, height=40,
                  fg_color="#6A1B9A", hover_color="#4A148C", command=open_manage_users).pack(anchor="w", padx=20, pady=(0, 12))

# Footer
version_frame = ctk.CTkFrame(main_frame, corner_radius=10, fg_color="#E3F2FD", height=45)
version_frame.pack(fill="x", padx=20, pady=5, side="bottom")

ctk.CTkLabel(version_frame, text="Version : 2.0", font=("Poppins", 14, "bold"), text_color="#1565C0").pack(side="left", padx=20)
ctk.CTkLabel(version_frame, text="Developed by : FinSight Team", font=("Poppins", 12)).pack(side="right", padx=20)

footer = ctk.CTkLabel(app, text="© 2026 FinSight | Personal Finance & Investment Intelligence Platform",
                       font=("Arial", 11), text_color="gray50")
footer.pack(side="bottom", pady=3)

# Run application
app.mainloop()