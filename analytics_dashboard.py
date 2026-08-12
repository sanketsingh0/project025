"""
FinSight - Analytics & Intelligence Dashboard
==============================================
Visual analytics dashboard showing spending patterns,
health score, budget recommendations, and investment insights.
"""

import customtkinter as ctk
from tkinter import ttk, messagebox
import sqlite3
import subprocess
import sys
from datetime import datetime
from analytics_engine import (
    run_full_analysis,
    calculate_health_score,
    analyze_spending_patterns,
    generate_budget_recommendations,
    get_investment_insights,
    get_financial_summary
)
from charts import (
    create_expense_pie_chart,
    create_income_vs_expense_bar_chart,
    create_budget_vs_actual_bar_chart,
    create_investment_pie_chart,
    create_savings_progress_chart,
    create_financial_overview_pie
)
from ai_insights import (
    analyze_spending_patterns_ai,
    generate_ai_budget_recommendations,
    predict_future_expenses,
    detect_financial_anomalies,
    get_ai_financial_insights
)

user_email = ""
if len(sys.argv) > 1:
    user_email = sys.argv[1]

if not user_email:
    messagebox.showerror("Error", "No logged-in user found.")
    sys.exit()

ctk.set_appearance_mode("light")
ctk.set_default_color_theme("blue")

app = ctk.CTk()
app.title("📈 FinSight Analytics Dashboard")
app.geometry("1200x750")
app.resizable(True, True)
app.minsize(900, 600)

# Back button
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

# Heading
heading = ctk.CTkLabel(app, text="📈 Analytics & Intelligence", font=("Arial", 28, "bold"), text_color="#1565C0")
heading.pack(pady=(10, 10))

# Tab View
tab_view = ctk.CTkTabview(app, width=1100, height=600)
tab_view.pack(padx=20, pady=10, fill="both", expand=True)

# ============================================================
# TAB 1: FINANCIAL HEALTH SCORE
# ============================================================
health_tab = tab_view.add("🏥 Health Score")

# Create scrollable frame
health_canvas = ctk.CTkCanvas(health_tab, highlightthickness=0, bd=0)
health_scrollbar = ctk.CTkScrollbar(health_tab, orientation="vertical", width=8, command=health_canvas.yview)
health_scrollable_frame = ctk.CTkFrame(health_canvas, fg_color="transparent")

def on_health_frame_configure(event):
    health_canvas.configure(scrollregion=health_canvas.bbox("all"))
    health_canvas.itemconfig(health_canvas_window, width=health_canvas.winfo_width())

health_scrollable_frame.bind("<Configure>", on_health_frame_configure)
health_canvas_window = health_canvas.create_window((0, 0), window=health_scrollable_frame, anchor="nw")
health_canvas.configure(yscrollcommand=health_scrollbar.set)
health_canvas.pack(side="left", fill="both", expand=True)
health_scrollbar.pack(side="right", fill="y")

def on_health_canvas_configure(event):
    health_canvas.itemconfig(health_canvas_window, width=event.width)

health_canvas.bind("<Configure>", on_health_canvas_configure)

def load_health_score():
    for widget in health_scrollable_frame.winfo_children():
        widget.destroy()
    
    health = calculate_health_score(user_email)
    
    # Score circle
    score_frame = ctk.CTkFrame(health_scrollable_frame, fg_color="transparent")
    score_frame.pack(pady=20)
    
    score_color = health['color']
    score_display = ctk.CTkFrame(score_frame, width=200, height=200, corner_radius=100,
                                 fg_color=score_color, border_width=0)
    score_display.pack_propagate(False)
    score_display.pack()
    
    ctk.CTkLabel(score_display, text=str(health['score']), font=("Arial", 48, "bold"),
                 text_color="white").pack(expand=True)
    ctk.CTkLabel(score_display, text=f"/ {health['max_score']}", font=("Arial", 16),
                 text_color="white").pack()
    
    ctk.CTkLabel(score_frame, text=f"Rating: {health['rating']}", font=("Arial", 20, "bold"),
                 text_color=score_color).pack(pady=10)
    
    # Factor breakdown
    factors_frame = ctk.CTkFrame(health_scrollable_frame, fg_color="transparent")
    factors_frame.pack(fill="x", padx=40, pady=10)
    
    ctk.CTkLabel(factors_frame, text="Score Breakdown", font=("Arial", 16, "bold")).pack(anchor="w")
    
    for factor_name, factor_data in health['factors'].items():
        factor_card = ctk.CTkFrame(factors_frame, fg_color="#F5F5F5", corner_radius=8)
        factor_card.pack(fill="x", pady=4, padx=10)
        
        name_label = factor_name.replace("_", " ").title()
        ctk.CTkLabel(factor_card, text=name_label, font=("Arial", 12, "bold")).pack(side="left", padx=15, pady=8)
        ctk.CTkLabel(factor_card, text=f"{factor_data['score']}/{factor_data['max']}",
                     font=("Arial", 12)).pack(side="right", padx=15)
        ctk.CTkLabel(factor_card, text=f"({factor_data['value']})",
                     font=("Arial", 11), text_color="gray").pack(side="right", padx=5)
    
    # Details
    details_frame = ctk.CTkFrame(health_scrollable_frame, fg_color="transparent")
    details_frame.pack(fill="x", padx=40, pady=10)
    
    ctk.CTkLabel(details_frame, text="Details", font=("Arial", 14, "bold")).pack(anchor="w")
    for detail in health['details']:
        ctk.CTkLabel(details_frame, text=f"• {detail}", font=("Arial", 11),
                     anchor="w", wraplength=800).pack(anchor="w", padx=20, pady=2)

