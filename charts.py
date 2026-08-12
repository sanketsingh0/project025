"""
FinSight - Charts & Visualization Module
==========================================
Pie charts, bar graphs, and visual comparisons for
expenses, budget, income, investments, and savings.
"""

import matplotlib
matplotlib.use("Agg")  # Non-interactive backend for embedding in CTk
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from matplotlib.backends.backend_agg import FigureCanvasAgg
import io
from PIL import Image
import sqlite3
from datetime import datetime
from analytics_engine import parse_date, get_financial_summary

# Tkinter imports - only needed for GUI mode, not for web server
try:
    import customtkinter as ctk
    GUI_AVAILABLE = True
except ImportError:
    GUI_AVAILABLE = False

# Configure matplotlib for consistent styling
plt.rcParams['font.family'] = 'sans-serif'
plt.rcParams['font.size'] = 10
plt.rcParams['axes.titlesize'] = 13
plt.rcParams['axes.labelsize'] = 10
plt.rcParams['axes.spines.top'] = False
plt.rcParams['axes.spines.right'] = False
plt.rcParams['figure.facecolor'] = 'white'
plt.rcParams['axes.facecolor'] = 'white'
plt.rcParams['savefig.dpi'] = 100
plt.rcParams['savefig.bbox'] = 'tight'
plt.rcParams['savefig.pad_inches'] = 0.2


def fig_to_ctk_image(fig, width, height):
    """Convert a matplotlib figure to a CTk-compatible image."""
    buf = io.BytesIO()
    fig.savefig(buf, format='PNG', dpi=100, bbox_inches='tight', pad_inches=0.2)
    buf.seek(0)
    img = Image.open(buf)
    img = img.resize((width, height), Image.LANCZOS)
    plt.close(fig)  # Close figure to free memory
    return ctk.CTkImage(light_image=img, dark_image=img, size=(width, height))


def create_empty_chart(message, width=500, height=400):
    """Create an empty chart with a message."""
    fig, ax = plt.subplots(figsize=(5, 4))
    ax.text(0.5, 0.5, message, ha='center', va='center', fontsize=14, transform=ax.transAxes)
    ax.set_axis_off()
    img = fig_to_ctk_image(fig, width, height)
    return img


def create_expense_pie_chart(email, width=500, height=400):
    """
    Pie chart: Expenses breakdown by category (current month).
    """
    conn = sqlite3.connect("users.db")
    cursor = conn.cursor()
    cursor.execute("""
        SELECT category, amount, expense_date FROM expenses
        WHERE user_email = ?
    """, (email,))
    rows = cursor.fetchall()
    conn.close()

    current_month = datetime.now().month
    current_year = datetime.now().year
    category_totals = {}
    for cat, amt, exp_date in rows:
        d = parse_date(exp_date)
        if d and d.month == current_month and d.year == current_year:
            category_totals[cat] = category_totals.get(cat, 0) + amt

    if not category_totals:
        return create_empty_chart("No expenses this month", width, height)

    labels = list(category_totals.keys())
    sizes = list(category_totals.values())
    colors = plt.cm.Set3(range(len(labels)))

    fig, ax = plt.subplots(figsize=(5, 4))
    wedges, texts, autotexts = ax.pie(
        sizes, labels=None, autopct='%1.1f%%',
        colors=colors, startangle=90,
        textprops={'fontsize': 9}
    )
    ax.set_title("Expenses by Category (This Month)", fontweight='bold')
    legend_labels = [f"{l}: ₹{s:,.0f}" for l, s in zip(labels, sizes)]
    ax.legend(wedges, legend_labels, title="Categories", loc="center left",
              bbox_to_anchor=(1, 0, 0.5, 1), fontsize=9)

    img = fig_to_ctk_image(fig, width, height)
    return img


