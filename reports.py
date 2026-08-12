from database import get_db
"""
FinSight - Reports & Export Module
====================================
Report Dashboard with graphs, diagrams, and print option.
Generate financial reports in PDF and Excel formats.
"""

import sqlite3
import os
from datetime import datetime
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch, mm
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, Image
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_RIGHT
import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter
import tempfile
import subprocess
import sys
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.backends.backend_agg import FigureCanvasAgg
import io
from PIL import Image as PILImage
from analytics_engine import (
    get_financial_summary,
    calculate_health_score,
    analyze_spending_patterns,
    generate_budget_recommendations,
    get_investment_insights,
    parse_date
)

# Tkinter imports - only needed for GUI mode, not for web server
try:
    import customtkinter as ctk
    from tkinter import ttk, messagebox, filedialog
    from charts import (
        create_expense_pie_chart,
        create_income_vs_expense_bar_chart,
        create_budget_vs_actual_bar_chart,
        create_investment_pie_chart,
        create_savings_progress_chart,
        create_financial_overview_pie,
        fig_to_ctk_image
    )
    GUI_AVAILABLE = True
except ImportError:
    GUI_AVAILABLE = False


# ============================================================
# 1. DATA FETCHING
# ============================================================

def get_report_data(email, report_type="full"):
    """Fetch comprehensive data for reports."""
    conn = get_db()
    cursor = conn.cursor()

    data = {}

    # User Info
    cursor.execute("""
        SELECT name, email, phone, profession, monthly_income, currency
        FROM users WHERE email = ?
    """, (email,))
    user = cursor.fetchone()
    data["user"] = {
        "name": user[0] if user else "User",
        "email": user[1] if user else email,
        "phone": user[2] if user else "N/A",
        "profession": user[3] if user else "N/A",
        "monthly_income": user[4] if user else 0,
        "currency": user[5] if user else "INR"
    }

    # Income Data
    cursor.execute("""
        SELECT source, amount, income_date, is_recurring
        FROM income WHERE user_email = ?
        ORDER BY income_date DESC
    """, (email,))
    data["income"] = cursor.fetchall()

    cursor.execute("SELECT COALESCE(SUM(amount), 0) FROM income WHERE user_email = ?", (email,))
    data["total_income"] = cursor.fetchone()[0]

    # Expense Data
    cursor.execute("""
        SELECT category, amount, description, payment_method, expense_date
        FROM expenses WHERE user_email = ?
        ORDER BY expense_date DESC
    """, (email,))
    data["expenses"] = cursor.fetchall()

    cursor.execute("SELECT COALESCE(SUM(amount), 0) FROM expenses WHERE user_email = ?", (email,))
    data["total_expenses"] = cursor.fetchone()[0]

    # Category-wise expense summary
    cursor.execute("""
        SELECT category, SUM(amount) as total, COUNT(*) as count
        FROM expenses WHERE user_email = ?
        GROUP BY category ORDER BY total DESC
    """, (email,))
    data["expense_by_category"] = cursor.fetchall()

    # Budget Data
    cursor.execute("""
        SELECT category, budget_amount, month, year
        FROM budgets WHERE user_email = ?
        ORDER BY year DESC, month DESC
    """, (email,))
    data["budgets"] = cursor.fetchall()

    # Investment Data
    cursor.execute("""
        SELECT i.investment_type, i.investment_name, i.quantity,
               i.buy_price, i.current_price,
               (i.quantity * i.current_price) as current_value,
               ((i.current_price - i.buy_price) * i.quantity) as profit_loss
        FROM investments i
        WHERE i.user_id = (SELECT id FROM users WHERE email = ?)
        ORDER BY current_value DESC
    """, (email,))
    data["investments"] = cursor.fetchall()

    cursor.execute("""
        SELECT COALESCE(SUM(quantity * current_price), 0) FROM investments
        WHERE user_id = (SELECT id FROM users WHERE email = ?)
    """, (email,))
    data["total_investment_value"] = cursor.fetchone()[0]

    # Goal Data
    cursor.execute("""
        SELECT goal_name, target_amount, saved_amount,
               (target_amount - saved_amount) as remaining,
               CASE WHEN target_amount > 0
                    THEN ROUND((saved_amount * 100.0 / target_amount), 1)
                    ELSE 0 END as progress,
               priority, status
        FROM financial_goals
        WHERE user_id = (SELECT id FROM users WHERE email = ?)
        ORDER BY status, priority
    """, (email,))
    data["goals"] = cursor.fetchall()

    conn.close()

    data["balance"] = data["total_income"] - data["total_expenses"]
    data["report_date"] = datetime.now().strftime("%d-%m-%Y %I:%M %p")

    return data


# ============================================================
# 2. PDF REPORT GENERATION
# ============================================================