load_health_score()

# ============================================================
# TAB 2: EXPENSES ANALYSIS
# ============================================================
spending_tab = tab_view.add("💳 Expenses Analysis")

# Create scrollable frame
spending_canvas = ctk.CTkCanvas(spending_tab, highlightthickness=0, bd=0)
spending_scrollbar = ctk.CTkScrollbar(spending_tab, orientation="vertical", width=8, command=spending_canvas.yview)
spending_scrollable_frame = ctk.CTkFrame(spending_canvas, fg_color="transparent")

def on_spending_frame_configure(event):
    spending_canvas.configure(scrollregion=spending_canvas.bbox("all"))
    spending_canvas.itemconfig(spending_canvas_window, width=spending_canvas.winfo_width())

spending_scrollable_frame.bind("<Configure>", on_spending_frame_configure)
spending_canvas_window = spending_canvas.create_window((0, 0), window=spending_scrollable_frame, anchor="nw")
spending_canvas.configure(yscrollcommand=spending_scrollbar.set)
spending_canvas.pack(side="left", fill="both", expand=True)
spending_scrollbar.pack(side="right", fill="y")

def on_spending_canvas_configure(event):
    spending_canvas.itemconfig(spending_canvas_window, width=event.width)

spending_canvas.bind("<Configure>", on_spending_canvas_configure)

def load_spending_analysis():
    for widget in spending_scrollable_frame.winfo_children():
        widget.destroy()
    
    analysis = analyze_spending_patterns(user_email)
    
    # Summary cards
    summary_frame = ctk.CTkFrame(spending_scrollable_frame, fg_color="transparent")
    summary_frame.pack(fill="x", padx=20, pady=10)
    
    metrics = [
        ("Total Expenses", f"₹{analysis['total_spending']:,.2f}", "#C62828"),
        ("Avg Monthly", f"₹{analysis['avg_monthly_spending']:,.2f}", "#E65100"),
        ("Total Income", f"₹{analysis['total_income']:,.2f}", "#2E7D32"),
        ("Months Analyzed", str(analysis['months_analyzed']), "#1565C0"),
    ]
    
    for label, value, color in metrics:
        card = ctk.CTkFrame(summary_frame, width=220, height=70, corner_radius=10, fg_color="#F5F5F5")
        card.pack(side="left", padx=8)
        card.pack_propagate(False)
        ctk.CTkLabel(card, text=label, font=("Arial", 11, "bold"), text_color=color).pack(pady=(8, 2))
        ctk.CTkLabel(card, text=value, font=("Arial", 14, "bold")).pack()
    
    # Charts section
    charts_frame = ctk.CTkFrame(spending_scrollable_frame, fg_color="transparent")
    charts_frame.pack(fill="both", expand=True, padx=20, pady=10)
    
    # Expense pie chart
    left_chart_frame = ctk.CTkFrame(charts_frame, fg_color="white", corner_radius=10)
    left_chart_frame.pack(side="left", fill="both", expand=True, padx=5)
    
    ctk.CTkLabel(left_chart_frame, text="Expense Distribution", font=("Arial", 14, "bold")).pack(pady=5)
    
    try:
        expense_chart = create_expense_pie_chart(user_email, width=400, height=300)
        chart_label = ctk.CTkLabel(left_chart_frame, image=expense_chart, text="")
        chart_label.image = expense_chart  # Keep reference
        chart_label.pack(pady=10)
    except Exception as e:
        ctk.CTkLabel(left_chart_frame, text=f"Chart unavailable: {str(e)}", 
                     font=("Arial", 11), text_color="gray").pack(pady=20)
    
    # Income vs Expense bar chart
    right_chart_frame = ctk.CTkFrame(charts_frame, fg_color="white", corner_radius=10)
    right_chart_frame.pack(side="right", fill="both", expand=True, padx=5)
    
    ctk.CTkLabel(right_chart_frame, text="Income vs Expenses (6 Months)", font=("Arial", 14, "bold")).pack(pady=5)
    
    try:
        bar_chart = create_income_vs_expense_bar_chart(user_email, width=400, height=300)
        chart_label2 = ctk.CTkLabel(right_chart_frame, image=bar_chart, text="")
        chart_label2.image = bar_chart  # Keep reference
        chart_label2.pack(pady=10)
    except Exception as e:
        ctk.CTkLabel(right_chart_frame, text=f"Chart unavailable: {str(e)}", 
                     font=("Arial", 11), text_color="gray").pack(pady=20)
    
    # Category breakdown table
    cat_frame = ctk.CTkFrame(spending_scrollable_frame, fg_color="transparent")
    cat_frame.pack(fill="x", padx=20, pady=10)
    
    ctk.CTkLabel(cat_frame, text="Expenses by Category", font=("Arial", 16, "bold")).pack(anchor="w", pady=5)
    
    columns = ("Category", "Total Spent", "Transactions", "% of Total")
    cat_tree = ttk.Treeview(cat_frame, columns=columns, show="headings", height=6)
    
    for col in columns:
        cat_tree.heading(col, text=col)
    
    cat_tree.column("Category", width=200, anchor="center")
    cat_tree.column("Total Spent", width=150, anchor="center")
    cat_tree.column("Transactions", width=120, anchor="center")
    cat_tree.column("% of Total", width=120, anchor="center")
    
    for cat, total, count in analysis['category_breakdown']:
        pct = (total / analysis['total_spending'] * 100) if analysis['total_spending'] > 0 else 0
        cat_tree.insert("", "end", values=(cat, f"₹{total:,.2f}", count, f"{pct:.1f}%"))
    
    cat_tree.pack(fill="x", padx=10, pady=5)
    
    # Insights
    if analysis['insights']:
        insight_frame = ctk.CTkFrame(spending_scrollable_frame, fg_color="transparent")
        insight_frame.pack(fill="x", padx=20, pady=10)
        
        ctk.CTkLabel(insight_frame, text="Insights", font=("Arial", 14, "bold")).pack(anchor="w")
        for insight in analysis['insights']:
            color = "#E65100" if insight['severity'] == "warning" else "#1565C0"
            ctk.CTkLabel(insight_frame, text=f"• {insight['message']}",
                         font=("Arial", 11), text_color=color, wraplength=800).pack(anchor="w", padx=20, pady=2)

