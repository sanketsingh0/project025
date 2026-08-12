"""
FinSight - Personal Finance & Investment Intelligence Platform
==============================================================
Flask Web Application - Converted from Tkinter Desktop App
Deployable on Render
"""
import os
import sqlite3
import re
import random
import json
import io
import base64
from datetime import datetime, timedelta
from functools import wraps
from flask import (
    Flask, render_template, request, redirect, url_for,
    session, flash, jsonify, send_file, Response
)
import bcrypt
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Import analytics modules
from analytics_engine import (
    get_financial_summary,
    calculate_health_score,
    analyze_spending_patterns,
    generate_budget_recommendations,
    get_investment_insights,
    generate_savings_recommendations,
    run_full_analysis,
    parse_date
)
from notification_system import (
    get_notifications,
    get_unread_count,
    mark_notification_read,
    mark_all_read,
    delete_notification,
    delete_all_read_notifications,
    get_alert_settings,
    save_alert_settings,
    run_all_checks,
    create_notification
)
from ai_insights import (
    analyze_spending_patterns_ai,
    generate_ai_budget_recommendations,
    predict_future_expenses,
    detect_financial_anomalies,
    get_ai_financial_insights
)
from email_config import EMAIL, APP_PASSWORD

app = Flask(__name__)
app.secret_key = os.getenv("SECRET_KEY") or "dev-only-change-me"

# Secure session cookies when deployed behind Render HTTPS.
is_production = os.getenv("RENDER", "").lower() == "true" or os.getenv("FLASK_ENV") == "production"
app.config.update(
    SESSION_COOKIE_HTTPONLY=True,
    SESSION_COOKIE_SAMESITE="Lax",
    SESSION_COOKIE_SECURE=is_production,
    MAX_CONTENT_LENGTH=10 * 1024 * 1024,
)

from database import DB_PATH, get_db, init_db

# ============================================================
# AUTH DECORATORS
# ============================================================

def login_required(f):
    """Decorator to require login."""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_email' not in session:
            flash('Please login first', 'warning')
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated_function

def admin_required(f):
    """Decorator to require admin role."""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_email' not in session:
            flash('Please login first', 'warning')
            return redirect(url_for('login'))
        if session.get('user_role') != 'admin':
            flash('Access denied. Admin only.', 'danger')
            return redirect(url_for('dashboard'))
        return f(*args, **kwargs)
    return decorated_function

# ============================================================
# EMAIL HELPERS
# ============================================================

def send_email(to_email, subject, body):
    """Send email using SMTP. Returns False when SMTP is not configured."""
    if not EMAIL or not APP_PASSWORD:
        print("Email service is not configured; skipping email delivery.")
        return False
    try:
        import smtplib
        from email.message import EmailMessage
        msg = EmailMessage()
        msg["Subject"] = subject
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
# ROUTES - AUTHENTICATION
# ============================================================

@app.get("/health")
def health():
    """Render health check endpoint."""
    try:
        conn = get_db()
        conn.execute("SELECT 1")
        conn.close()
        return jsonify({"status": "ok", "database": "ok"}), 200
    except Exception as exc:
        app.logger.exception("Health check failed")
        return jsonify({"status": "error", "database": "unavailable", "error": str(exc)}), 503