def generate_pdf_report(email, output_path=None):
    """Generate a comprehensive PDF financial report."""
    data = get_report_data(email)

    if output_path is None:
        output_path = f"FinSight_Report_{email.split('@')[0]}_{datetime.now().strftime('%Y%m%d')}.pdf"

    doc = SimpleDocTemplate(
        output_path,
        pagesize=A4,
        rightMargin=30,
        leftMargin=30,
        topMargin=30,
        bottomMargin=30
    )

    styles = getSampleStyleSheet()
    title_style = ParagraphStyle(
        'CustomTitle',
        parent=styles['Title'],
        fontSize=24,
        textColor=colors.HexColor("#1565C0"),
        spaceAfter=20,
        alignment=TA_CENTER
    )
    heading_style = ParagraphStyle(
        'CustomHeading',
        parent=styles['Heading2'],
        fontSize=16,
        textColor=colors.HexColor("#1E3A8A"),
        spaceBefore=15,
        spaceAfter=10
    )
    normal_style = ParagraphStyle(
        'CustomNormal',
        parent=styles['Normal'],
        fontSize=10,
        spaceAfter=5
    )
    small_style = ParagraphStyle(
        'Small',
        parent=styles['Normal'],
        fontSize=8,
        textColor=colors.gray
    )

    elements = []

    # Title
    elements.append(Paragraph("FinSight", title_style))
    elements.append(Paragraph("Personal Finance & Investment Report", ParagraphStyle(
        'Subtitle', parent=styles['Normal'], fontSize=14, alignment=TA_CENTER, textColor=colors.gray
    )))
    elements.append(Spacer(1, 10))

    # Report Info
    report_info = f"""
    <b>Report Date:</b> {data['report_date']}<br/>
    <b>User:</b> {data['user']['name']} ({data['user']['email']})<br/>
    <b>Currency:</b> {data['user']['currency']}
    """
    elements.append(Paragraph(report_info, normal_style))
    elements.append(Spacer(1, 15))

    # ===== FINANCIAL SUMMARY =====
    elements.append(Paragraph("📊 Financial Summary", heading_style))

    summary_data = [
        ["Metric", "Amount"],
        ["Total Income", f"₹{data['total_income']:,.2f}"],
        ["Total Expenses", f"₹{data['total_expenses']:,.2f}"],
        ["Balance", f"₹{data['balance']:,.2f}"],
        ["Investment Value", f"₹{data['total_investment_value']:,.2f}"],
    ]

    summary_table = Table(summary_data, colWidths=[250, 200])
    summary_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor("#1565C0")),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, 0), 12),
        ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
        ('BACKGROUND', (0, 1), (-1, -1), colors.HexColor("#F5F5F5")),
        ('GRID', (0, 0), (-1, -1), 1, colors.HexColor("#E0E0E0")),
        ('FONTSIZE', (0, 1), (-1, -1), 10),
    ]))
    elements.append(summary_table)
    elements.append(Spacer(1, 20))

    # ===== INCOME DETAILS =====
    if data["income"]:
        elements.append(Paragraph("💰 Income Details", heading_style))
        income_data = [["Source", "Amount", "Date", "Recurring"]]
        for src, amt, dt, rec in data["income"][:20]:
            income_data.append([src, f"₹{amt:,.2f}", dt, rec if rec else "No"])

        income_table = Table(income_data, colWidths=[120, 120, 120, 90])
        income_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor("#2E7D32")),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 10),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 8),
            ('GRID', (0, 0), (-1, -1), 1, colors.HexColor("#E0E0E0")),
            ('FONTSIZE', (0, 1), (-1, -1), 9),
        ]))
        elements.append(income_table)
        elements.append(Spacer(1, 15))

    # ===== EXPENSE DETAILS =====
    if data["expenses"]:
        elements.append(Paragraph("💸 Expense Details", heading_style))
        expense_data = [["Category", "Amount", "Description", "Payment", "Date"]]
        for cat, amt, desc, pay, dt in data["expenses"][:20]:
            expense_data.append([cat, f"₹{amt:,.2f}", desc[:25] if desc else "-", pay, dt])

        expense_table = Table(expense_data, colWidths=[90, 80, 120, 80, 80])
        expense_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor("#C62828")),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 9),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 8),
            ('GRID', (0, 0), (-1, -1), 1, colors.HexColor("#E0E0E0")),
            ('FONTSIZE', (0, 1), (-1, -1), 8),
        ]))
        elements.append(expense_table)
        elements.append(Spacer(1, 15))

    # ===== EXPENSE BY CATEGORY =====
    if data["expense_by_category"]:
        elements.append(Paragraph("📈 Spending by Category", heading_style))
        cat_data = [["Category", "Total Spent", "Transactions", "% of Total"]]
        for cat, total, count in data["expense_by_category"]:
            pct = (total / data["total_expenses"] * 100) if data["total_expenses"] > 0 else 0
            cat_data.append([cat, f"₹{total:,.2f}", str(count), f"{pct:.1f}%"])

        cat_table = Table(cat_data, colWidths=[120, 120, 100, 110])
        cat_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor("#1565C0")),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 10),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 8),
            ('GRID', (0, 0), (-1, -1), 1, colors.HexColor("#E0E0E0")),
            ('FONTSIZE', (0, 1), (-1, -1), 9),
        ]))
        elements.append(cat_table)
        elements.append(Spacer(1, 15))

    # ===== INVESTMENT PORTFOLIO =====
    if data["investments"]:
        elements.append(Paragraph("📈 Investment Portfolio", heading_style))
        inv_data = [["Type", "Name", "Qty", "Buy Price", "Current", "Value", "P/L"]]
        for inv_type, name, qty, bp, cp, val, pl in data["investments"]:
            inv_data.append([inv_type, name[:15], str(int(qty)), f"₹{bp:,.2f}",
                           f"₹{cp:,.2f}", f"₹{val:,.2f}", f"₹{pl:,.2f}"])

        inv_table = Table(inv_data, colWidths=[70, 80, 40, 65, 65, 70, 70])
        inv_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor("#6A1B9A")),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 8),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 8),
            ('GRID', (0, 0), (-1, -1), 1, colors.HexColor("#E0E0E0")),
            ('FONTSIZE', (0, 1), (-1, -1), 8),
        ]))
        elements.append(inv_table)
        elements.append(Spacer(1, 15))

    # ===== FINANCIAL GOALS =====
    if data["goals"]:
        elements.append(Paragraph("🎯 Financial Goals", heading_style))
        goal_data = [["Goal", "Target", "Saved", "Remaining", "Progress", "Priority", "Status"]]
        for gname, target, saved, remaining, progress, priority, status in data["goals"]:
            goal_data.append([gname[:15], f"₹{target:,.0f}", f"₹{saved:,.0f}",
                            f"₹{remaining:,.0f}", f"{progress}%", priority, status])

        goal_table = Table(goal_data, colWidths=[80, 65, 65, 65, 55, 55, 65])
        goal_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor("#FF7043")),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 8),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 8),
            ('GRID', (0, 0), (-1, -1), 1, colors.HexColor("#E0E0E0")),
            ('FONTSIZE', (0, 1), (-1, -1), 8),
        ]))
        elements.append(goal_table)

    # Footer
    elements.append(Spacer(1, 30))
    elements.append(Paragraph(f"Generated by FinSight - Personal Finance & Investment Intelligence Platform",
                              small_style))
    elements.append(Paragraph(f"© {datetime.now().year} FinSight. All Rights Reserved.", small_style))

    # Build PDF
    doc.build(elements)
    return output_path


# ============================================================
# 3. EXCEL REPORT GENERATION
# ============================================================

