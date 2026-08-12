# FinSight - Project Implementation Summary

**Read Date:** 06-Aug-2026

---

## 📌 Project Overview

**FinSight** is a Python-based Personal Finance & Investment Intelligence Platform with a Tkinter/CustomTkinter GUI and SQLite database. It helps users track income, expenses, budgets, investments, and financial goals, with AI-powered insights and smart notifications.

**Version:** 2.0 | **Repository:** https://github.com/sanketsingh0/finsight

---

## 🗂️ Architecture - Module Breakdown

### Entry & Auth Layer
| File | Purpose |
|------|---------|
| `app.py` | Main launcher with Login/Register buttons, welcome screen |
| `login.py` | Login with role selection (User/Admin), bcrypt password check, records login_history, launches dashboard with user args |
| `register.py` | Registration with email validation, strong password regex, live password strength meter, bcrypt hashing, sends welcome email via SMTP |
| `forget_password.py` | Email-based OTP generation (6-digit) & sending via Gmail SMTP |
| `verify_otp.py` | OTP verification with 3-minute expiry (passed via CLI args) |
| `reset_password.py` | New password setup with strength validation after OTP |

### Core Finance Modules (all CLI-arg driven with `user_email`)
| File | Purpose |
|------|---------|
| `dashboard.py` | Main hub: sidebar (notifications, health score, dark mode toggle), feature cards, stat cards, admin panel, refresh alerts |
| `income.py` | Add income (source combo: Salary/Business/etc., amount, date, description, recurring), Treeview history |
| `expense.py` | Full CRUD: amount, category (from DB table), payment method, receipt type (Manual/Scan/Autofill) + receipt image upload, description, date |
| `budget.py` | Add/update/delete budgets per category per month/year, Treeview history |
| `investment.py` | Add/delete investments (Stock/MF/ETF/Bond/Gold/Crypto/FD), computes live current value & profit/loss per row |
| `financial_goal.py` | Add goals with target, saved, priority, date; shows remaining + progress % per row |
| `profile.py` | Editable profile: phone, DOB, profession, monthly income (digits only), income source, financial goal, risk profile, currency |
| `alert_settings.py` | Toggle budget/investment/goal/monthly-summary alerts + budget threshold (%) settings |
| `manage_users.py` | Admin only: search users, change roles, delete non-admin users, disable self-actions |

### Analytics & Intelligence Layer
| File | Purpose |
|------|---------|
| `database.py` | SQLite schema creation (see schema below), seeds default expense categories |
| `analytics_engine.py` | Spending pattern analysis, **Financial Health Score (0-100)** with 5 factors, 50/30/20 budget recommendations, investment insights, savings recommendations, financial summary |
| `ai_insights.py` | ML (scikit-learn) powered: linear regression trend detection, KMeans high-spend clustering, anomaly detection, expense prediction, risk scoring |
| `notification_system.py` | Notification CRUD, alert checks (budget threshold, investment ±10%, goal milestones/deadlines), email sending, Notification Center UI |
| `charts.py` | Matplotlib → CTkImage charts: expense pie, income-vs-expense bars, budget-vs-actual bars, investment pie, savings progress, financial overview |
| `analytics_dashboard.py` | 6-tab analytics UI: Health Score, Expenses Analysis, Budget Recommendations, Investment Insights, Financial Summary, AI Insights |
| `reports.py` | Export to **PDF** (ReportLab) & **Excel** (OpenPyXL) with styled multi-sheet reports + save dialog |

---

## 🗄️ Database Schema (users.db)

| Table | Key Columns |
|-------|-------------|
| `users` | name, email (unique), password (bcrypt), role ('user'/'admin'), phone, dob, risk_profile, profession, monthly_income, income_source, financial_goal, currency, last_login |
| `login_history` | user_email, login_time, logout_time |
| `income` | user_email, source, amount, description, income_date, is_recurring |
| `expenses` | user_email, amount, category, description, payment_method, receipt_type, receipt_image, expense_date |
| `budgets` | user_email, category, budget_amount, month, year |
| `investments` | user_id (FK→users.id), investment_type, investment_name, quantity, buy_price, current_price, purchase_date |
| `financial_goals` | user_id, goal_name, target_amount, saved_amount, target_date, priority, status |
| `expense_categories` | category_name (seeded: Food, Travel, Shopping, Bills, Medical, Fuel, Education, Entertainment, Insurance, Rent, Other) |
| `notifications` | user_email, title, message, type, is_read |
| `alert_settings` | user_email (unique), budget_alerts, investment_alerts, goal_reminders, monthly_summary, budget_threshold (default 80) |
| `health_scores` | user_email, score, calculated_date, details (JSON) |
| `recommendations` | user_email, recommendation_type, title, description, potential_savings, is_actioned |

---

## 🔐 Security Measures
- ✅ **bcrypt** password hashing (never stored plaintext)
- ✅ **Parameterized SQL queries** (SQL injection safe)
- ✅ **Strong password policy**: ≥8 chars, uppercase + lowercase + digit + special char
- ✅ **OTP with 3-minute expiry** for password reset
- ✅ **Role-based access**: admin-only user management panel
- ✅ **Sensitive config in `.gitignore`**: `.env`, `email_config.py`, `*.db`, `venv/`, `__pycache__/`

---

## ⚠️ Known Issues / Notes Spotted While Reading

1. **`dashboard.py` line 88** – `refresh_dashboard()` references `total_expense` but global declared as `total_expense` while initial variable is `total_expenses` → potential NameError on refresh.
2. **`investment.py`** – Email is now read from the `EMAIL` environment variable; no personal address is hardcoded.
3. **`profile.py`** – `monthly_income.isdigit()` fails if user enters decimals (only integers allowed).
4. **`manage_users.py`** – Delete button disabled for ALL admins; admins cannot delete other admins; can only change non-self users' roles.
5. **`verify_otp.py` / `reset_password.py`** – Depend on CLI args from previous window; if launched standalone they crash (no `sys.argv` length guard in verify_otp).
6. **Date formats** – Mixed `DD/MM/YYYY` and `YYYY-MM-DD`; handled via `parse_date()` in analytics but raw displays may be inconsistent.
7. **`check_project.py`** – Empty file (no content).
8. **Dark mode toggle** in dashboard (`mode_switch`) has `command=lambda: None` – not functional.
9. **`go_back` in budget.py** – Relaunches dashboard (re-subprocess) while other modules simply destroy window.
10. **`investment.py` / `financial_goal.py`** – use `user_id` (users table) while income/expense/budget use `user_email` – mixed key design.

---

## 🚀 How It Runs
```
python app.py          → Launcher
python login.py        → Direct login
python dashboard.py <name> <last_login> <email> <role>  → Dashboard
```

**Dependencies:** customtkinter, bcrypt, python-dotenv, reportlab, openpyxl, pandas, Pillow, matplotlib, scikit-learn, numpy

---

## ✅ Key Takeaways
- Fully functional finance tracker with 5 core modules (income, expense, budget, investment, goals)
- Strong analytics layer with health scoring (5 factors: savings rate 30, budget adherence 20, investment diversity 20, goal progress 15, income stability 15)
- Notification system with 4 alert types + email integration
- PDF/Excel report exports with professional styling
- Admin panel for role management
- All feature windows accept `user_email` as `sys.argv[1]` from dashboard

---
*Summary prepared for presentation prep. Ready for next task.*