@app.route('/')
def index():
    """Home page."""
    if 'user_email' in session:
        return redirect(url_for('dashboard'))
    return render_template('index.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    """User registration."""
    if request.method == 'POST':
        name = request.form.get('name', '').strip()
        email = request.form.get('email', '').strip()
        password = request.form.get('password', '')
        confirm = request.form.get('confirm_password', '')

        if not name or not email or not password or not confirm:
            flash('All fields are required', 'danger')
            return render_template('register.html')

        # Validate email
        email_pattern = r"^[\w\.-]+@[\w\.-]+\.\w+$"
        if not re.match(email_pattern, email):
            flash('Invalid Email Address', 'danger')
            return render_template('register.html')

        # Validate password strength
        password_pattern = (
            r"^(?=.*[a-z])"
            r"(?=.*[A-Z])"
            r"(?=.*\d)"
            r"(?=.*[@$!%*?&])"
            r"[A-Za-z\d@$!%*?&]{8,}$"
        )
        if not re.match(password_pattern, password):
            flash('Password must contain: Minimum 8 characters, One uppercase, One lowercase, One number, One special character', 'danger')
            return render_template('register.html')

        if password != confirm:
            flash('Passwords do not match', 'danger')
            return render_template('register.html')

        conn = get_db()
        cursor = conn.cursor()
        try:
            hashed_password = bcrypt.hashpw(
                password.encode('utf-8'),
                bcrypt.gensalt()
            ).decode('utf-8')

            admin_email = os.getenv("ADMIN_EMAIL", "").strip().lower()
            assigned_role = "admin" if admin_email and email.lower() == admin_email else "user"
            cursor.execute(
                "INSERT INTO users (name, email, password, role, created_at) VALUES (?, ?, ?, ?, ?)",
                (name, email, hashed_password, assigned_role, datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
            )
            conn.commit()

            # Send welcome email
            send_email(
                email,
                "🎉 Welcome to FinSight",
                f"""Hello {name},

Welcome to FinSight - Personal Finance & Investment Intelligence Platform!

Your account has been created successfully.

You can now:
• Track your income
• Manage your expenses
• View financial reports
• Monitor your savings
• Access your personal dashboard

Thank you for choosing FinSight.

Regards,
FinSight Team"""
            )

            flash('Registration Successful! Please login.', 'success')
            return redirect(url_for('login'))
        except sqlite3.IntegrityError:
            flash('Email already exists', 'danger')
        finally:
            conn.close()

    return render_template('register.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    """User login."""
    if request.method == 'POST':
        email = request.form.get('email', '').strip()
        password = request.form.get('password', '')
        login_type = request.form.get('login_type', 'user')

        if not email or not password:
            flash('All fields are required', 'danger')
            return render_template('login.html')

        conn = get_db()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM users WHERE email=?", (email,))
        user = cursor.fetchone()

        if user:
            role = user['role']
            stored_password = user['password']

            if bcrypt.checkpw(password.encode("utf-8"), stored_password.encode("utf-8")):
                # Check login type
                if login_type != role:
                    if role == "admin":
                        flash('This is an Admin account. Please select Admin Login.', 'danger')
                    else:
                        flash('This is a User account. Please select User Login.', 'danger')
                    conn.close()
                    return render_template('login.html')

                # Update login history
                current_time = datetime.now().strftime("%d-%m-%Y %I:%M:%S %p")
                cursor.execute(
                    "INSERT INTO login_history (user_email, login_time) VALUES (?, ?)",
                    (email, current_time)
                )
                cursor.execute(
                    "UPDATE users SET last_login=? WHERE email=?",
                    (current_time, email)
                )
                conn.commit()

                # Set session
                session['user_email'] = email
                session['user_name'] = user['name']
                session['user_role'] = role
                session['last_login'] = current_time

                conn.close()
                flash('Login Successful!', 'success')
                return redirect(url_for('dashboard'))
            else:
                flash('Invalid Email or Password', 'danger')
        else:
            flash('Invalid Email or Password', 'danger')

        conn.close()

    return render_template('login.html')

@app.route('/logout')
@login_required
def logout():
    """Logout user."""
    session.clear()
    flash('Logged out successfully', 'success')
    return redirect(url_for('login'))

@app.route('/forgot-password', methods=['GET', 'POST'])
def forgot_password():
    """Send OTP for password reset."""
    if request.method == 'POST':
        email = request.form.get('email', '').strip()

        if not email:
            flash('Please enter your email', 'danger')
            return render_template('forgot_password.html')

        conn = get_db()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM users WHERE email=?", (email,))
        user = cursor.fetchone()
        conn.close()

        if user is None:
            flash('Email is not registered', 'danger')
            return render_template('forgot_password.html')

        # Generate OTP
        generated_otp = str(random.randint(100000, 999999))
        otp_time = datetime.now()

        # Store OTP in session
        session['reset_email'] = email
        session['reset_otp'] = generated_otp
        session['reset_otp_time'] = otp_time.isoformat()

        # Send OTP email
        sent = send_email(
            email,
            "Password Reset OTP",
            f"""Hello,

Your OTP for password reset is:

{generated_otp}

⚠ This OTP is valid for only 3 minutes.

Do not share this OTP with anyone.

Regards,
FinSight"""
        )

        if sent:
            flash('OTP sent successfully!', 'success')
            return redirect(url_for('verify_otp'))
        else:
            flash('Failed to send OTP. Please try again.', 'danger')

    return render_template('forgot_password.html')

@app.route('/verify-otp', methods=['GET', 'POST'])
def verify_otp():
    """Verify OTP."""
    if 'reset_otp' not in session:
        flash('Please request a new OTP', 'warning')
        return redirect(url_for('forgot_password'))

    if request.method == 'POST':
        entered_otp = request.form.get('otp', '').strip()

        if not entered_otp:
            flash('Please enter the OTP', 'danger')
            return render_template('verify_otp.html')

        # Check OTP expiry (3 minutes)
        otp_time = datetime.fromisoformat(session['reset_otp_time'])
        time_difference = datetime.now() - otp_time

        if time_difference.total_seconds() > 180:
            session.pop('reset_otp', None)
            session.pop('reset_otp_time', None)
            flash('OTP has expired. Please request a new OTP.', 'danger')
            return redirect(url_for('forgot_password'))

        if entered_otp != session['reset_otp']:
            flash('Invalid OTP', 'danger')
            return render_template('verify_otp.html')

        flash('OTP Verified Successfully!', 'success')
        return redirect(url_for('reset_password'))

    return render_template('verify_otp.html')

@app.route('/reset-password', methods=['GET', 'POST'])
def reset_password():
    """Reset password."""
    if 'reset_email' not in session:
        flash('Please verify OTP first', 'warning')
        return redirect(url_for('forgot_password'))

    if request.method == 'POST':
        new_password = request.form.get('new_password', '')
        confirm_password = request.form.get('confirm_password', '')

        if not new_password or not confirm_password:
            flash('All fields are required', 'danger')
            return render_template('reset_password.html')

        # Validate password strength
        password_pattern = (
            r"^(?=.*[a-z])"
            r"(?=.*[A-Z])"
            r"(?=.*\d)"
            r"(?=.*[@$!%*?&])"
            r"[A-Za-z\d@$!%*?&]{8,}$"
        )
        if not re.match(password_pattern, new_password):
            flash('Password must contain: Minimum 8 characters, One uppercase, One lowercase, One number, One special character', 'danger')
            return render_template('reset_password.html')

        if new_password != confirm_password:
            flash('Passwords do not match', 'danger')
            return render_template('reset_password.html')

        email = session['reset_email']
        conn = get_db()
        cursor = conn.cursor()

        hashed_password = bcrypt.hashpw(
            new_password.encode("utf-8"),
            bcrypt.gensalt()
        ).decode("utf-8")

        cursor.execute(
            "UPDATE users SET password=? WHERE email=?",
            (hashed_password, email)
        )
        conn.commit()
        conn.close()

        # Clear session
        session.pop('reset_email', None)
        session.pop('reset_otp', None)
        session.pop('reset_otp_time', None)

        flash('Password Updated Successfully! Please login.', 'success')
        return redirect(url_for('login'))

    return render_template('reset_password.html')

# ============================================================
# ROUTES - DASHBOARD
# ============================================================

@app.route('/dashboard')
@login_required
def dashboard():
    """Main dashboard."""
    email = session['user_email']
    name = session['user_name']
    role = session['user_role']
    last_login = session.get('last_login', 'Not Available')

    # Get dashboard data
    summary = get_financial_summary(email)
    health = calculate_health_score(email)
    unread = get_unread_count(email)

    return render_template(
        'dashboard.html',
        name=name,
        email=email,
        role=role,
        last_login=last_login,
        summary=summary,
        health=health,
        unread=unread
    )

# ============================================================
# ROUTES - INCOME
# ============================================================

@app.route('/income', methods=['GET', 'POST'])
@login_required
def income():
    """Income management."""
    email = session['user_email']
    conn = get_db()
    cursor = conn.cursor()

    if request.method == 'POST':
        source = request.form.get('source', '')
        amount = request.form.get('amount', '').strip()
        description = request.form.get('description', '').strip()
        income_date = request.form.get('income_date', '').strip()
        recurring = request.form.get('is_recurring', 'No')

        if not amount:
            flash('Amount is required', 'danger')
        else:
            try:
                amount = float(amount)
                cursor.execute("""
                    INSERT INTO income (user_email, source, amount, description, income_date, is_recurring, created_at)
                    VALUES (?, ?, ?, ?, ?, ?, ?)
                """, (email, source, amount, description, income_date, recurring,
                      datetime.now().strftime("%Y-%m-%d %H:%M:%S")))
                conn.commit()
                flash('Income Added Successfully!', 'success')
            except ValueError:
                flash('Amount must be numeric', 'danger')

    # Load income records
    cursor.execute("""
        SELECT income_id, source, amount, description, income_date, is_recurring
        FROM income WHERE user_email=? ORDER BY income_id DESC
    """, (email,))
    income_records = cursor.fetchall()
    conn.close()

    return render_template('income.html', income_records=income_records)

@app.route('/income/delete/<int:income_id>')
@login_required
def delete_income(income_id):
    """Delete income record."""
    email = session['user_email']
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM income WHERE income_id=? AND user_email=?", (income_id, email))
    conn.commit()
    conn.close()
    flash('Income deleted successfully', 'success')
    return redirect(url_for('income'))

# ============================================================
# ROUTES - EXPENSES
# ============================================================

@app.route('/expenses', methods=['GET', 'POST'])
@login_required
def expenses():
    """Expense management."""
    email = session['user_email']
    conn = get_db()
    cursor = conn.cursor()

    # Load categories
    cursor.execute("SELECT category_name FROM expense_categories ORDER BY category_name")
    categories = [row['category_name'] for row in cursor.fetchall()]

    if request.method == 'POST':
        amount = request.form.get('amount', '').strip()
        category = request.form.get('category', '')
        description = request.form.get('description', '').strip()
        payment_method = request.form.get('payment_method', 'Cash')
        expense_date = request.form.get('expense_date', '').strip()
        receipt_type = request.form.get('receipt_type', 'Manual')

        if not amount:
            flash('Amount is required', 'danger')
        else:
            try:
                amount = float(amount)
                cursor.execute("""
                    INSERT INTO expenses (user_email, amount, category, description, payment_method,
                                         receipt_type, expense_date, created_at)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                """, (email, amount, category, description, payment_method, receipt_type,
                      expense_date, datetime.now().strftime("%Y-%m-%d %H:%M:%S")))
                conn.commit()
                flash('Expense Added Successfully!', 'success')
            except ValueError:
                flash('Amount must be numeric', 'danger')

    # Load expenses
    cursor.execute("""
        SELECT expense_id, amount, category, description, payment_method, receipt_type, expense_date
        FROM expenses WHERE user_email=? ORDER BY expense_id DESC
    """, (email,))
    expense_records = cursor.fetchall()
    conn.close()

    return render_template(
        'expenses.html',
        expense_records=expense_records,
        categories=categories
    )

@app.route('/expenses/delete/<int:expense_id>')
@login_required
def delete_expense(expense_id):
    """Delete expense record."""
    email = session['user_email']
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM expenses WHERE expense_id=? AND user_email=?", (expense_id, email))
    conn.commit()
    conn.close()
    flash('Expense deleted successfully', 'success')
    return redirect(url_for('expenses'))

# ============================================================
# ROUTES - BUDGETS
# ============================================================

@app.route('/budgets', methods=['GET', 'POST'])
@login_required
def budgets():
    """Budget management."""
    email = session['user_email']
    conn = get_db()
    cursor = conn.cursor()

    # Load categories
    cursor.execute("SELECT category_name FROM expense_categories ORDER BY category_name")
    categories = [row['category_name'] for row in cursor.fetchall()]

    current_month = datetime.now().month
    current_year = datetime.now().year

    if request.method == 'POST':
        category = request.form.get('category', '')
        budget_amount = request.form.get('budget_amount', '').strip()
        month = request.form.get('month', str(current_month))
        year = request.form.get('year', str(current_year))

        if not budget_amount:
            flash('Budget Amount Required', 'danger')
        else:
            try:
                budget_amount = float(budget_amount)
                cursor.execute("""
                    INSERT INTO budgets (user_email, category, budget_amount, month, year, created_at)
                    VALUES (?, ?, ?, ?, ?, ?)
                """, (email, category, budget_amount, int(month), int(year),
                      datetime.now().strftime("%Y-%m-%d %H:%M:%S")))
                conn.commit()
                flash('Budget Added Successfully!', 'success')
            except ValueError:
                flash('Budget must be numeric', 'danger')

    # Load budgets
    cursor.execute("""
        SELECT budget_id, category, budget_amount, month, year
        FROM budgets WHERE user_email=? ORDER BY budget_id DESC
    """, (email,))
    budget_records = cursor.fetchall()
    conn.close()

    return render_template(
        'budgets.html',
        budget_records=budget_records,
        categories=categories,
        current_month=current_month,
        current_year=current_year
    )

@app.route('/budgets/delete/<int:budget_id>')
@login_required
def delete_budget(budget_id):
    """Delete budget record."""
    email = session['user_email']
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM budgets WHERE budget_id=? AND user_email=?", (budget_id, email))
    conn.commit()
    conn.close()
    flash('Budget deleted successfully', 'success')
    return redirect(url_for('budgets'))

# ============================================================
# ROUTES - INVESTMENTS
# ============================================================

@app.route('/investments', methods=['GET', 'POST'])
@login_required
def investments():
    """Investment management."""
    email = session['user_email']
    conn = get_db()
    cursor = conn.cursor()

    if request.method == 'POST':
        inv_type = request.form.get('investment_type', 'Stock')
        inv_name = request.form.get('investment_name', '').strip()
        quantity = request.form.get('quantity', '').strip()
        buy_price = request.form.get('buy_price', '').strip()
        current_price = request.form.get('current_price', '').strip()
        purchase_date = request.form.get('purchase_date', '').strip()

        if not inv_name or not quantity or not buy_price or not current_price:
            flash('All fields are required', 'danger')
        else:
            try:
                quantity = float(quantity)
                buy_price = float(buy_price)
                current_price = float(current_price)

                # Get user ID
                cursor.execute("SELECT id FROM users WHERE email=?", (email,))
                user_row = cursor.fetchone()
                if user_row:
                    user_id = user_row['id']
                    cursor.execute("""
                        INSERT INTO investments (user_id, investment_type, investment_name, quantity,
                                                buy_price, current_price, purchase_date, created_at)
                        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                    """, (user_id, inv_type, inv_name, quantity, buy_price, current_price,
                          purchase_date, datetime.now().strftime("%Y-%m-%d %H:%M:%S")))
                    conn.commit()
                    flash('Investment Added Successfully!', 'success')
                else:
                    flash('User not found', 'danger')
            except ValueError:
                flash('Quantity and Prices must be numeric', 'danger')

    # Load investments
    cursor.execute("""
        SELECT i.investment_id, i.investment_type, i.investment_name, i.quantity,
               i.buy_price, i.current_price,
               (i.quantity * i.current_price) as current_value,
               ((i.current_price - i.buy_price) * i.quantity) as profit_loss
        FROM investments i
        WHERE i.user_id = (SELECT id FROM users WHERE email=?)
        ORDER BY i.investment_id DESC
    """, (email,))
    investment_records = cursor.fetchall()
    conn.close()

    return render_template('investments.html', investment_records=investment_records)

@app.route('/investments/delete/<int:investment_id>')
@login_required
def delete_investment(investment_id):
    """Delete investment record."""
    email = session['user_email']
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("""
        DELETE FROM investments
        WHERE investment_id=? AND user_id=(SELECT id FROM users WHERE email=?)
    """, (investment_id, email))
    conn.commit()
    conn.close()
    flash('Investment deleted successfully', 'success')
    return redirect(url_for('investments'))

# ============================================================
# ROUTES - FINANCIAL GOALS
# ============================================================

@app.route('/goals', methods=['GET', 'POST'])
@login_required
def goals():
    """Financial goals management."""
    email = session['user_email']
    conn = get_db()
    cursor = conn.cursor()

    if request.method == 'POST':
        goal_name = request.form.get('goal_name', '').strip()
        target_amount = request.form.get('target_amount', '').strip()
        saved_amount = request.form.get('saved_amount', '').strip()
        target_date = request.form.get('target_date', '').strip()
        priority = request.form.get('priority', 'Medium')

        if not goal_name or not target_amount or not saved_amount:
            flash('All fields are required', 'danger')
        else:
            try:
                target_amount = float(target_amount)
                saved_amount = float(saved_amount)

                cursor.execute("SELECT id FROM users WHERE email=?", (email,))
                user_row = cursor.fetchone()
                if user_row:
                    user_id = user_row['id']
                    cursor.execute("""
                        INSERT INTO financial_goals (user_id, goal_name, target_amount, saved_amount,
                                                    target_date, priority, created_at)
                        VALUES (?, ?, ?, ?, ?, ?, ?)
                    """, (user_id, goal_name, target_amount, saved_amount, target_date, priority,
                          datetime.now().strftime("%Y-%m-%d %H:%M:%S")))
                    conn.commit()
                    flash('Goal Saved Successfully!', 'success')
                else:
                    flash('User not found', 'danger')
            except ValueError:
                flash('Amounts must be numeric', 'danger')

    # Load goals
    cursor.execute("""
        SELECT g.goal_id, g.goal_name, g.target_amount, g.saved_amount,
               (g.target_amount - g.saved_amount) as remaining,
               CASE WHEN g.target_amount > 0
                    THEN ROUND((g.saved_amount * 100.0 / g.target_amount), 1)
                    ELSE 0 END as progress,
               g.priority, g.status
        FROM financial_goals g
        WHERE g.user_id = (SELECT id FROM users WHERE email=?)
        ORDER BY g.goal_id DESC
    """, (email,))
    goal_records = cursor.fetchall()
    conn.close()

    return render_template('goals.html', goal_records=goal_records)

@app.route('/goals/delete/<int:goal_id>')
@login_required
def delete_goal(goal_id):
    """Delete goal record."""
    email = session['user_email']
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("""
        DELETE FROM financial_goals
        WHERE goal_id=? AND user_id=(SELECT id FROM users WHERE email=?)
    """, (goal_id, email))
    conn.commit()
    conn.close()
    flash('Goal deleted successfully', 'success')
    return redirect(url_for('goals'))

# ============================================================
# ROUTES - PROFILE
# ============================================================

@app.route('/profile', methods=['GET', 'POST'])
@login_required
def profile():
    """User profile management."""
    email = session['user_email']
    conn = get_db()
    cursor = conn.cursor()

    if request.method == 'POST':
        phone = request.form.get('phone', '').strip()
        dob = request.form.get('dob', '').strip()
        profession = request.form.get('profession', '')
        monthly_income = request.form.get('monthly_income', '').strip()
        income_source = request.form.get('income_source', '')
        financial_goal = request.form.get('financial_goal', '').strip()
        risk_profile = request.form.get('risk_profile', 'Medium')
        currency = request.form.get('currency', 'INR')

        if monthly_income and not monthly_income.isdigit():
            flash('Monthly Income must contain numbers only', 'danger')
        else:
            cursor.execute("""
                UPDATE users SET
                    phone = ?, dob = ?, profession = ?, monthly_income = ?,
                    income_source = ?, financial_goal = ?, risk_profile = ?, currency = ?
                WHERE email = ?
            """, (phone, dob, profession, monthly_income, income_source,
                  financial_goal, risk_profile, currency, email))
            conn.commit()
            flash('Profile Updated Successfully!', 'success')

    # Load profile
    cursor.execute("""
        SELECT name, email, phone, dob, profession, monthly_income,
               income_source, financial_goal, risk_profile, currency
        FROM users WHERE email=?
    """, (email,))
    user = cursor.fetchone()
    conn.close()

    return render_template('profile.html', user=user)

# ============================================================
# ROUTES - NOTIFICATIONS
# ============================================================

@app.route('/notifications')
@login_required
def notifications():
    """Notification center."""
    email = session['user_email']
    notifs = get_notifications(email, 100)
    unread = get_unread_count(email)
    return render_template('notifications.html', notifications=notifs, unread=unread)

@app.route('/notifications/mark-read/<int:notification_id>')
@login_required
def mark_read(notification_id):
    """Mark notification as read."""
    mark_notification_read(notification_id)
    return redirect(url_for('notifications'))

@app.route('/notifications/mark-all-read')
@login_required
def mark_all_read_route():
    """Mark all notifications as read."""
    email = session['user_email']
    mark_all_read(email)
    return redirect(url_for('notifications'))

@app.route('/notifications/delete/<int:notification_id>')
@login_required
def delete_notification_route(notification_id):
    """Delete notification."""
    delete_notification(notification_id)
    return redirect(url_for('notifications'))

@app.route('/notifications/run-checks')
@login_required
def run_checks():
    """Run all alert checks."""
    email = session['user_email']
    results = run_all_checks(email)
    flash('Alert checks completed!', 'success')
    return redirect(url_for('notifications'))

# ============================================================
# ROUTES - ALERT SETTINGS
# ============================================================

@app.route('/alert-settings', methods=['GET', 'POST'])
@login_required
def alert_settings():
    """Alert settings management."""
    email = session['user_email']

    if request.method == 'POST':
        budget_alerts = 1 if request.form.get('budget_alerts') else 0
        investment_alerts = 1 if request.form.get('investment_alerts') else 0
        goal_reminders = 1 if request.form.get('goal_reminders') else 0
        monthly_summary = 1 if request.form.get('monthly_summary') else 0
        budget_threshold = request.form.get('budget_threshold', 80)

        try:
            budget_threshold = float(budget_threshold)
            if budget_threshold < 1 or budget_threshold > 100:
                flash('Threshold must be between 1 and 100', 'danger')
                settings = get_alert_settings(email)
                return render_template('alert_settings.html', settings=settings)
        except ValueError:
            flash('Threshold must be a number', 'danger')
            settings = get_alert_settings(email)
            return render_template('alert_settings.html', settings=settings)

        new_settings = {
            "budget_alerts": budget_alerts,
            "investment_alerts": investment_alerts,
            "goal_reminders": goal_reminders,
            "monthly_summary": monthly_summary,
            "budget_threshold": budget_threshold
        }
        save_alert_settings(email, new_settings)
        flash('Alert settings saved successfully!', 'success')

    settings = get_alert_settings(email)
    return render_template('alert_settings.html', settings=settings)

# ============================================================
# ROUTES - ANALYTICS
# ============================================================

@app.route('/analytics')
@login_required
def analytics():
    """Analytics dashboard."""
    email = session['user_email']
    analysis = run_full_analysis(email)
    # Normalize analytics payloads so templates remain compatible with
    # users who have no investments or older database records.
    analysis.setdefault('investment_insights', {})
    analysis['investment_insights'].setdefault('total_invested', 0)
    analysis['investment_insights'].setdefault('current_value', 0)
    analysis['investment_insights'].setdefault('profit_loss', 0)
    analysis['investment_insights'].setdefault('roi', 0)
    analysis['investment_insights'].setdefault('type_breakdown', {})
    analysis['investment_insights'].setdefault('insights', [])

    ai_insights = get_ai_financial_insights(email)
    return render_template(
        'analytics.html',
        analysis=analysis,
        ai_insights=ai_insights
    )

# ============================================================
# ROUTES - REPORTS
# ============================================================

@app.route('/reports')
@login_required
def reports():
    """Reports dashboard."""
    email = session['user_email']
    summary = get_financial_summary(email)
    health = calculate_health_score(email)
    spending = analyze_spending_patterns(email)
    budget_recs = generate_budget_recommendations(email)
    investment = get_investment_insights(email)
    # Normalize investment data for users with no investment records.
    investment = investment or {}
    investment.setdefault('total_invested', 0)
    investment.setdefault('current_value', 0)
    investment.setdefault('profit_loss', 0)
    investment.setdefault('roi', 0)
    investment.setdefault('type_breakdown', {})
    investment.setdefault('insights', [])

    return render_template(
        'reports.html',
        summary=summary,
        health=health,
        spending=spending,
        budget_recs=budget_recs,
        investment=investment
    )

@app.route('/reports/export/pdf')
@login_required
def export_pdf():
    """Export report as PDF."""
    email = session['user_email']
    try:
        from reports import generate_pdf_report
        output_path = generate_pdf_report(email)
        return send_file(output_path, as_attachment=True)
    except Exception as e:
        flash(f'Failed to generate PDF: {str(e)}', 'danger')
        return redirect(url_for('reports'))

@app.route('/reports/export/excel')
@login_required
def export_excel():
    """Export report as Excel."""
    email = session['user_email']
    try:
        from reports import generate_excel_report
        output_path = generate_excel_report(email)
        return send_file(output_path, as_attachment=True)
    except Exception as e:
        flash(f'Failed to generate Excel: {str(e)}', 'danger')
        return redirect(url_for('reports'))

# ============================================================
# ROUTES - ADMIN
# ============================================================

@app.route('/admin/users')
@admin_required
def manage_users():
    """Admin - manage users."""
    conn = get_db()
    cursor = conn.cursor()
    search = request.args.get('search', '')

    if search:
        cursor.execute("""
            SELECT name, email, role, last_login, created_at
            FROM users WHERE name LIKE ? OR email LIKE ?
            ORDER BY id DESC
        """, (f"%{search}%", f"%{search}%"))
    else:
        cursor.execute("""
            SELECT name, email, role, last_login, created_at
            FROM users ORDER BY id DESC
        """)
    users = cursor.fetchall()
    conn.close()

    return render_template('manage_users.html', users=users, search=search)

@app.route('/admin/users/change-role/<email>')
@admin_required
def change_role(email):
    """Admin - change user role."""
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("SELECT role FROM users WHERE email=?", (email,))
    row = cursor.fetchone()
    if row:
        new_role = 'admin' if row['role'] == 'user' else 'user'
        cursor.execute("UPDATE users SET role=? WHERE email=?", (new_role, email))
        conn.commit()
        flash(f'Role changed to {new_role}', 'success')
    conn.close()
    return redirect(url_for('manage_users'))

@app.route('/admin/users/delete/<email>')
@admin_required
def delete_user(email):
    """Admin - delete user."""
    if email == session['user_email']:
        flash('Cannot delete yourself', 'danger')
        return redirect(url_for('manage_users'))

    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("SELECT role FROM users WHERE email=?", (email,))
    row = cursor.fetchone()
    if row and row['role'] == 'admin':
        flash('Cannot delete admin users', 'danger')
    else:
        cursor.execute("DELETE FROM users WHERE email=?", (email,))
        conn.commit()
        flash('User deleted successfully', 'success')
    conn.close()
    return redirect(url_for('manage_users'))

# ============================================================
# API ROUTES
# ============================================================

@app.route('/api/dashboard-data')
@login_required
def api_dashboard_data():
    """API - get dashboard data."""
    email = session['user_email']
    summary = get_financial_summary(email)
    health = calculate_health_score(email)
    return jsonify({
        'summary': summary,
        'health': health
    })

@app.route('/api/health-score')
@login_required
def api_health_score():
    """API - get health score."""
    email = session['user_email']
    health = calculate_health_score(email)
    return jsonify(health)

@app.route('/api/spending-analysis')
@login_required
def api_spending_analysis():
    """API - get spending analysis."""
    email = session['user_email']
    spending = analyze_spending_patterns(email)
    return jsonify(spending)

@app.route('/api/ai-insights')
@login_required
def api_ai_insights():
    """API - get AI insights."""
    email = session['user_email']
    insights = get_ai_financial_insights(email)
    return jsonify(insights)

# ============================================================
# MAIN
# ============================================================

# Initialize database on startup (for gunicorn)
init_db()

if __name__ == '__main__':
    port = int(os.getenv('PORT', 5000))
    app.run(host='0.0.0.0', port=port, debug=False)