load_spending_analysis()

# ============================================================
# TAB 3: BUDGET RECOMMENDATIONS
# ============================================================
budget_tab = tab_view.add("💡 Budget Recommendations")

# Create scrollable frame
budget_canvas = ctk.CTkCanvas(budget_tab, highlightthickness=0, bd=0)
budget_scrollbar = ctk.CTkScrollbar(budget_tab, orientation="vertical", width=8, command=budget_canvas.yview)
budget_scrollable_frame = ctk.CTkFrame(budget_canvas, fg_color="transparent")

def on_budget_frame_configure(event):
    budget_canvas.configure(scrollregion=budget_canvas.bbox("all"))
    budget_canvas.itemconfig(budget_canvas_window, width=budget_canvas.winfo_width())

budget_scrollable_frame.bind("<Configure>", on_budget_frame_configure)
budget_canvas_window = budget_canvas.create_window((0, 0), window=budget_scrollable_frame, anchor="nw")
budget_canvas.configure(yscrollcommand=budget_scrollbar.set)
budget_canvas.pack(side="left", fill="both", expand=True)
budget_scrollbar.pack(side="right", fill="y")

def on_budget_canvas_configure(event):
    budget_canvas.itemconfig(budget_canvas_window, width=event.width)

budget_canvas.bind("<Configure>", on_budget_canvas_configure)