def create_income_vs_expense_bar_chart(email, width=500, height=400):
    """
    Bar chart: Income vs Expenses by month (last 6 months).
    """
    conn = sqlite3.connect("users.db")
    cursor = conn.cursor()

    # Get all income
    cursor.execute("SELECT amount, income_date FROM income WHERE user_email = ?", (email,))
    income_rows = cursor.fetchall()
    # Get all expenses
    cursor.execute("SELECT amount, expense_date FROM expenses WHERE user_email = ?", (email,))
    expense_rows = cursor.fetchall()
    conn.close()

    # Group by month for last 6 months
    months_data = {}
    for i in range(5, -1, -1):
        m = datetime.now().month - i
        y = datetime.now().year
        while m < 1:
            m += 12
            y -= 1
        month_label = datetime(y, m, 1).strftime("%b %y")
        months_data[month_label] = {"income": 0, "expense": 0}

    for amt, inc_date in income_rows:
        d = parse_date(inc_date)
        if d:
            label = d.strftime("%b %y")
            if label in months_data:
                months_data[label]["income"] += amt

    for amt, exp_date in expense_rows:
        d = parse_date(exp_date)
        if d:
            label = d.strftime("%b %y")
            if label in months_data:
                months_data[label]["expense"] += amt

    labels = list(months_data.keys())
    incomes = [months_data[l]["income"] for l in labels]
    expenses = [months_data[l]["expense"] for l in labels]

    fig, ax = plt.subplots(figsize=(5, 4))
    x = range(len(labels))
    width_bar = 0.35
    ax.bar([i - width_bar/2 for i in x], incomes, width_bar, label='Income', color='#4CAF50')
    ax.bar([i + width_bar/2 for i in x], expenses, width_bar, label='Expenses', color='#F44336')

    ax.set_xlabel('Month')
    ax.set_ylabel('Amount (₹)')
    ax.set_title('Income vs Expenses (6 Months)', fontweight='bold')
    ax.set_xticks(x)
    ax.set_xticklabels(labels, fontsize=9, rotation=30)
    ax.legend(fontsize=10)
    ax.yaxis.set_major_formatter(plt.FuncFormatter(lambda v, _: f'₹{v:,.0f}'))

    plt.tight_layout()
    img = fig_to_ctk_image(fig, width, height)
    return img


def create_budget_vs_actual_bar_chart(email, width=500, height=400):
    """
    Bar chart: Budget vs Actual spending by category (current month).
    """
    conn = sqlite3.connect("users.db")
    cursor = conn.cursor()

    current_month = datetime.now().month
    current_year = datetime.now().year

    # Get budgets for current month
    cursor.execute("""
        SELECT category, budget_amount FROM budgets
        WHERE user_email = ? AND month = ? AND year = ?
    """, (email, current_month, current_year))
    budget_rows = cursor.fetchall()

    if not budget_rows:
        conn.close()
        return create_empty_chart("No budgets set for this month", width, height)

    # Get actual spending
    cursor.execute("SELECT category, amount, expense_date FROM expenses WHERE user_email = ?", (email,))
    expense_rows = cursor.fetchall()
    conn.close()

    actual_spend = {}
    for cat, amt, exp_date in expense_rows:
        d = parse_date(exp_date)
        if d and d.month == current_month and d.year == current_year:
            actual_spend[cat] = actual_spend.get(cat, 0) + amt

    categories = [r[0] for r in budget_rows]
    budget_vals = [r[1] for r in budget_rows]
    actual_vals = [actual_spend.get(cat, 0) for cat in categories]

    fig, ax = plt.subplots(figsize=(5, 4))
    x = range(len(categories))
    width_bar = 0.35
    ax.bar([i - width_bar/2 for i in x], budget_vals, width_bar, label='Budget', color='#2196F3')
    ax.bar([i + width_bar/2 for i in x], actual_vals, width_bar, label='Actual', color='#FF9800')

    ax.set_xlabel('Category')
    ax.set_ylabel('Amount (₹)')
    ax.set_title('Budget vs Actual Spending', fontweight='bold')
    ax.set_xticks(x)
    ax.set_xticklabels(categories, fontsize=9, rotation=30)
    ax.legend(fontsize=10)
    ax.yaxis.set_major_formatter(plt.FuncFormatter(lambda v, _: f'₹{v:,.0f}'))

    plt.tight_layout()
    img = fig_to_ctk_image(fig, width, height)
    return img


