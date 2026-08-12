from database import get_db
"""
FinSight - Notification & Alert System
========================================
Budget threshold notifications, investment alerts,
goal reminders, and monthly financial summaries.
"""

import sqlite3
from datetime import datetime, timedelta
import smtplib
from email.message import EmailMessage
from email_config import EMAIL, APP_PASSWORD


# ============================================================
# 1. CREATE NOTIFICATION
# ============================================================

def create_notification(email, title, message, notification_type="info"):
    """Create a notification in the database."""
    conn = get_db()
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO notifications (user_email, title, message, type, created_at)
        VALUES (?, ?, ?, ?, ?)
    """, (email, title, message, notification_type, datetime.now().strftime("%Y-%m-%d %H:%M:%S")))

    conn.commit()
    conn.close()


# ============================================================
# 2. GET USER NOTIFICATIONS
# ============================================================

def get_notifications(email, limit=50, unread_only=False):
    """Get notifications for a user."""
    conn = get_db()
    cursor = conn.cursor()

    if unread_only:
        cursor.execute("""
            SELECT notification_id, title, message, type, is_read, created_at
            FROM notifications
            WHERE user_email = ? AND is_read = 0
            ORDER BY created_at DESC
            LIMIT ?
        """, (email, limit))
    else:
        cursor.execute("""
            SELECT notification_id, title, message, type, is_read, created_at
            FROM notifications
            WHERE user_email = ?
            ORDER BY created_at DESC
            LIMIT ?
        """, (email, limit))

    notifications = cursor.fetchall()
    conn.close()

    return [
        {
            "id": n[0],
            "title": n[1],
            "message": n[2],
            "type": n[3],
            "is_read": bool(n[4]),
            "created_at": n[5]
        }
        for n in notifications
    ]


def get_unread_count(email):
    """Get count of unread notifications."""
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT COUNT(*) FROM notifications
        WHERE user_email = ? AND is_read = 0
    """, (email,))
    count = cursor.fetchone()[0]
    conn.close()
    return count


def mark_notification_read(notification_id):
    """Mark a notification as read."""
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("""
        UPDATE notifications SET is_read = 1
        WHERE notification_id = ?
    """, (notification_id,))
    conn.commit()
    conn.close()


def mark_all_read(email):
    """Mark all notifications as read for a user."""
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("""
        UPDATE notifications SET is_read = 1
        WHERE user_email = ? AND is_read = 0
    """, (email,))
    conn.commit()
    conn.close()


def delete_notification(notification_id):
    """Delete a single notification."""
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("""
        DELETE FROM notifications
        WHERE notification_id = ?
    """, (notification_id,))
    conn.commit()
    conn.close()


def delete_all_read_notifications(email):
    """Delete all read notifications for a user."""
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("""
        DELETE FROM notifications
        WHERE user_email = ? AND is_read = 1
    """, (email,))
    deleted = cursor.rowcount
    conn.commit()
    conn.close()
    return deleted


# ============================================================
# 3. ALERT SETTINGS
# ============================================================