def generate_excel_report(email, output_path=None):
    """Generate a comprehensive Excel financial report."""
    data = get_report_data(email)

    if output_path is None:
        output_path = f"FinSight_Report_{email.split('@')[0]}_{datetime.now().strftime('%Y%m%d')}.xlsx"

    wb = openpyxl.Workbook()

    # Styles
    header_font = Font(name='Arial', bold=True, color='FFFFFF', size=12)
    header_fill = PatternFill(start_color='1565C0', end_color='1565C0', fill_type='solid')
    sub_header_fill = PatternFill(start_color='1E3A8A', end_color='1E3A8A', fill_type='solid')
    title_font = Font(name='Arial', bold=True, size=16, color='1565C0')
    normal_font = Font(name='Arial', size=10)
    money_format = '#,##0.00'
    thin_border = Border(
        left=Side(style='thin'),
        right=Side(style='thin'),
        top=Side(style='thin'),
        bottom=Side(style='thin')
    )
    center_align = Alignment(horizontal='center', vertical='center')

    def style_header_row(ws, row, max_col, fill=None):
        if fill is None:
            fill = header_fill
        for col in range(1, max_col + 1):
            cell = ws.cell(row=row, column=col)
            cell.font = header_font
            cell.fill = fill
            cell.alignment = center_align
            cell.border = thin_border

    def style_data_cell(ws, row, col, is_money=False):
        cell = ws.cell(row=row, column=col)
        cell.font = normal_font
        cell.border = thin_border
        cell.alignment = Alignment(horizontal='center', vertical='center')
        if is_money:
            cell.number_format = money_format

    # ===== SHEET 1: SUMMARY =====
    ws1 = wb.active
    ws1.title = "Summary"
    ws1.merge_cells('A1:D1')
    ws1['A1'] = "FinSight - Financial Report"
    ws1['A1'].font = title_font
    ws1['A1'].alignment = Alignment(horizontal='center')

    ws1['A3'] = "Report Date:"
    ws1['B3'] = data['report_date']
    ws1['A4'] = "User:"
    ws1['B4'] = f"{data['user']['name']} ({data['user']['email']})"
    ws1['A5'] = "Currency:"
    ws1['B5'] = data['user']['currency']

    # Summary Table
    ws1['A7'] = "Financial Summary"
    ws1['A7'].font = Font(name='Arial', bold=True, size=14, color='1E3A8A')

    summary_headers = ["Metric", "Amount"]
    for col, header in enumerate(summary_headers, 1):
        ws1.cell(row=8, column=col, value=header)
    style_header_row(ws1, 8, 2)

    summary_data = [
        ("Total Income", data['total_income']),
        ("Total Expenses", data['total_expenses']),
        ("Balance", data['balance']),
        ("Investment Value", data['total_investment_value']),
    ]
    for i, (metric, amount) in enumerate(summary_data, 9):
        ws1.cell(row=i, column=1, value=metric)
        ws1.cell(row=i, column=2, value=amount)
        style_data_cell(ws1, i, 1)
        style_data_cell(ws1, i, 2, is_money=True)

    ws1.column_dimensions['A'].width = 25
    ws1.column_dimensions['B'].width = 20
    ws1.column_dimensions['C'].width = 20
    ws1.column_dimensions['D'].width = 20

    # ===== SHEET 2: INCOME =====
    ws2 = wb.create_sheet("Income")
    ws2.merge_cells('A1:D1')
    ws2['A1'] = "Income Details"
    ws2['A1'].font = title_font

    income_headers = ["Source", "Amount", "Date", "Recurring"]
    for col, header in enumerate(income_headers, 1):
        ws2.cell(row=3, column=col, value=header)
    style_header_row(ws2, 3, 4, PatternFill(start_color='2E7D32', end_color='2E7D32', fill_type='solid'))

    for i, (src, amt, dt, rec) in enumerate(data["income"], 4):
        ws2.cell(row=i, column=1, value=src)
        ws2.cell(row=i, column=2, value=amt)
        ws2.cell(row=i, column=3, value=dt)
        ws2.cell(row=i, column=4, value=rec if rec else "No")
        for col in range(1, 5):
            style_data_cell(ws2, i, col, is_money=(col == 2))

    ws2.column_dimensions['A'].width = 20
    ws2.column_dimensions['B'].width = 15
    ws2.column_dimensions['C'].width = 15
    ws2.column_dimensions['D'].width = 12

    # ===== SHEET 3: EXPENSES =====
    ws3 = wb.create_sheet("Expenses")
    ws3.merge_cells('A1:E1')
    ws3['A1'] = "Expense Details"
    ws3['A1'].font = title_font

    expense_headers = ["Category", "Amount", "Description", "Payment", "Date"]
    for col, header in enumerate(expense_headers, 1):
        ws3.cell(row=3, column=col, value=header)
    style_header_row(ws3, 3, 5, PatternFill(start_color='C62828', end_color='C62828', fill_type='solid'))

    for i, (cat, amt, desc, pay, dt) in enumerate(data["expenses"], 4):
        ws3.cell(row=i, column=1, value=cat)
        ws3.cell(row=i, column=2, value=amt)
        ws3.cell(row=i, column=3, value=desc if desc else "")
        ws3.cell(row=i, column=4, value=pay)
        ws3.cell(row=i, column=5, value=dt)
        for col in range(1, 6):
            style_data_cell(ws3, i, col, is_money=(col == 2))

    ws3.column_dimensions['A'].width = 15
    ws3.column_dimensions['B'].width = 15
    ws3.column_dimensions['C'].width = 25
    ws3.column_dimensions['D'].width = 15
    ws3.column_dimensions['E'].width = 15

    # ===== SHEET 4: SPENDING BY CATEGORY =====
    ws4 = wb.create_sheet("Spending by Category")
    ws4.merge_cells('A1:D1')
    ws4['A1'] = "Spending by Category"
    ws4['A1'].font = title_font

    cat_headers = ["Category", "Total Spent", "Transactions", "% of Total"]
    for col, header in enumerate(cat_headers, 1):
        ws4.cell(row=3, column=col, value=header)
    style_header_row(ws4, 3, 4)

    for i, (cat, total, count) in enumerate(data["expense_by_category"], 4):
        pct = (total / data["total_expenses"] * 100) if data["total_expenses"] > 0 else 0
        ws4.cell(row=i, column=1, value=cat)
        ws4.cell(row=i, column=2, value=total)
        ws4.cell(row=i, column=3, value=count)
        ws4.cell(row=i, column=4, value=f"{pct:.1f}%")
        for col in range(1, 5):
            style_data_cell(ws4, i, col, is_money=(col == 2))

    ws4.column_dimensions['A'].width = 20
    ws4.column_dimensions['B'].width = 15
    ws4.column_dimensions['C'].width = 15
    ws4.column_dimensions['D'].width = 12

    # ===== SHEET 5: INVESTMENTS =====
    ws5 = wb.create_sheet("Investments")
    ws5.merge_cells('A1:G1')
    ws5['A1'] = "Investment Portfolio"
    ws5['A1'].font = title_font

    inv_headers = ["Type", "Name", "Qty", "Buy Price", "Current", "Value", "P/L"]
    for col, header in enumerate(inv_headers, 1):
        ws5.cell(row=3, column=col, value=header)
    style_header_row(ws5, 3, 7, PatternFill(start_color='6A1B9A', end_color='6A1B9A', fill_type='solid'))

    for i, (inv_type, name, qty, bp, cp, val, pl) in enumerate(data["investments"], 4):
        ws5.cell(row=i, column=1, value=inv_type)
        ws5.cell(row=i, column=2, value=name)
        ws5.cell(row=i, column=3, value=int(qty))
        ws5.cell(row=i, column=4, value=bp)
        ws5.cell(row=i, column=5, value=cp)
        ws5.cell(row=i, column=6, value=val)
        ws5.cell(row=i, column=7, value=pl)
        for col in range(1, 8):
            style_data_cell(ws5, i, col, is_money=(col >= 4))

    ws5.column_dimensions['A'].width = 15
    ws5.column_dimensions['B'].width = 20
    ws5.column_dimensions['C'].width = 8
    ws5.column_dimensions['D'].width = 12
    ws5.column_dimensions['E'].width = 12
    ws5.column_dimensions['F'].width = 12
    ws5.column_dimensions['G'].width = 12

    # ===== SHEET 6: GOALS =====
    ws6 = wb.create_sheet("Goals")
    ws6.merge_cells('A1:G1')
    ws6['A1'] = "Financial Goals"
    ws6['A1'].font = title_font

    goal_headers = ["Goal", "Target", "Saved", "Remaining", "Progress", "Priority", "Status"]
    for col, header in enumerate(goal_headers, 1):
        ws6.cell(row=3, column=col, value=header)
    style_header_row(ws6, 3, 7, PatternFill(start_color='FF7043', end_color='FF7043', fill_type='solid'))

    for i, (gname, target, saved, remaining, progress, priority, status) in enumerate(data["goals"], 4):
        ws6.cell(row=i, column=1, value=gname)
        ws6.cell(row=i, column=2, value=target)
        ws6.cell(row=i, column=3, value=saved)
        ws6.cell(row=i, column=4, value=remaining)
        ws6.cell(row=i, column=5, value=f"{progress}%")
        ws6.cell(row=i, column=6, value=priority)
        ws6.cell(row=i, column=7, value=status)
        for col in range(1, 8):
            style_data_cell(ws6, i, col, is_money=(2 <= col <= 4))

    ws6.column_dimensions['A'].width = 20
    ws6.column_dimensions['B'].width = 12
    ws6.column_dimensions['C'].width = 12
    ws6.column_dimensions['D'].width = 12
    ws6.column_dimensions['E'].width = 10
    ws6.column_dimensions['F'].width = 10
    ws6.column_dimensions['G'].width = 12

    # Save
    wb.save(output_path)
    return output_path