def load_budget_recs():
    for widget in budget_scrollable_frame.winfo_children():
        widget.destroy()
    
    recs = generate_budget_recommendations(user_email)
    
    # Income info
    ctk.CTkLabel(budget_scrollable_frame, text=f"Monthly Income: ₹{recs['monthly_income']:,.2f}",
                 font=("Arial", 16, "bold"), text_color="#2E7D32").pack(pady=10)
    
    # Budget vs Actual chart
    chart_frame = ctk.CTkFrame(budget_scrollable_frame, fg_color="white", corner_radius=10)
    chart_frame.pack(fill="both", expand=True, padx=30, pady=10)
    
    ctk.CTkLabel(chart_frame, text="Budget vs Actual Spending", font=("Arial", 14, "bold")).pack(pady=5)
    
    try:
        budget_chart = create_budget_vs_actual_bar_chart(user_email, width=600, height=350)
        chart_label = ctk.CTkLabel(chart_frame, image=budget_chart, text="")
        chart_label.image = budget_chart  # Keep reference
        chart_label.pack(pady=10)
    except Exception as e:
        ctk.CTkLabel(chart_frame, text=f"Chart unavailable: {str(e)}", 
                     font=("Arial", 11), text_color="gray").pack(pady=20)
    
    # 50/30/20 Rule visualization
    rule_frame = ctk.CTkFrame(budget_scrollable_frame, fg_color="transparent")
    rule_frame.pack(fill="x", padx=30, pady=10)
    
    ctk.CTkLabel(rule_frame, text="50/30/20 Budget Rule Recommendation",
                 font=("Arial", 16, "bold")).pack(anchor="w")
    
    for rec in recs['recommendations']:
        card = ctk.CTkFrame(rule_frame, fg_color="#F5F5F5", corner_radius=10)
        card.pack(fill="x", pady=5, padx=10)
        
        header_frame = ctk.CTkFrame(card, fg_color="transparent")
        header_frame.pack(fill="x", padx=15, pady=(8, 2))
        
        ctk.CTkLabel(header_frame, text=rec['bucket'], font=("Arial", 13, "bold")).pack(side="left")
        ctk.CTkLabel(header_frame, text=f"Recommended: {rec['recommended_percentage']}%",
                     font=("Arial", 11), text_color="gray").pack(side="right")
        
        detail_frame = ctk.CTkFrame(card, fg_color="transparent")
        detail_frame.pack(fill="x", padx=15, pady=(0, 8))
        
        ctk.CTkLabel(detail_frame, text=f"Recommended: ₹{rec['recommended_amount']:,.2f}",
                     font=("Arial", 11)).pack(side="left", padx=10)
        ctk.CTkLabel(detail_frame, text=f"Current: ₹{rec['current_amount']:,.2f} ({rec['current_percentage']}%)",
                     font=("Arial", 11)).pack(side="left", padx=10)
    
    # Savings tips
    if recs['savings_tips']:
        tips_frame = ctk.CTkFrame(budget_scrollable_frame, fg_color="transparent")
        tips_frame.pack(fill="x", padx=30, pady=10)
        
        ctk.CTkLabel(tips_frame, text="💡 Savings Tips", font=("Arial", 16, "bold")).pack(anchor="w")
        for tip in recs['savings_tips']:
            tip_card = ctk.CTkFrame(tips_frame, fg_color="#FFF3E0", corner_radius=8)
            tip_card.pack(fill="x", pady=4, padx=10)
            ctk.CTkLabel(tip_card, text=f"• {tip['tip']}", font=("Arial", 11),
                         wraplength=800).pack(anchor="w", padx=15, pady=8)

load_budget_recs()

# ============================================================
# TAB 4: INVESTMENT INSIGHTS
# ============================================================
invest_tab = tab_view.add("📈 Investment Insights")

# Create scrollable frame
invest_canvas = ctk.CTkCanvas(invest_tab, highlightthickness=0, bd=0)
invest_scrollbar = ctk.CTkScrollbar(invest_tab, orientation="vertical", width=8, command=invest_canvas.yview)
invest_scrollable_frame = ctk.CTkFrame(invest_canvas, fg_color="transparent")

def on_invest_frame_configure(event):
    invest_canvas.configure(scrollregion=invest_canvas.bbox("all"))
    invest_canvas.itemconfig(invest_canvas_window, width=invest_canvas.winfo_width())

invest_scrollable_frame.bind("<Configure>", on_invest_frame_configure)
invest_canvas_window = invest_canvas.create_window((0, 0), window=invest_scrollable_frame, anchor="nw")
invest_canvas.configure(yscrollcommand=invest_scrollbar.set)
invest_canvas.pack(side="left", fill="both", expand=True)
invest_scrollbar.pack(side="right", fill="y")

def on_invest_canvas_configure(event):
    invest_canvas.itemconfig(invest_canvas_window, width=event.width)

invest_canvas.bind("<Configure>", on_invest_canvas_configure)