def get_alert_settings(email):
    """Get alert settings for a user."""
    conn = get_db()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT budget_alerts, investment_alerts, goal_reminders,
               monthly_summary, budget_threshold
        FROM alert_settings
        WHERE user_email = ?
    """, (email,))

    settings = cursor.fetchone()
    conn.close()

    if settings:
        return {
            "budget_alerts": bool(settings[0]),
            "investment_alerts": bool(settings[1]),
            "goal_reminders": bool(settings[2]),
            "monthly_summary": bool(settings[3]),
            "budget_threshold": settings[4]
        }
    else:
        # Create default settings
        save_alert_settings(email, {})
        return {
            "budget_alerts": True,
            "investment_alerts": True,
            "goal_reminders": True,
            "monthly_summary": True,
            "budget_threshold": 80
        }


def save_alert_settings(email, settings):
    """Save alert settings for a user."""
    conn = get_db()
    cursor = conn.cursor()

    budget_alerts = settings.get("budget_alerts", 1)
    investment_alerts = settings.get("investment_alerts", 1)
    goal_reminders = settings.get("goal_reminders", 1)
    monthly_summary = settings.get("monthly_summary", 1)
    budget_threshold = settings.get("budget_threshold", 80)

    cursor.execute("""
        INSERT OR REPLACE INTO alert_settings
        (user_email, budget_alerts, investment_alerts, goal_reminders,
         monthly_summary, budget_threshold)
        VALUES (?, ?, ?, ?, ?, ?)
    """, (email, int(budget_alerts), int(investment_alerts),
          int(goal_reminders), int(monthly_summary), budget_threshold))

    conn.commit()
    conn.close()


# ============================================================
# 4. CHECK BUDGET ALERTS
# ============================================================

def check_budget_alerts(email):
    """Check if user is approaching or exceeding budget limits."""
    settings = get_alert_settings(email)
    if not settings["budget_alerts"]:
        return []

    conn = get_db()
    cursor = conn.cursor()

    alerts = []

    # Get current month budgets
    cursor.execute("""
        SELECT category, budget_amount
        FROM budgets
        WHERE user_email = ?
        AND month = CAST(strftime('%m', 'now') AS INTEGER)
        AND year = CAST(strftime('%Y', 'now') AS INTEGER)
    """, (email,))

    budgets = cursor.fetchall()

    for category, budget_amount in budgets:
        # Get current spending in this category - use Python date parsing
        cursor.execute("""
            SELECT amount, expense_date FROM expenses
            WHERE user_email = ?
            AND category = ?
        """, (email, category))

        all_exp = cursor.fetchall()
        current_month_int = datetime.now().month
        current_year_int = datetime.now().year
        spent = 0
        for amt, exp_date in all_exp:
            d = _parse_date(exp_date)
            if d and d.month == current_month_int and d.year == current_year_int:
                spent += amt

        if budget_amount > 0:
            usage_percent = (spent / budget_amount) * 100
            threshold = settings["budget_threshold"]

            if usage_percent >= 100:
                title = f"⚠️ Budget Exceeded: {category}"
                message = f"You've exceeded your {category} budget of ₹{budget_amount:,.2f} (Spent: ₹{spent:,.2f})"
                create_notification(email, title, message, "budget_exceeded")
                alerts.append({"category": category, "type": "exceeded", "usage": usage_percent})

            elif usage_percent >= threshold:
                title = f"⚠️ Budget Alert: {category}"
                message = f"You've used {usage_percent:.0f}% of your {category} budget (₹{spent:,.2f} of ₹{budget_amount:,.2f})"
                create_notification(email, title, message, "budget_warning")
                alerts.append({"category": category, "type": "warning", "usage": usage_percent})

    conn.close()
    return alerts


def _parse_date(date_str):
    """Parse a date string that could be in YYYY-MM-DD or DD/MM/YYYY format."""
    if not date_str:
        return None
    try:
        if len(date_str) >= 10 and date_str[4] == '-':
            return datetime.strptime(date_str[:10], "%Y-%m-%d")
        else:
            return datetime.strptime(date_str[:10], "%d/%m/%Y")
    except (ValueError, IndexError):
        return None


# ============================================================
# 5. CHECK INVESTMENT ALERTS
# ============================================================

def check_investment_alerts(email):
    """Check for significant investment changes."""
    settings = get_alert_settings(email)
    if not settings["investment_alerts"]:
        return []

    conn = get_db()
    cursor = conn.cursor()

    alerts = []

    cursor.execute("""
        SELECT i.investment_name, i.quantity, i.buy_price, i.current_price,
               (SELECT current_price FROM investments WHERE investment_id = i.investment_id) as prev_price
        FROM investments i
        WHERE i.user_id = (SELECT id FROM users WHERE email = ?)
    """, (email,))

    investments = cursor.fetchall()

    for inv_name, qty, buy_price, curr_price, _ in investments:
        if buy_price > 0:
            change_percent = ((curr_price - buy_price) / buy_price) * 100

            # Alert on significant price changes (>10%)
            if abs(change_percent) >= 10:
                direction = "🟢" if change_percent > 0 else "🔴"
                title = f"{direction} Investment Alert: {inv_name}"
                message = f"{inv_name} has changed by {change_percent:+.1f}% (Current: ₹{curr_price:,.2f})"
                create_notification(email, title, message, "investment_alert")
                alerts.append({
                    "name": inv_name,
                    "change_percent": change_percent,
                    "current_price": curr_price
                })

    conn.close()
    return alerts


# ============================================================
# 6. CHECK GOAL REMINDERS
# ============================================================

def check_goal_reminders(email):
    """Check for goal milestone and deadline reminders."""
    settings = get_alert_settings(email)
    if not settings["goal_reminders"]:
        return []

    conn = get_db()
    cursor = conn.cursor()

    reminders = []

    cursor.execute("""
        SELECT goal_id, goal_name, target_amount, saved_amount, target_date, status
        FROM financial_goals
        WHERE user_id = (SELECT id FROM users WHERE email = ?)
        AND status = 'In Progress'
    """, (email,))

    goals = cursor.fetchall()

    for goal_id, goal_name, target, saved, target_date, status in goals:
        # Progress milestone check
        if target > 0:
            progress = (saved / target) * 100

            if progress >= 100:
                title = f"🎉 Goal Achieved: {goal_name}!"
                message = f"Congratulations! You've reached your goal of ₹{target:,.2f} for '{goal_name}'!"
                create_notification(email, title, message, "goal_milestone")
                reminders.append({"goal": goal_name, "type": "achieved", "progress": progress})

                # Update goal status
                cursor.execute("""
                    UPDATE financial_goals SET status = 'Achieved'
                    WHERE goal_id = ?
                """, (goal_id,))

            elif progress >= 75:
                title = f"🚀 Almost There: {goal_name}"
                message = f"You're {progress:.0f}% towards your '{goal_name}' goal! Keep going!"
                create_notification(email, title, message, "goal_milestone")
                reminders.append({"goal": goal_name, "type": "milestone", "progress": progress})

        # Deadline approaching check
        if target_date:
            try:
                deadline = datetime.strptime(target_date, "%d/%m/%Y")
                days_left = (deadline - datetime.now()).days

                if 0 < days_left <= 30:
                    title = f"⏰ Deadline Approaching: {goal_name}"
                    message = f"Only {days_left} days left for '{goal_name}' goal! (Target: ₹{target:,.2f}, Saved: ₹{saved:,.2f})"
                    create_notification(email, title, message, "goal_reminder")
                    reminders.append({"goal": goal_name, "type": "deadline", "days_left": days_left})

            except:
                pass

    conn.commit()
    conn.close()
    return reminders


# ============================================================
# 7. GENERATE MONTHLY SUMMARY
# ============================================================

def generate_monthly_summary(email):
    """Generate and send monthly financial summary."""
    from analytics_engine import get_financial_summary, calculate_health_score

    summary = get_financial_summary(email)
    health = calculate_health_score(email)

    title = "📊 Monthly Financial Summary"
    message = f"""
    Income: ₹{summary['monthly_income']:,.2f}
    Expenses: ₹{summary['monthly_expenses']:,.2f}
    Savings: ₹{summary['monthly_savings']:,.2f} ({summary['savings_rate']:.1f}%)
    Health Score: {health['score']}/100 - {health['rating']}
    """

    create_notification(email, title, message.strip(), "monthly_summary")
    send_email_notification(email, title, message)


# ============================================================
# 8. SEND EMAIL NOTIFICATION
# ============================================================

def send_email_notification(to_email, subject, body):
    """Send email notification."""
    try:
        msg = EmailMessage()
        msg["Subject"] = f"FinSight - {subject}"
        msg["From"] = EMAIL
        msg["To"] = to_email
        msg.set_content(body)

        with smtplib.SMTP_SSL("smtp.gmail.com", 465) as smtp:
            smtp.login(EMAIL, APP_PASSWORD)
            smtp.send_message(msg)
        return True
    except Exception as e:
        print(f"Email Error: {e}")
        return False


# ============================================================
# 9. RUN ALL CHECKS
# ============================================================

def run_all_checks(email):
    """Run all notification checks for a user."""
    results = {
        "budget_alerts": [],
        "investment_alerts": [],
        "goal_reminders": []
    }

    try:
        results["budget_alerts"] = check_budget_alerts(email)
    except Exception as e:
        print(f"Budget alert error: {e}")

    try:
        results["investment_alerts"] = check_investment_alerts(email)
    except Exception as e:
        print(f"Investment alert error: {e}")

    try:
        results["goal_reminders"] = check_goal_reminders(email)
    except Exception as e:
        print(f"Goal reminder error: {e}")

    return results


# ============================================================
# 10. NOTIFICATION UI
# ============================================================

def open_notification_center(email):
    """Open the notification center window."""
    import customtkinter as ctk
    from tkinter import ttk
    import subprocess
    import sys

    ctk.set_appearance_mode("light")
    ctk.set_default_color_theme("blue")

    window = ctk.CTkToplevel()
    window.title("🔔 Notification Center")
    window.geometry("700x650")
    window.resizable(True, True)
    window.minsize(500, 400)

    # Top frame with back button
    top_frame = ctk.CTkFrame(window, fg_color="transparent")
    top_frame.pack(fill="x", padx=10, pady=(10, 0))

    def go_back():
        window.destroy()

    back_btn = ctk.CTkButton(
        top_frame, text="⬅ Back to Dashboard", width=160, height=32,
        font=("Arial", 12, "bold"), fg_color="#546E7A", hover_color="#37474F",
        command=go_back
    )
    back_btn.pack(side="left")

    # Heading
    heading = ctk.CTkLabel(
        window,
        text="🔔 Notification Center",
        font=("Arial", 24, "bold"),
        text_color="#1565C0"
    )
    heading.pack(pady=(10, 10))

    # Notification count
    unread = get_unread_count(email)
    count_label = ctk.CTkLabel(
        window,
        text=f"Unread Notifications: {unread}",
        font=("Arial", 14, "bold"),
        text_color="#E65100" if unread > 0 else "green"
    )
    count_label.pack(pady=(0, 10))

    # Main frame
    main_frame = ctk.CTkFrame(window)
    main_frame.pack(fill="both", expand=True, padx=20, pady=10)

    # Create scrollable frame for notifications
    canvas = ctk.CTkScrollableFrame(main_frame, fg_color="transparent")
    canvas.pack(fill="both", expand=True)

    notifications = get_notifications(email, 100)

    if not notifications:
        ctk.CTkLabel(
            canvas,
            text="No notifications yet",
            font=("Arial", 14),
            text_color="gray"
        ).pack(pady=50)
    else:
        for notif in notifications:
            # Notification card
            bg_color = "#E3F2FD" if notif["type"] == "info" else \
                      "#FFF3E0" if notif["type"] == "budget_warning" else \
                      "#FDECEA" if notif["type"] in ["budget_exceeded", "investment_alert"] else \
                      "#E8F5E9" if "milestone" in str(notif["type"]) or "achieved" in str(notif["type"]) else \
                      "#F3E5F5"

            card = ctk.CTkFrame(
                canvas,
                fg_color=bg_color,
                corner_radius=10,
                height=80
            )
            card.pack(fill="x", padx=10, pady=5)

            # Title and time
            header_frame = ctk.CTkFrame(card, fg_color="transparent")
            header_frame.pack(fill="x", padx=15, pady=(8, 0))

            title_label = ctk.CTkLabel(
                header_frame,
                text=notif["title"],
                font=("Arial", 13, "bold"),
                anchor="w"
            )
            title_label.pack(side="left")

            time_label = ctk.CTkLabel(
                header_frame,
                text=notif["created_at"],
                font=("Arial", 10),
                text_color="gray"
            )
            time_label.pack(side="right")

            # Message
            msg_label = ctk.CTkLabel(
                card,
                text=notif["message"],
                font=("Arial", 12),
                anchor="w",
                wraplength=600
            )
            msg_label.pack(fill="x", padx=15, pady=(2, 8))

            # Action buttons row
            action_row = ctk.CTkFrame(card, fg_color="transparent")
            action_row.pack(fill="x", padx=15, pady=(0, 8))

            # Mark as read button for unread
            if not notif["is_read"]:
                mark_btn = ctk.CTkButton(
                    action_row,
                    text="✓ Mark Read",
                    width=100,
                    height=25,
                    font=("Arial", 11),
                    fg_color="#1976D2",
                    command=lambda nid=notif["id"]: mark_notification_read(nid) or refresh_notifications()
                )
                mark_btn.pack(side="right", padx=(5, 0))

            # Delete button for all notifications
            delete_btn = ctk.CTkButton(
                action_row,
                text="🗑 Delete",
                width=90,
                height=25,
                font=("Arial", 11),
                fg_color="#D32F2F",
                hover_color="#B71C1C",
                command=lambda nid=notif["id"]: delete_notification(nid) or refresh_notifications()
            )
            delete_btn.pack(side="right", padx=(5, 0))

    # Bottom buttons
    button_frame = ctk.CTkFrame(window, fg_color="transparent")
    button_frame.pack(pady=15)

    if unread > 0:
        mark_all_btn = ctk.CTkButton(
            button_frame,
            text="✓ Mark All Read",
            width=180,
            height=40,
            font=("Arial", 13, "bold"),
            fg_color="#2E7D32",
            command=lambda: mark_all_read(email) or refresh_notifications()
        )
        mark_all_btn.pack(side="left", padx=10)

    refresh_btn = ctk.CTkButton(
        button_frame,
        text="🔄 Refresh",
        width=120,
        height=40,
        font=("Arial", 13, "bold"),
        command=refresh_notifications
    )
    refresh_btn.pack(side="left", padx=10)

    def refresh_notifications():
        for widget in canvas.winfo_children():
            widget.destroy()
        # Reload
        unread_count = get_unread_count(email)
        count_label.configure(text=f"Unread Notifications: {unread_count}")
        # Re-populate (simplified - just destroy and recreate)
        window.destroy()
        open_notification_center(email)

    window.mainloop()


if __name__ == "__main__":
    print("FinSight Notification System Test")
    print("=" * 40)
    print("System loaded successfully!")