# ============================================================
# 4. REPORT DASHBOARD UI
# ============================================================

def open_report_dashboard(email):
    """Open the comprehensive Report Dashboard with graphs, diagrams, and print option."""
    ctk.set_appearance_mode("light")
    ctk.set_default_color_theme("blue")

    window = ctk.CTkToplevel()
    window.title("📊 Report Dashboard")
    window.geometry("1300x800")
    window.resizable(True, True)
    window.minsize(1000, 650)

    # Fetch all report data
    data = get_report_data(email)
    summary = get_financial_summary(email)

    # ============================================================
    # HEADER
    # ============================================================
    header_frame = ctk.CTkFrame(window, fg_color="#1E3A8A", corner_radius=0, height=80)
    header_frame.pack(fill="x")
    header_frame.pack_propagate(False)

    # Back button
    back_btn = ctk.CTkButton(
        header_frame, text="⬅ Back", width=90, height=35,
        font=("Arial", 12, "bold"), fg_color="#546E7A", hover_color="#37474F",
        command=window.destroy
    )
    back_btn.pack(side="left", padx=15, pady=20)

    # Title
    ctk.CTkLabel(
        header_frame,
        text="📊 Report Dashboard",
        font=("Arial", 24, "bold"),
        text_color="white"
    ).pack(side="left", padx=20, pady=20)

    # User info
    ctk.CTkLabel(
        header_frame,
        text=f"👤 {data['user']['name']}  |  {data['report_date']}",
        font=("Arial", 13),
        text_color="#90CAF9"
    ).pack(side="right", padx=20, pady=20)

    # ============================================================
    # ACTION BUTTONS
    # ============================================================
    action_frame = ctk.CTkFrame(window, fg_color="transparent")
    action_frame.pack(fill="x", padx=20, pady=10)

    def print_report():
        """Print the report by generating PDF and opening it."""
        try:
            status_label.configure(text="🖨️ Generating PDF for printing...", text_color="blue")
            window.update()
            output = generate_pdf_report(email)
            status_label.configure(text=f"✅ PDF generated! Opening for print...", text_color="green")
            os.startfile(output)
        except Exception as e:
            status_label.configure(text=f"❌ Error: {str(e)}", text_color="red")
            messagebox.showerror("Error", f"Failed to print report:\n{str(e)}")

    def export_pdf():
        """Export report as PDF."""
        try:
            file_path = filedialog.asksaveasfilename(
                defaultextension=".pdf",
                filetypes=[("PDF files", "*.pdf")],
                initialdir=os.path.expanduser("~/Desktop"),
                initialfile=f"FinSight_Report_{email.split('@')[0]}.pdf"
            )
            if file_path:
                status_label.configure(text="📄 Generating PDF...", text_color="blue")
                window.update()
                output = generate_pdf_report(email, file_path)
                status_label.configure(text=f"✅ PDF saved successfully!", text_color="green")
                messagebox.showinfo("Success", f"Report saved to:\n{output}")
                os.startfile(output)
        except Exception as e:
            status_label.configure(text=f"❌ Error: {str(e)}", text_color="red")
            messagebox.showerror("Error", f"Failed to generate PDF:\n{str(e)}")

    def export_excel():
        """Export report as Excel."""
        try:
            file_path = filedialog.asksaveasfilename(
                defaultextension=".xlsx",
                filetypes=[("Excel files", "*.xlsx")],
                initialdir=os.path.expanduser("~/Desktop"),
                initialfile=f"FinSight_Report_{email.split('@')[0]}.xlsx"
            )
            if file_path:
                status_label.configure(text="📊 Generating Excel...", text_color="blue")
                window.update()
                output = generate_excel_report(email, file_path)
                status_label.configure(text=f"✅ Excel saved successfully!", text_color="green")
                messagebox.showinfo("Success", f"Report saved to:\n{output}")
                os.startfile(output)
        except Exception as e:
            status_label.configure(text=f"❌ Error: {str(e)}", text_color="red")
            messagebox.showerror("Error", f"Failed to generate Excel:\n{str(e)}")

    # Print button
    print_btn = ctk.CTkButton(
        action_frame, text="🖨️ Print Report", width=150, height=40,
        font=("Arial", 13, "bold"), fg_color="#D32F2F", hover_color="#B71C1C",
        command=print_report
    )
    print_btn.pack(side="left", padx=5)

    # Export PDF button
    pdf_btn = ctk.CTkButton(
        action_frame, text="📄 Export PDF", width=150, height=40,
        font=("Arial", 13, "bold"), fg_color="#1565C0", hover_color="#0D47A1",
        command=export_pdf
    )
    pdf_btn.pack(side="left", padx=5)

    # Export Excel button
    excel_btn = ctk.CTkButton(
        action_frame, text="📊 Export Excel", width=150, height=40,
        font=("Arial", 13, "bold"), fg_color="#2E7D32", hover_color="#1B5E20",
        command=export_excel
    )
    excel_btn.pack(side="left", padx=5)

    # Status label
    status_label = ctk.CTkLabel(action_frame, text="", font=("Arial", 12))
    status_label.pack(side="left", padx=15)

    # ============================================================
    # TAB VIEW
    # ============================================================
    tab_view = ctk.CTkTabview(window, width=1250, height=600)
    tab_view.pack(padx=20, pady=10, fill="both", expand=True)

    # ============================================================
    # TAB 1: FINANCIAL SUMMARY
    # ============================================================
    summary_tab = tab_view.add("📊 Financial Summary")

    # Scrollable frame
    summary_canvas = ctk.CTkCanvas(summary_tab, highlightthickness=0, bd=0)
    summary_scrollbar = ctk.CTkScrollbar(summary_tab, orientation="vertical", width=8, command=summary_canvas.yview)
    summary_scrollable = ctk.CTkFrame(summary_canvas, fg_color="transparent")

    def on_summary_configure(event):
        summary_canvas.configure(scrollregion=summary_canvas.bbox("all"))
        summary_canvas.itemconfig(summary_window, width=summary_canvas.winfo_width())

    summary_scrollable.bind("<Configure>", on_summary_configure)
    summary_window = summary_canvas.create_window((0, 0), window=summary_scrollable, anchor="nw")
    summary_canvas.configure(yscrollcommand=summary_scrollbar.set)
    summary_canvas.pack(side="left", fill="both", expand=True)
    summary_scrollbar.pack(side="right", fill="y")

    def on_summary_canvas_configure(event):
        summary_canvas.itemconfig(summary_window, width=event.width)

    summary_canvas.bind("<Configure>", on_summary_canvas_configure)

    # Summary metric cards
    metrics_frame = ctk.CTkFrame(summary_scrollable, fg_color="transparent")
    metrics_frame.pack(fill="x", padx=20, pady=10)

    metric_cards = [
        ("💰 Total Income", f"₹{summary['total_income']:,.2f}", "#2E7D32", "#E8F5E9"),
        ("💸 Total Expenses", f"₹{summary['total_expenses']:,.2f}", "#C62828", "#FDECEA"),
        ("📈 Balance", f"₹{summary['balance']:,.2f}", "#1565C0", "#E3F2FD"),
        ("💵 Total Budget", f"₹{summary['total_budget']:,.2f}", "#EF6C00", "#FFF3E0"),
        ("📊 Investments", f"₹{summary['investment_value']:,.2f}", "#6A1B9A", "#F3E5F5"),
    ]

    for label, value, text_color, bg_color in metric_cards:
        card = ctk.CTkFrame(metrics_frame, width=220, height=90, corner_radius=12, fg_color=bg_color)
        card.pack(side="left", padx=6)
        card.pack_propagate(False)
        ctk.CTkLabel(card, text=label, font=("Arial", 11, "bold"), text_color=text_color).pack(pady=(10, 2))
        ctk.CTkLabel(card, text=value, font=("Arial", 14, "bold")).pack()

    # Charts row 1
    charts_row1 = ctk.CTkFrame(summary_scrollable, fg_color="transparent")
    charts_row1.pack(fill="both", expand=True, padx=20, pady=10)

    # Income vs Expense bar chart
    left_chart = ctk.CTkFrame(charts_row1, fg_color="white", corner_radius=10)
    left_chart.pack(side="left", fill="both", expand=True, padx=5)

    ctk.CTkLabel(left_chart, text="Income vs Expenses (6 Months)", font=("Arial", 14, "bold")).pack(pady=5)

    try:
        chart1 = create_income_vs_expense_bar_chart(email, width=500, height=300)
        chart_label1 = ctk.CTkLabel(left_chart, image=chart1, text="")
        chart_label1.image = chart1
        chart_label1.pack(pady=10)
    except Exception as e:
        ctk.CTkLabel(left_chart, text=f"Chart unavailable: {str(e)}", font=("Arial", 11), text_color="gray").pack(pady=20)

    # Financial overview pie chart
    right_chart = ctk.CTkFrame(charts_row1, fg_color="white", corner_radius=10)
    right_chart.pack(side="right", fill="both", expand=True, padx=5)

    ctk.CTkLabel(right_chart, text="Income Distribution", font=("Arial", 14, "bold")).pack(pady=5)

    try:
        chart2 = create_financial_overview_pie(email, width=500, height=300)
        chart_label2 = ctk.CTkLabel(right_chart, image=chart2, text="")
        chart_label2.image = chart2
        chart_label2.pack(pady=10)
    except Exception as e:
        ctk.CTkLabel(right_chart, text=f"Chart unavailable: {str(e)}", font=("Arial", 11), text_color="gray").pack(pady=20)

    # Charts row 2
    charts_row2 = ctk.CTkFrame(summary_scrollable, fg_color="transparent")
    charts_row2.pack(fill="both", expand=True, padx=20, pady=10)

    # Savings progress chart
    left_chart2 = ctk.CTkFrame(charts_row2, fg_color="white", corner_radius=10)
    left_chart2.pack(side="left", fill="both", expand=True, padx=5)

    ctk.CTkLabel(left_chart2, text="Financial Progress", font=("Arial", 14, "bold")).pack(pady=5)

    try:
        chart3 = create_savings_progress_chart(email, width=500, height=300)
        chart_label3 = ctk.CTkLabel(left_chart2, image=chart3, text="")
        chart_label3.image = chart3
        chart_label3.pack(pady=10)
    except Exception as e:
        ctk.CTkLabel(left_chart2, text=f"Chart unavailable: {str(e)}", font=("Arial", 11), text_color="gray").pack(pady=20)

    # Monthly details
    right_chart2 = ctk.CTkFrame(charts_row2, fg_color="white", corner_radius=10)
    right_chart2.pack(side="right", fill="both", expand=True, padx=5)

    ctk.CTkLabel(right_chart2, text="This Month Details", font=("Arial", 14, "bold")).pack(pady=5)

    monthly_metrics = [
        ("Monthly Income", f"₹{summary['monthly_income']:,.2f}"),
        ("Monthly Expenses", f"₹{summary['monthly_expenses']:,.2f}"),
        ("Monthly Savings", f"₹{summary['monthly_savings']:,.2f}"),
        ("Savings Rate", f"{summary['savings_rate']}%"),
        ("Budget Remaining", f"₹{summary['budget_remaining']:,.2f}"),
    ]

    for label, value in monthly_metrics:
        row = ctk.CTkFrame(right_chart2, fg_color="#F5F5F5", corner_radius=8)
        row.pack(fill="x", padx=15, pady=3)
        ctk.CTkLabel(row, text=label, font=("Arial", 12, "bold")).pack(side="left", padx=15, pady=6)
        ctk.CTkLabel(row, text=value, font=("Arial", 12)).pack(side="right", padx=15)

    # ============================================================
    # TAB 2: INCOME
    # ============================================================
    income_tab = tab_view.add("💰 Income")

    income_canvas = ctk.CTkCanvas(income_tab, highlightthickness=0, bd=0)
    income_scrollbar = ctk.CTkScrollbar(income_tab, orientation="vertical", width=8, command=income_canvas.yview)
    income_scrollable = ctk.CTkFrame(income_canvas, fg_color="transparent")

    def on_income_configure(event):
        income_canvas.configure(scrollregion=income_canvas.bbox("all"))
        income_canvas.itemconfig(income_window, width=income_canvas.winfo_width())

    income_scrollable.bind("<Configure>", on_income_configure)
    income_window = income_canvas.create_window((0, 0), window=income_scrollable, anchor="nw")
    income_canvas.configure(yscrollcommand=income_scrollbar.set)
    income_canvas.pack(side="left", fill="both", expand=True)
    income_scrollbar.pack(side="right", fill="y")

    def on_income_canvas_configure(event):
        income_canvas.itemconfig(income_window, width=event.width)

    income_canvas.bind("<Configure>", on_income_canvas_configure)

    # Income summary
    income_summary = ctk.CTkFrame(income_scrollable, fg_color="#E8F5E9", corner_radius=12)
    income_summary.pack(fill="x", padx=20, pady=10)

    ctk.CTkLabel(income_summary, text=f"💰 Total Income: ₹{data['total_income']:,.2f}",
                 font=("Arial", 18, "bold"), text_color="#2E7D32").pack(pady=15)

    # Income table
    income_table_frame = ctk.CTkFrame(income_scrollable, fg_color="white", corner_radius=10)
    income_table_frame.pack(fill="both", expand=True, padx=20, pady=10)

    ctk.CTkLabel(income_table_frame, text="Income Details", font=("Arial", 16, "bold")).pack(pady=10)

    columns = ("Source", "Amount", "Date", "Recurring")
    income_tree = ttk.Treeview(income_table_frame, columns=columns, show="headings", height=10)

    for col in columns:
        income_tree.heading(col, text=col)
        income_tree.column(col, width=150, anchor="center")

    for src, amt, dt, rec in data["income"]:
        income_tree.insert("", "end", values=(src, f"₹{amt:,.2f}", dt, rec if rec else "No"))

    income_tree.pack(fill="both", expand=True, padx=15, pady=10)

    # ============================================================
    # TAB 3: EXPENSES
    # ============================================================
    expense_tab = tab_view.add("💸 Expenses")

    expense_canvas = ctk.CTkCanvas(expense_tab, highlightthickness=0, bd=0)
    expense_scrollbar = ctk.CTkScrollbar(expense_tab, orientation="vertical", width=8, command=expense_canvas.yview)
    expense_scrollable = ctk.CTkFrame(expense_canvas, fg_color="transparent")

    def on_expense_configure(event):
        expense_canvas.configure(scrollregion=expense_canvas.bbox("all"))
        expense_canvas.itemconfig(expense_window, width=expense_canvas.winfo_width())

    expense_scrollable.bind("<Configure>", on_expense_configure)
    expense_window = expense_canvas.create_window((0, 0), window=expense_scrollable, anchor="nw")
    expense_canvas.configure(yscrollcommand=expense_scrollbar.set)
    expense_canvas.pack(side="left", fill="both", expand=True)
    expense_scrollbar.pack(side="right", fill="y")

    def on_expense_canvas_configure(event):
        expense_canvas.itemconfig(expense_window, width=event.width)

    expense_canvas.bind("<Configure>", on_expense_canvas_configure)

    # Expense summary
    expense_summary = ctk.CTkFrame(expense_scrollable, fg_color="#FDECEA", corner_radius=12)
    expense_summary.pack(fill="x", padx=20, pady=10)

    ctk.CTkLabel(expense_summary, text=f"💸 Total Expenses: ₹{data['total_expenses']:,.2f}",
                 font=("Arial", 18, "bold"), text_color="#C62828").pack(pady=15)

    # Expense pie chart
    expense_chart_frame = ctk.CTkFrame(expense_scrollable, fg_color="white", corner_radius=10)
    expense_chart_frame.pack(fill="both", expand=True, padx=20, pady=10)

    ctk.CTkLabel(expense_chart_frame, text="Expense Distribution by Category", font=("Arial", 16, "bold")).pack(pady=10)

    try:
        expense_chart = create_expense_pie_chart(email, width=600, height=350)
        expense_chart_label = ctk.CTkLabel(expense_chart_frame, image=expense_chart, text="")
        expense_chart_label.image = expense_chart
        expense_chart_label.pack(pady=10)
    except Exception as e:
        ctk.CTkLabel(expense_chart_frame, text=f"Chart unavailable: {str(e)}", font=("Arial", 11), text_color="gray").pack(pady=20)

    # Expense table
    expense_table_frame = ctk.CTkFrame(expense_scrollable, fg_color="white", corner_radius=10)
    expense_table_frame.pack(fill="both", expand=True, padx=20, pady=10)

    ctk.CTkLabel(expense_table_frame, text="Expense Details", font=("Arial", 16, "bold")).pack(pady=10)

    exp_columns = ("Category", "Amount", "Description", "Payment", "Date")
    expense_tree = ttk.Treeview(expense_table_frame, columns=exp_columns, show="headings", height=10)

    for col in exp_columns:
        expense_tree.heading(col, text=col)
        expense_tree.column(col, width=130, anchor="center")

    for cat, amt, desc, pay, dt in data["expenses"]:
        expense_tree.insert("", "end", values=(cat, f"₹{amt:,.2f}", desc[:30] if desc else "-", pay, dt))

    expense_tree.pack(fill="both", expand=True, padx=15, pady=10)

    # ============================================================
    # TAB 4: BUDGET
    # ============================================================
    budget_tab = tab_view.add("📋 Budget")

    budget_canvas = ctk.CTkCanvas(budget_tab, highlightthickness=0, bd=0)
    budget_scrollbar = ctk.CTkScrollbar(budget_tab, orientation="vertical", width=8, command=budget_canvas.yview)
    budget_scrollable = ctk.CTkFrame(budget_canvas, fg_color="transparent")

    def on_budget_configure(event):
        budget_canvas.configure(scrollregion=budget_canvas.bbox("all"))
        budget_canvas.itemconfig(budget_window, width=budget_canvas.winfo_width())

    budget_scrollable.bind("<Configure>", on_budget_configure)
    budget_window = budget_canvas.create_window((0, 0), window=budget_scrollable, anchor="nw")
    budget_canvas.configure(yscrollcommand=budget_scrollbar.set)
    budget_canvas.pack(side="left", fill="both", expand=True)
    budget_scrollbar.pack(side="right", fill="y")

    def on_budget_canvas_configure(event):
        budget_canvas.itemconfig(budget_window, width=event.width)

    budget_canvas.bind("<Configure>", on_budget_canvas_configure)

    # Budget summary
    budget_summary = ctk.CTkFrame(budget_scrollable, fg_color="#FFF3E0", corner_radius=12)
    budget_summary.pack(fill="x", padx=20, pady=10)

    ctk.CTkLabel(budget_summary, text=f"📋 Total Budget: ₹{summary['total_budget']:,.2f} | Remaining: ₹{summary['budget_remaining']:,.2f}",
                 font=("Arial", 18, "bold"), text_color="#EF6C00").pack(pady=15)

    # Budget vs Actual chart
    budget_chart_frame = ctk.CTkFrame(budget_scrollable, fg_color="white", corner_radius=10)
    budget_chart_frame.pack(fill="both", expand=True, padx=20, pady=10)

    ctk.CTkLabel(budget_chart_frame, text="Budget vs Actual Spending", font=("Arial", 16, "bold")).pack(pady=10)

    try:
        budget_chart = create_budget_vs_actual_bar_chart(email, width=600, height=350)
        budget_chart_label = ctk.CTkLabel(budget_chart_frame, image=budget_chart, text="")
        budget_chart_label.image = budget_chart
        budget_chart_label.pack(pady=10)
    except Exception as e:
        ctk.CTkLabel(budget_chart_frame, text=f"Chart unavailable: {str(e)}", font=("Arial", 11), text_color="gray").pack(pady=20)

    # Budget table
    budget_table_frame = ctk.CTkFrame(budget_scrollable, fg_color="white", corner_radius=10)
    budget_table_frame.pack(fill="both", expand=True, padx=20, pady=10)

    ctk.CTkLabel(budget_table_frame, text="Budget Details", font=("Arial", 16, "bold")).pack(pady=10)

    bud_columns = ("Category", "Budget Amount", "Month", "Year")
    budget_tree = ttk.Treeview(budget_table_frame, columns=bud_columns, show="headings", height=8)

    for col in bud_columns:
        budget_tree.heading(col, text=col)
        budget_tree.column(col, width=150, anchor="center")

    for cat, amt, month, year in data["budgets"]:
        budget_tree.insert("", "end", values=(cat, f"₹{amt:,.2f}", month, year))

    budget_tree.pack(fill="both", expand=True, padx=15, pady=10)

    # ============================================================
    # TAB 5: INVESTMENTS
    # ============================================================
    invest_tab = tab_view.add("📈 Investments")

    invest_canvas = ctk.CTkCanvas(invest_tab, highlightthickness=0, bd=0)
    invest_scrollbar = ctk.CTkScrollbar(invest_tab, orientation="vertical", width=8, command=invest_canvas.yview)
    invest_scrollable = ctk.CTkFrame(invest_canvas, fg_color="transparent")

    def on_invest_configure(event):
        invest_canvas.configure(scrollregion=invest_canvas.bbox("all"))
        invest_canvas.itemconfig(invest_window, width=invest_canvas.winfo_width())

    invest_scrollable.bind("<Configure>", on_invest_configure)
    invest_window = invest_canvas.create_window((0, 0), window=invest_scrollable, anchor="nw")
    invest_canvas.configure(yscrollcommand=invest_scrollbar.set)
    invest_canvas.pack(side="left", fill="both", expand=True)
    invest_scrollbar.pack(side="right", fill="y")

    def on_invest_canvas_configure(event):
        invest_canvas.itemconfig(invest_window, width=event.width)

    invest_canvas.bind("<Configure>", on_invest_canvas_configure)

    # Investment summary
    invest_summary = ctk.CTkFrame(invest_scrollable, fg_color="#F3E5F5", corner_radius=12)
    invest_summary.pack(fill="x", padx=20, pady=10)

    ctk.CTkLabel(invest_summary, text=f"📈 Total Investment Value: ₹{data['total_investment_value']:,.2f}",
                 font=("Arial", 18, "bold"), text_color="#6A1B9A").pack(pady=15)

    # Investment pie chart
    invest_chart_frame = ctk.CTkFrame(invest_scrollable, fg_color="white", corner_radius=10)
    invest_chart_frame.pack(fill="both", expand=True, padx=20, pady=10)

    ctk.CTkLabel(invest_chart_frame, text="Portfolio Allocation", font=("Arial", 16, "bold")).pack(pady=10)

    try:
        invest_chart = create_investment_pie_chart(email, width=600, height=350)
        invest_chart_label = ctk.CTkLabel(invest_chart_frame, image=invest_chart, text="")
        invest_chart_label.image = invest_chart
        invest_chart_label.pack(pady=10)
    except Exception as e:
        ctk.CTkLabel(invest_chart_frame, text=f"Chart unavailable: {str(e)}", font=("Arial", 11), text_color="gray").pack(pady=20)

    # Investment table
    invest_table_frame = ctk.CTkFrame(invest_scrollable, fg_color="white", corner_radius=10)
    invest_table_frame.pack(fill="both", expand=True, padx=20, pady=10)

    ctk.CTkLabel(invest_table_frame, text="Investment Portfolio", font=("Arial", 16, "bold")).pack(pady=10)

    inv_columns = ("Type", "Name", "Qty", "Buy Price", "Current", "Value", "P/L")
    invest_tree = ttk.Treeview(invest_table_frame, columns=inv_columns, show="headings", height=8)

    for col in inv_columns:
        invest_tree.heading(col, text=col)
        invest_tree.column(col, width=100, anchor="center")

    for inv_type, name, qty, bp, cp, val, pl in data["investments"]:
        invest_tree.insert("", "end", values=(inv_type, name[:20], int(qty),
                                              f"₹{bp:,.2f}", f"₹{cp:,.2f}",
                                              f"₹{val:,.2f}", f"₹{pl:,.2f}"))

    invest_tree.pack(fill="both", expand=True, padx=15, pady=10)

    # ============================================================
    # TAB 6: GOALS
    # ============================================================
    goal_tab = tab_view.add("🎯 Goals")

    goal_canvas = ctk.CTkCanvas(goal_tab, highlightthickness=0, bd=0)
    goal_scrollbar = ctk.CTkScrollbar(goal_tab, orientation="vertical", width=8, command=goal_canvas.yview)
    goal_scrollable = ctk.CTkFrame(goal_canvas, fg_color="transparent")

    def on_goal_configure(event):
        goal_canvas.configure(scrollregion=goal_canvas.bbox("all"))
        goal_canvas.itemconfig(goal_window, width=goal_canvas.winfo_width())

    goal_scrollable.bind("<Configure>", on_goal_configure)
    goal_window = goal_canvas.create_window((0, 0), window=goal_scrollable, anchor="nw")
    goal_canvas.configure(yscrollcommand=goal_scrollbar.set)
    goal_canvas.pack(side="left", fill="both", expand=True)
    goal_scrollbar.pack(side="right", fill="y")

    def on_goal_canvas_configure(event):
        goal_canvas.itemconfig(goal_window, width=event.width)

    goal_canvas.bind("<Configure>", on_goal_canvas_configure)

    # Goal summary
    goal_summary = ctk.CTkFrame(goal_scrollable, fg_color="#FFF3E0", corner_radius=12)
    goal_summary.pack(fill="x", padx=20, pady=10)

    if summary['goal_target'] > 0:
        goal_text = f"🎯 Goal Progress: ₹{summary['goal_saved']:,.2f} of ₹{summary['goal_target']:,.2f} ({summary['goal_progress']}%)"
    else:
        goal_text = "🎯 No financial goals set yet"
    ctk.CTkLabel(goal_summary, text=goal_text, font=("Arial", 18, "bold"), text_color="#E65100").pack(pady=15)

    # Goal table
    goal_table_frame = ctk.CTkFrame(goal_scrollable, fg_color="white", corner_radius=10)
    goal_table_frame.pack(fill="both", expand=True, padx=20, pady=10)

    ctk.CTkLabel(goal_table_frame, text="Financial Goals", font=("Arial", 16, "bold")).pack(pady=10)

    goal_columns = ("Goal", "Target", "Saved", "Remaining", "Progress", "Priority", "Status")
    goal_tree = ttk.Treeview(goal_table_frame, columns=goal_columns, show="headings", height=8)

    for col in goal_columns:
        goal_tree.heading(col, text=col)
        goal_tree.column(col, width=110, anchor="center")

    for gname, target, saved, remaining, progress, priority, status in data["goals"]:
        goal_tree.insert("", "end", values=(gname[:25], f"₹{target:,.0f}", f"₹{saved:,.0f}",
                                            f"₹{remaining:,.0f}", f"{progress}%", priority, status))

    goal_tree.pack(fill="both", expand=True, padx=15, pady=10)

    # ============================================================
    # TAB 7: HEALTH SCORE
    # ============================================================
    health_tab = tab_view.add("🏥 Health Score")

    health_canvas = ctk.CTkCanvas(health_tab, highlightthickness=0, bd=0)
    health_scrollbar = ctk.CTkScrollbar(health_tab, orientation="vertical", width=8, command=health_canvas.yview)
    health_scrollable = ctk.CTkFrame(health_canvas, fg_color="transparent")

    def on_health_configure(event):
        health_canvas.configure(scrollregion=health_canvas.bbox("all"))
        health_canvas.itemconfig(health_window, width=health_canvas.winfo_width())

    health_scrollable.bind("<Configure>", on_health_configure)
    health_window = health_canvas.create_window((0, 0), window=health_scrollable, anchor="nw")
    health_canvas.configure(yscrollcommand=health_scrollbar.set)
    health_canvas.pack(side="left", fill="both", expand=True)
    health_scrollbar.pack(side="right", fill="y")

    def on_health_canvas_configure(event):
        health_canvas.itemconfig(health_window, width=event.width)

    health_canvas.bind("<Configure>", on_health_canvas_configure)

    try:
        health = calculate_health_score(email)

        # Score display
        score_frame = ctk.CTkFrame(health_scrollable, fg_color="transparent")
        score_frame.pack(pady=20)

        score_colors = {
            "green": "#2E7D32",
            "blue": "#1565C0",
            "orange": "#E65100",
            "red": "#C62828",
            "gray": "gray"
        }
        score_color = score_colors.get(health['color'], "#1565C0")

        score_display = ctk.CTkFrame(score_frame, width=180, height=180, corner_radius=90, fg_color=score_color)
        score_display.pack_propagate(False)
        score_display.pack()

        ctk.CTkLabel(score_display, text=str(health['score']), font=("Arial", 44, "bold"),
                     text_color="white").pack(expand=True)
        ctk.CTkLabel(score_display, text=f"/ {health['max_score']}", font=("Arial", 14),
                     text_color="white").pack()

        ctk.CTkLabel(score_frame, text=f"Rating: {health['rating']}", font=("Arial", 20, "bold"),
                     text_color=score_color).pack(pady=10)

        # Factor breakdown
        factors_frame = ctk.CTkFrame(health_scrollable, fg_color="transparent")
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
        details_frame = ctk.CTkFrame(health_scrollable, fg_color="transparent")
        details_frame.pack(fill="x", padx=40, pady=10)

        ctk.CTkLabel(details_frame, text="Details", font=("Arial", 14, "bold")).pack(anchor="w")
        for detail in health['details']:
            ctk.CTkLabel(details_frame, text=f"• {detail}", font=("Arial", 11),
                         anchor="w", wraplength=800).pack(anchor="w", padx=20, pady=2)
    except Exception as e:
        ctk.CTkLabel(health_scrollable, text=f"Health score unavailable: {str(e)}",
                     font=("Arial", 14), text_color="gray").pack(pady=30)

    # ============================================================
    # TAB 8: PROJECT SUMMARY (Read-Only)
    # ============================================================
    project_tab = tab_view.add("📋 Project Summary")

    project_canvas = ctk.CTkCanvas(project_tab, highlightthickness=0, bd=0)
    project_scrollbar = ctk.CTkScrollbar(project_tab, orientation="vertical", width=8, command=project_canvas.yview)
    project_scrollable = ctk.CTkFrame(project_canvas, fg_color="transparent")

    def on_project_configure(event):
        project_canvas.configure(scrollregion=project_canvas.bbox("all"))
        project_canvas.itemconfig(project_window, width=project_canvas.winfo_width())

    project_scrollable.bind("<Configure>", on_project_configure)
    project_window = project_canvas.create_window((0, 0), window=project_scrollable, anchor="nw")
    project_canvas.configure(yscrollcommand=project_scrollbar.set)
    project_canvas.pack(side="left", fill="both", expand=True)
    project_scrollbar.pack(side="right", fill="y")

    def on_project_canvas_configure(event):
        project_canvas.itemconfig(project_window, width=event.width)

    project_canvas.bind("<Configure>", on_project_canvas_configure)

    # Read-only project summary text
    project_text = ctk.CTkTextbox(project_scrollable, width=1100, height=500, font=("Arial", 12), wrap="word")
    project_text.pack(padx=20, pady=20, fill="both", expand=True)

    project_summary_content = f"""
📌 FinSight - Project Summary
========================================

📊 Project Overview
----------------------------------------
FinSight is a Python-based Personal Finance & Investment Intelligence Platform
with a Tkinter/CustomTkinter GUI and SQLite database. It helps users track
income, expenses, budgets, investments, and financial goals, with AI-powered
insights and smart notifications.

Version: 2.0

🗂️ Architecture - Module Breakdown
----------------------------------------
Entry & Auth Layer:
• app.py - Main launcher with Login/Register buttons
• login.py - Login with role selection (User/Admin)
• register.py - Registration with email validation
• forget_password.py - Email-based OTP generation
• verify_otp.py - OTP verification with 3-minute expiry
• reset_password.py - New password setup after OTP

Core Finance Modules:
• dashboard.py - Main hub with sidebar, feature cards, stat cards
• income.py - Add income with source, amount, date, recurring
• expense.py - Full CRUD with categories and receipt upload
• budget.py - Add/update/delete budgets per category
• investment.py - Track stocks, MF, ETF, bonds, gold, crypto
• financial_goal.py - Set goals with target, saved, priority
• profile.py - Editable user profile
• alert_settings.py - Toggle alert types and thresholds
• manage_users.py - Admin user management

Analytics & Intelligence Layer:
• database.py - SQLite schema creation
• analytics_engine.py - Health score, spending analysis, recommendations
• ai_insights.py - ML powered insights and predictions
• notification_system.py - Notification CRUD and alert checks
• charts.py - Matplotlib charts for visualization
• analytics_dashboard.py - 6-tab analytics UI
• reports.py - PDF/Excel export and Report Dashboard

🗄️ Database Schema (users.db)
----------------------------------------
• users - name, email, password, role, phone, profession, income
• income - user_email, source, amount, date, is_recurring
• expenses - user_email, amount, category, description, payment
• budgets - user_email, category, budget_amount, month, year
• investments - user_id, type, name, quantity, buy/current price
• financial_goals - user_id, goal_name, target, saved, priority
• notifications - user_email, title, message, type, is_read
• alert_settings - user_email, alert preferences
• health_scores - user_email, score, calculated_date, details

🔐 Security Measures
----------------------------------------
✅ bcrypt password hashing
✅ Parameterized SQL queries
✅ Strong password policy
✅ OTP with 3-minute expiry
✅ Role-based access control

📊 Financial Health Score Factors
----------------------------------------
• Savings Rate (30 points)
• Budget Adherence (20 points)
• Investment Diversity (20 points)
• Goal Progress (15 points)
• Income Stability (15 points)

🚀 How It Runs
----------------------------------------
python app.py          → Launcher
python login.py        → Direct login
python dashboard.py <name> <last_login> <email> <role>  → Dashboard

Dependencies: customtkinter, bcrypt, reportlab, openpyxl, pandas,
Pillow, matplotlib, scikit-learn, numpy

© {datetime.now().year} FinSight. All Rights Reserved.
    """

    project_text.insert("1.0", project_summary_content)
    project_text.configure(state="disabled")  # Read-only

    # ============================================================
    # FOOTER
    # ============================================================
    footer = ctk.CTkLabel(window, text="© 2026 FinSight | Report Dashboard | All data is read-only",
                          font=("Arial", 11), text_color="gray50")
    footer.pack(side="bottom", pady=5)

    window.mainloop()


# ============================================================
# 5. BACKWARD COMPATIBILITY - Report Generator
# ============================================================

def open_report_generator(email):
    """Open the report dashboard (backward compatibility wrapper)."""
    open_report_dashboard(email)


if __name__ == "__main__":
    print("FinSight Reports Module Test")
    print("=" * 40)
    print("Module loaded successfully!")
    print("Functions available:")
    print("  - open_report_dashboard(email)")
    print("  - open_report_generator(email)")
    print("  - generate_pdf_report(email, output_path)")
    print("  - generate_excel_report(email, output_path)")
    print("  - get_report_data(email)")