def load_investment_insights():
    for widget in invest_scrollable_frame.winfo_children():
        widget.destroy()
    
    insights = get_investment_insights(user_email)
    
    if insights['total_invested'] == 0:
        ctk.CTkLabel(invest_scrollable_frame, text="No investments found. Start investing to see insights!",
                     font=("Arial", 16), text_color="gray").pack(expand=True)
        return
    
    # Summary cards
    summary_frame = ctk.CTkFrame(invest_scrollable_frame, fg_color="transparent")
    summary_frame.pack(fill="x", padx=20, pady=10)
    
    metrics = [
        ("Total Invested", f"₹{insights['total_invested']:,.2f}", "#1565C0"),
        ("Current Value", f"₹{insights['current_value']:,.2f}", "#2E7D32"),
        ("Profit/Loss", f"₹{insights['profit_loss']:,.2f}", "#2E7D32" if insights['profit_loss'] >= 0 else "#C62828"),
        ("ROI", f"{insights['roi']:.2f}%", "#2E7D32" if insights['roi'] >= 0 else "#C62828"),
    ]
    
    for label, value, color in metrics:
        card = ctk.CTkFrame(summary_frame, width=220, height=70, corner_radius=10, fg_color="#F5F5F5")
        card.pack(side="left", padx=8)
        card.pack_propagate(False)
        ctk.CTkLabel(card, text=label, font=("Arial", 11, "bold"), text_color=color).pack(pady=(8, 2))
        ctk.CTkLabel(card, text=value, font=("Arial", 14, "bold")).pack()
    
    # Investment pie chart
    chart_frame = ctk.CTkFrame(invest_scrollable_frame, fg_color="white", corner_radius=10)
    chart_frame.pack(fill="both", expand=True, padx=20, pady=10)
    
    ctk.CTkLabel(chart_frame, text="Portfolio Allocation", font=("Arial", 14, "bold")).pack(pady=5)
    
    try:
        invest_chart = create_investment_pie_chart(user_email, width=500, height=300)
        chart_label = ctk.CTkLabel(chart_frame, image=invest_chart, text="")
        chart_label.image = invest_chart  # Keep reference
        chart_label.pack(pady=10)
    except Exception as e:
        ctk.CTkLabel(chart_frame, text=f"Chart unavailable: {str(e)}", 
                     font=("Arial", 11), text_color="gray").pack(pady=20)
    
    # Type breakdown
    type_frame = ctk.CTkFrame(invest_scrollable_frame, fg_color="transparent")
    type_frame.pack(fill="x", padx=20, pady=10)
    
    ctk.CTkLabel(type_frame, text="Asset Allocation", font=("Arial", 16, "bold")).pack(anchor="w")
    
    for inv_type, data in insights['type_breakdown'].items():
        pct = (data['invested'] / insights['total_invested'] * 100) if insights['total_invested'] > 0 else 0
        pl = data['current'] - data['invested']
        
        card = ctk.CTkFrame(type_frame, fg_color="#F5F5F5", corner_radius=8)
        card.pack(fill="x", pady=3, padx=10)
        
        ctk.CTkLabel(card, text=f"{inv_type}: {pct:.1f}%", font=("Arial", 12, "bold")).pack(side="left", padx=15, pady=5)
        ctk.CTkLabel(card, text=f"Invested: ₹{data['invested']:,.2f}", font=("Arial", 11)).pack(side="left", padx=10)
        ctk.CTkLabel(card, text=f"Current: ₹{data['current']:,.2f}", font=("Arial", 11)).pack(side="left", padx=10)
        ctk.CTkLabel(card, text=f"P/L: ₹{pl:+,.2f}", font=("Arial", 11),
                     text_color="#2E7D32" if pl >= 0 else "#C62828").pack(side="left", padx=10)
    
    # Insights
    if insights['insights']:
        insight_frame = ctk.CTkFrame(invest_scrollable_frame, fg_color="transparent")
        insight_frame.pack(fill="x", padx=20, pady=10)
        
        ctk.CTkLabel(insight_frame, text="Portfolio Insights", font=("Arial", 14, "bold")).pack(anchor="w")
        for insight in insights['insights']:
            ctk.CTkLabel(insight_frame, text=f"• {insight['message']}",
                         font=("Arial", 11), wraplength=800).pack(anchor="w", padx=20, pady=2)

load_investment_insights()

# ============================================================
# TAB 5: FINANCIAL SUMMARY
# ============================================================
summary_tab = tab_view.add("📊 Financial Summary")

# Create scrollable frame for summary tab only
summary_canvas = ctk.CTkCanvas(summary_tab, highlightthickness=0, bd=0)
summary_scrollbar = ctk.CTkScrollbar(summary_tab, orientation="vertical", width=8, command=summary_canvas.yview)
summary_scrollable_frame = ctk.CTkFrame(summary_canvas, fg_color="transparent")

def on_summary_frame_configure(event):
    summary_canvas.configure(scrollregion=summary_canvas.bbox("all"))
    # Update the canvas window width to match the canvas width
    summary_canvas.itemconfig(summary_canvas_window, width=summary_canvas.winfo_width())

summary_scrollable_frame.bind("<Configure>", on_summary_frame_configure)
summary_canvas_window = summary_canvas.create_window((0, 0), window=summary_scrollable_frame, anchor="nw")
summary_canvas.configure(yscrollcommand=summary_scrollbar.set)
summary_canvas.pack(side="left", fill="both", expand=True)
summary_scrollbar.pack(side="right", fill="y")