def create_investment_pie_chart(email, width=500, height=400):
    """
    Pie chart: Investment allocation by type.
    """
    conn = sqlite3.connect("users.db")
    cursor = conn.cursor()
    user_id = None
    cursor.execute("SELECT id FROM users WHERE email = ?", (email,))
    row = cursor.fetchone()
    if row:
        user_id = row[0]
    if not user_id:
        conn.close()
        return create_empty_chart("No investments found", width, height)

    cursor.execute("""
        SELECT investment_type, SUM(quantity * current_price)
        FROM investments WHERE user_id = ?
        GROUP BY investment_type
    """, (user_id,))
    inv_data = cursor.fetchall()
    conn.close()

    if not inv_data:
        return create_empty_chart("No investments yet", width, height)

    labels = [r[0] for r in inv_data]
    sizes = [r[1] for r in inv_data]
    colors = plt.cm.Pastel1(range(len(labels)))

    fig, ax = plt.subplots(figsize=(5, 4))
    wedges, texts, autotexts = ax.pie(
        sizes, labels=None, autopct='%1.1f%%',
        colors=colors, startangle=90,
        textprops={'fontsize': 9}
    )
    ax.set_title("Portfolio Allocation by Type", fontweight='bold')
    legend_labels = [f"{l}: ₹{s:,.0f}" for l, s in zip(labels, sizes)]
    ax.legend(wedges, legend_labels, title="Types", loc="center left",
              bbox_to_anchor=(1, 0, 0.5, 1), fontsize=9)

    img = fig_to_ctk_image(fig, width, height)
    return img


def create_savings_progress_chart(email, width=500, height=400):
    """
    Horizontal bar chart: Savings rate and goal progress.
    """
    summary = get_financial_summary(email)

    fig, ax = plt.subplots(figsize=(5, 4))

    metrics = [
        ("Savings Rate", summary['savings_rate'] / 100, '#1565C0'),
        ("Budget Used", min(summary['total_budget'] / max(summary['monthly_expenses'], 1), 1.0) 
         if summary['total_budget'] > 0 else 0, '#FF9800'),
    ]
    if summary['goal_target'] > 0:
        metrics.append(("Goal Progress", summary['goal_progress'] / 100, '#4CAF50'))

    labels = [m[0] for m in metrics]
    values = [m[1] for m in metrics]
    colors = [m[2] for m in metrics]

    bars = ax.barh(labels, values, color=colors, height=0.5)

    for bar, val in zip(bars, values):
        ax.text(bar.get_width() + 0.02, bar.get_y() + bar.get_height()/2,
                f'{val*100:.1f}%', va='center', fontsize=11, fontweight='bold')

    ax.set_xlim(0, 1.3)
    ax.set_title('Financial Progress Indicators', fontweight='bold')
    ax.set_xlabel('Percentage')
    ax.yaxis.set_tick_params(labelsize=10)

    plt.tight_layout()
    img = fig_to_ctk_image(fig, width, height)
    return img


def create_financial_overview_pie(email, width=500, height=400):
    """
    Pie chart: Total Income allocation (Savings, Expenses, Investments).
    """
    summary = get_financial_summary(email)
    total = summary['total_income']
    if total <= 0:
        return create_empty_chart("No income data available", width, height)

    expense_pct = (summary['total_expenses'] / total) * 100
    savings_pct = (summary['total_savings'] / total) * 100
    inv_pct = (summary['investment_value'] / total) * 100
    other_pct = max(0, 100 - expense_pct - savings_pct - inv_pct)

    labels = ['Expenses', 'Savings', 'Investments', 'Other']
    sizes = [expense_pct, savings_pct, inv_pct, other_pct]
    # Filter out zero values
    labels = [l for l, s in zip(labels, sizes) if s > 0.5]
    sizes = [s for s in sizes if s > 0.5]
    colors = ['#F44336', '#4CAF50', '#9C27B0', '#BDBDBD']

    fig, ax = plt.subplots(figsize=(5, 4))
    wedges, texts, autotexts = ax.pie(
        sizes, labels=None, autopct='%1.1f%%',
        colors=colors[:len(sizes)], startangle=90,
        textprops={'fontsize': 9}
    )
    ax.set_title("Total Income Distribution", fontweight='bold')
    values_display = [f"₹{summary['total_expenses']:,.0f}", f"₹{summary['total_savings']:,.0f}",
                      f"₹{summary['investment_value']:,.0f}", ""]
    legend_labels = [f"{l}: {v}" for l, v in zip(labels, values_display[:len(labels)])]
    ax.legend(wedges, legend_labels, title="Categories", loc="center left",
              bbox_to_anchor=(1, 0, 0.5, 1), fontsize=9)

    img = fig_to_ctk_image(fig, width, height)
    return img