# Update canvas width when tab is resized
def on_summary_canvas_configure(event):
    summary_canvas.itemconfig(summary_canvas_window, width=event.width)

summary_canvas.bind("<Configure>", on_summary_canvas_configure)

def load_summary():
    for widget in summary_scrollable_frame.winfo_children():
        widget.destroy()
    
    summary = get_financial_summary(user_email)
    
    # Main metrics
    main_frame = ctk.CTkFrame(summary_scrollable_frame, fg_color="transparent")
    main_frame.pack(fill="x", padx=20, pady=15)
    
    metrics = [
        ("Total Income", f"₹{summary['total_income']:,.2f}", "#2E7D32", "💰"),
        ("Total Expenses", f"₹{summary['total_expenses']:,.2f}", "#C62828", "💸"),
        ("Savings", f"₹{summary['total_savings']:,.2f}", "#1565C0", "📈"),
        ("Investment Value", f"₹{summary['investment_value']:,.2f}", "#6A1B9A", "📊"),
    ]
    
    for label, value, color, icon in metrics:
        card = ctk.CTkFrame(main_frame, width=240, height=90, corner_radius=12, fg_color="#F5F5F5")
        card.pack(side="left", padx=8)
        card.pack_propagate(False)
        ctk.CTkLabel(card, text=f"{icon} {label}", font=("Arial", 12, "bold"), text_color=color).pack(pady=(10, 2))
        ctk.CTkLabel(card, text=value, font=("Arial", 16, "bold")).pack()
    
    # Charts section
    charts_frame = ctk.CTkFrame(summary_scrollable_frame, fg_color="transparent")
    charts_frame.pack(fill="both", expand=True, padx=20, pady=10)
    
    # Financial overview pie chart
    left_chart_frame = ctk.CTkFrame(charts_frame, fg_color="white", corner_radius=10)
    left_chart_frame.pack(side="left", fill="both", expand=True, padx=5)
    
    ctk.CTkLabel(left_chart_frame, text="Income Distribution", font=("Arial", 14, "bold")).pack(pady=5)
    
    try:
        overview_chart = create_financial_overview_pie(user_email, width=400, height=300)
        chart_label = ctk.CTkLabel(left_chart_frame, image=overview_chart, text="")
        chart_label.image = overview_chart  # Keep reference
        chart_label.pack(pady=10)
    except Exception as e:
        ctk.CTkLabel(left_chart_frame, text=f"Chart unavailable: {str(e)}", 
                     font=("Arial", 11), text_color="gray").pack(pady=20)
    
    # Savings progress chart
    right_chart_frame = ctk.CTkFrame(charts_frame, fg_color="white", corner_radius=10)
    right_chart_frame.pack(side="right", fill="both", expand=True, padx=5)
    
    ctk.CTkLabel(right_chart_frame, text="Financial Progress", font=("Arial", 14, "bold")).pack(pady=5)
    
    try:
        savings_chart = create_savings_progress_chart(user_email, width=400, height=300)
        chart_label2 = ctk.CTkLabel(right_chart_frame, image=savings_chart, text="")
        chart_label2.image = savings_chart  # Keep reference
        chart_label2.pack(pady=10)
    except Exception as e:
        ctk.CTkLabel(right_chart_frame, text=f"Chart unavailable: {str(e)}", 
                     font=("Arial", 11), text_color="gray").pack(pady=20)
    
    # Monthly breakdown
    monthly_frame = ctk.CTkFrame(summary_scrollable_frame, fg_color="transparent")
    monthly_frame.pack(fill="x", padx=20, pady=10)
    
    ctk.CTkLabel(monthly_frame, text="This Month", font=("Arial", 16, "bold")).pack(anchor="w")
    
    monthly_metrics = [
        ("Monthly Income", f"₹{summary['monthly_income']:,.2f}"),
        ("Monthly Expenses", f"₹{summary['monthly_expenses']:,.2f}"),
        ("Monthly Savings", f"₹{summary['monthly_savings']:,.2f}"),
        ("Savings Rate", f"{summary['savings_rate']}%"),
        ("Budget Remaining", f"₹{summary['budget_remaining']:,.2f}"),
    ]
    
    for label, value in monthly_metrics:
        card = ctk.CTkFrame(monthly_frame, fg_color="#F5F5F5", corner_radius=8)
        card.pack(fill="x", pady=3, padx=10)
        ctk.CTkLabel(card, text=label, font=("Arial", 12, "bold")).pack(side="left", padx=15, pady=6)
        ctk.CTkLabel(card, text=value, font=("Arial", 12)).pack(side="right", padx=15)
    
    # Goal progress
    if summary['goal_target'] > 0:
        goal_frame = ctk.CTkFrame(summary_scrollable_frame, fg_color="transparent")
        goal_frame.pack(fill="x", padx=20, pady=10)
        
        ctk.CTkLabel(goal_frame, text="Goal Progress", font=("Arial", 14, "bold")).pack(anchor="w")
        ctk.CTkLabel(goal_frame, text=f"Saved: ₹{summary['goal_saved']:,.2f} of ₹{summary['goal_target']:,.2f} ({summary['goal_progress']}%)",
                     font=("Arial", 12)).pack(anchor="w", padx=20)

load_summary()

# ============================================================
# TAB 6: AI INSIGHTS
# ============================================================
ai_tab = tab_view.add("🤖 AI Insights")

# Create scrollable frame
ai_canvas = ctk.CTkCanvas(ai_tab, highlightthickness=0, bd=0)
ai_scrollbar = ctk.CTkScrollbar(ai_tab, orientation="vertical", width=8, command=ai_canvas.yview)
ai_scrollable_frame = ctk.CTkFrame(ai_canvas, fg_color="transparent")

def on_ai_frame_configure(event):
    ai_canvas.configure(scrollregion=ai_canvas.bbox("all"))
    ai_canvas.itemconfig(ai_canvas_window, width=ai_canvas.winfo_width())

ai_scrollable_frame.bind("<Configure>", on_ai_frame_configure)
ai_canvas_window = ai_canvas.create_window((0, 0), window=ai_scrollable_frame, anchor="nw")
ai_canvas.configure(yscrollcommand=ai_scrollbar.set)
ai_canvas.pack(side="left", fill="both", expand=True)
ai_scrollbar.pack(side="right", fill="y")

def on_ai_canvas_configure(event):
    ai_canvas.itemconfig(ai_canvas_window, width=event.width)

ai_canvas.bind("<Configure>", on_ai_canvas_configure)

def load_ai_insights():
    for widget in ai_scrollable_frame.winfo_children():
        widget.destroy()
    
    # Get AI insights
    ai_data = get_ai_financial_insights(user_email)
    
    # Header
    header_frame = ctk.CTkFrame(ai_scrollable_frame, fg_color="transparent")
    header_frame.pack(fill="x", padx=20, pady=15)
    
    ctk.CTkLabel(header_frame, text="🤖 AI-Powered Financial Insights", 
                 font=("Arial", 20, "bold"), text_color="#1565C0").pack(side="left")
    
    # Overall Assessment
    assessment = ai_data.get('overall_assessment', {})
    status = assessment.get('status', 'unknown')
    message = assessment.get('message', 'No assessment available')
    
    status_colors = {
        'healthy': '#2E7D32',
        'moderate': '#E65100',
        'needs_attention': '#C62828'
    }
    
    assessment_frame = ctk.CTkFrame(ai_scrollable_frame, fg_color=status_colors.get(status, '#1565C0'), 
                                    corner_radius=10)
    assessment_frame.pack(fill="x", padx=20, pady=10)
    
    ctk.CTkLabel(assessment_frame, text=f"Status: {status.replace('_', ' ').title()}", 
                 font=("Arial", 16, "bold"), text_color="white").pack(pady=(10, 5))
    ctk.CTkLabel(assessment_frame, text=message, font=("Arial", 12), 
                 text_color="white", wraplength=800).pack(pady=(0, 10))
    
    # Priority Actions
    if assessment.get('priority_actions'):
        actions_frame = ctk.CTkFrame(ai_scrollable_frame, fg_color="transparent")
        actions_frame.pack(fill="x", padx=20, pady=10)
        
        ctk.CTkLabel(actions_frame, text="Priority Actions", font=("Arial", 14, "bold")).pack(anchor="w")
        for action in assessment['priority_actions'][:3]:
            action_card = ctk.CTkFrame(actions_frame, fg_color="#FFF3E0", corner_radius=8)
            action_card.pack(fill="x", pady=3, padx=10)
            ctk.CTkLabel(action_card, text=f"• {action}", font=("Arial", 11), 
                         wraplength=800).pack(anchor="w", padx=15, pady=8)
    
    # Spending Patterns
    patterns = ai_data.get('spending_patterns', {})
    if patterns.get('patterns'):
        pattern_frame = ctk.CTkFrame(ai_scrollable_frame, fg_color="transparent")
        pattern_frame.pack(fill="x", padx=20, pady=10)
        
        ctk.CTkLabel(pattern_frame, text="Spending Patterns Detected", 
                     font=("Arial", 16, "bold")).pack(anchor="w")
        
        for pattern in patterns['patterns'][:5]:
            severity = pattern.get('severity', 'info')
            color = '#C62828' if severity == 'warning' else '#2E7D32' if severity == 'positive' else '#1565C0'
            
            pattern_card = ctk.CTkFrame(pattern_frame, fg_color="#F5F5F5", corner_radius=8)
            pattern_card.pack(fill="x", pady=3, padx=10)
            
            ctk.CTkLabel(pattern_card, text=pattern['message'], font=("Arial", 11),
                        text_color=color, wraplength=800).pack(anchor="w", padx=15, pady=8)
    
    # AI Budget Recommendations
    budget_recs = ai_data.get('budget_recommendations', {})
    if budget_recs.get('recommendations'):
        budget_frame = ctk.CTkFrame(ai_scrollable_frame, fg_color="transparent")
        budget_frame.pack(fill="x", padx=20, pady=10)
        
        ctk.CTkLabel(budget_frame, text="AI Budget Recommendations", 
                     font=("Arial", 16, "bold")).pack(anchor="w")
        
        for rec in budget_recs['recommendations']:
            rec_card = ctk.CTkFrame(budget_frame, fg_color="#E3F2FD", corner_radius=8)
            rec_card.pack(fill="x", pady=3, padx=10)
            
            header = ctk.CTkFrame(rec_card, fg_color="transparent")
            header.pack(fill="x", padx=15, pady=(8, 2))
            ctk.CTkLabel(header, text=rec['bucket'], font=("Arial", 12, "bold")).pack(side="left")
            ctk.CTkLabel(header, text=f"{rec['current_percentage']:.1f}% used", 
                        font=("Arial", 10), text_color="gray").pack(side="right")
            
            ctk.CTkLabel(rec_card, text=rec['ai_insight'], font=("Arial", 10), 
                        wraplength=800).pack(anchor="w", padx=15, pady=(0, 8))
    
    # Expense Predictions
    predictions = ai_data.get('expense_predictions', {})
    if predictions.get('predictions'):
        pred_frame = ctk.CTkFrame(ai_scrollable_frame, fg_color="transparent")
        pred_frame.pack(fill="x", padx=20, pady=10)
        
        ctk.CTkLabel(pred_frame, text="Expense Predictions (Next 3 Months)", 
                     font=("Arial", 16, "bold")).pack(anchor="w")
        
        pred_cards_frame = ctk.CTkFrame(pred_frame, fg_color="transparent")
        pred_cards_frame.pack(fill="x", pady=5)
        
        for pred in predictions['predictions']:
            pred_card = ctk.CTkFrame(pred_cards_frame, width=200, height=80, 
                                    corner_radius=10, fg_color="#F5F5F5")
            pred_card.pack(side="left", padx=10, pady=5)
            pred_card.pack_propagate(False)
            
            ctk.CTkLabel(pred_card, text=pred['month'], font=("Arial", 11, "bold")).pack(pady=(8, 2))
            ctk.CTkLabel(pred_card, text=f"₹{pred['predicted_expense']:,.0f}", 
                        font=("Arial", 12)).pack()
            ctk.CTkLabel(pred_card, text=f"Confidence: {pred['confidence']}", 
                        font=("Arial", 9), text_color="gray").pack(pady=(0, 8))
    
    # Anomalies
    anomalies = ai_data.get('anomalies', {})
    if anomalies.get('anomalies'):
        anomaly_frame = ctk.CTkFrame(ai_scrollable_frame, fg_color="transparent")
        anomaly_frame.pack(fill="x", padx=20, pady=10)
        
        ctk.CTkLabel(anomaly_frame, text="Financial Alerts", 
                     font=("Arial", 16, "bold")).pack(anchor="w")
        
        for anomaly in anomalies['anomalies'][:5]:
            severity = anomaly.get('severity', 'warning')
            color = '#C62828' if severity == 'high' else '#E65100'
            
            anomaly_card = ctk.CTkFrame(anomaly_frame, fg_color="#FFEBEE" if severity == 'high' else "#FFF3E0", 
                                       corner_radius=8)
            anomaly_card.pack(fill="x", pady=3, padx=10)
            
            ctk.CTkLabel(anomaly_card, text=anomaly['message'], font=("Arial", 11),
                        text_color=color, wraplength=800).pack(anchor="w", padx=15, pady=8)
            ctk.CTkLabel(anomaly_card, text=f"💡 {anomaly['recommendation']}", font=("Arial", 10),
                        text_color="gray", wraplength=800).pack(anchor="w", padx=15, pady=(0, 8))

load_ai_insights()

# Refresh button
def refresh_all():
    load_health_score()
    load_spending_analysis()
    load_budget_recs()
    load_investment_insights()
    load_summary()
    load_ai_insights()
    messagebox.showinfo("Success", "All analytics refreshed!")

refresh_btn = ctk.CTkButton(app, text="🔄 Refresh All Analytics", width=250, height=40,
                            font=("Arial", 14, "bold"), fg_color="#1976D2", hover_color="#0D47A1",
                            command=refresh_all)
refresh_btn.pack(pady=10)

app.mainloop()
