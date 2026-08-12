from database import get_db
"""
FinSight - Analytics & Intelligence Engine
===========================================
Spending pattern analysis, financial health score,
personalized budget recommendations, and investment insights.
"""

import sqlite3
from datetime import datetime, timedelta
import json


def get_user_id(cursor, email):
    cursor.execute("SELECT id FROM users WHERE email=?", (email,))
    row = cursor.fetchone()
    return row[0] if row else None


def get_user_email_from_id(cursor, user_id):
    cursor.execute("SELECT email FROM users WHERE id=?", (user_id,))
    row = cursor.fetchone()
    return row[0] if row else None


# ============================================================
# 1. SPENDING PATTERN ANALYSIS
# ============================================================

def analyze_spending_patterns(email, months=3):
    """
    Analyze user's spending patterns over the last N months.
    Returns category-wise breakdown, trends, and insights.
    """
    conn = get_db()
    cursor = conn.cursor()

    # Get date range
    end_date = datetime.now()
    start_date = end_date - timedelta(days=30 * months)
    start_str = start_date.strftime("%Y-%m-%d")

    # Fetch ALL expenses and filter by parsed date in Python (handles mixed date formats)
    cursor.execute("""
        SELECT category, amount, expense_date
        FROM expenses
        WHERE user_email = ?
    """, (email,))
    all_expense_rows = cursor.fetchall()

    # Filter expenses within date range using parse_date (handles DD/MM/YYYY and YYYY-MM-DD)
    filtered_expenses = []
    for cat, amt, exp_date in all_expense_rows:
        d = parse_date(exp_date)
        if d and d >= start_date:
            filtered_expenses.append((cat, amt, exp_date))

    # Calculate category breakdown from filtered expenses
    category_totals = {}
    for cat, amt, _ in filtered_expenses:
        if cat not in category_totals:
            category_totals[cat] = {"total": 0, "count": 0}
        category_totals[cat]["total"] += amt
        category_totals[cat]["count"] += 1

    category_data = sorted(
        [(cat, info["total"], info["count"]) for cat, info in category_totals.items()],
        key=lambda x: x[1],
        reverse=True
    )

    # Calculate monthly spending trend
    monthly_spend = {}
    for cat, amt, exp_date in filtered_expenses:
        d = parse_date(exp_date)
        if d:
            month_key = d.strftime("%Y-%m")
            if month_key not in monthly_spend:
                monthly_spend[month_key] = 0
            monthly_spend[month_key] += amt

    monthly_trend = sorted(monthly_spend.items(), key=lambda x: x[0])

    # Total spending in date range
    total_spending = sum(amt for _, amt, _ in filtered_expenses)

    # Average monthly spending
    avg_monthly = total_spending / months if months > 0 else 0

    # Get income for comparison - parse dates in Python too
    cursor.execute("""
        SELECT amount, income_date FROM income
        WHERE user_email = ?
    """, (email,))
    all_income_rows = cursor.fetchall()

    total_income = sum(amt for amt, inc_date in all_income_rows 
                       if (d := parse_date(inc_date)) and d >= start_date)
    avg_monthly_income = total_income / months if months > 0 else 0

    conn.close()

    # Generate insights
    insights = []
    if category_data:
        top_category = category_data[0]
        insights.append({
            "type": "top_spending",
            "message": f"Your highest spending category is '{top_category[0]}' at ₹{top_category[1]:,.2f}",
            "severity": "info"
        })

    if avg_monthly_income > 0 and avg_monthly > avg_monthly_income * 0.7:
        insights.append({
            "type": "high_spending",
            "message": f"⚠️ Your average monthly spending (₹{avg_monthly:,.2f}) is over 70% of your income (₹{avg_monthly_income:,.2f})",
            "severity": "warning"
        })

    return {
        "category_breakdown": category_data,
        "monthly_trend": monthly_trend,
        "total_spending": total_spending,
        "avg_monthly_spending": avg_monthly,
        "total_income": total_income,
        "avg_monthly_income": avg_monthly_income,
        "insights": insights,
        "months_analyzed": months
    }


# ============================================================
# 2. FINANCIAL HEALTH SCORE

def parse_date(date_str):
    """Parse a date string that could be in YYYY-MM-DD or DD/MM/YYYY format."""
    if not date_str:
        return None
    try:
        # Try YYYY-MM-DD format first
        if len(date_str) >= 10 and date_str[4] == '-':
            return datetime.strptime(date_str[:10], "%Y-%m-%d")
        else:
            return datetime.strptime(date_str[:10], "%d/%m/%Y")
    except (ValueError, IndexError):
        return None


def calculate_health_score(email):
    """
    Calculate a comprehensive financial health score (0-100).
    Factors: savings rate, budget adherence, investment diversity,
    debt ratio, emergency fund, goal progress.
    """
    conn = get_db()
    cursor = conn.cursor()
    user_id = get_user_id(cursor, email)

    if not user_id:
        conn.close()
        return {"score": 0, "max_score": 100, "rating": "No Data", "color": "gray", "factors": {}, "details": ["User not found"]}

    score = 0
    max_score = 100
    factors = {}
    details = []

    # Factor 1: Savings Rate (30 points)
    cursor.execute("""
        SELECT COALESCE(SUM(amount), 0) FROM income
        WHERE user_email = ?
    """, (email,))
    total_income = cursor.fetchone()[0]

    cursor.execute("""
        SELECT COALESCE(SUM(amount), 0) FROM expenses
        WHERE user_email = ?
    """, (email,))
    total_expenses = cursor.fetchone()[0]

    if total_income > 0:
        savings_rate = (total_income - total_expenses) / total_income * 100
        if savings_rate >= 30:
            savings_score = 30
            details.append("✅ Excellent savings rate (>30%)")
        elif savings_rate >= 20:
            savings_score = 25
            details.append("✅ Good savings rate (20-30%)")
        elif savings_rate >= 10:
            savings_score = 15
            details.append("⚠️ Average savings rate (10-20%)")
        else:
            savings_score = 5
            details.append("❌ Low savings rate (<10%)")
    else:
        savings_score = 0
        details.append("❌ No income data recorded")
    score += savings_score
    factors["savings_rate"] = {"score": savings_score, "max": 30, "value": f"{savings_rate:.1f}%" if total_income > 0 else "N/A"}

    # Factor 2: Budget Adherence (20 points)
    cursor.execute("""
        SELECT COALESCE(SUM(budget_amount), 0) FROM budgets
        WHERE user_email = ? AND month = strftime('%m', 'now') AND year = strftime('%Y', 'now')
    """, (email,))
    total_budget = cursor.fetchone()[0]

    # Get current month expenses by parsing dates (handles old DD/MM/YYYY and new YYYY-MM-DD formats)
    cursor.execute("""
        SELECT amount, expense_date FROM expenses
        WHERE user_email = ?
    """, (email,))
    all_exp = cursor.fetchall()
    
    current_month_int = datetime.now().month
    current_year_int = datetime.now().year
    current_expenses = 0
    for amt, exp_date in all_exp:
        d = parse_date(exp_date)
        if d and d.month == current_month_int and d.year == current_year_int:
            current_expenses += amt

    if total_budget > 0:
        budget_usage = (current_expenses / total_budget) * 100
        if budget_usage <= 70:
            budget_score = 20
            details.append("✅ Excellent budget adherence")
        elif budget_usage <= 90:
            budget_score = 15
            details.append("⚠️ Moderate budget usage")
        elif budget_usage <= 100:
            budget_score = 10
            details.append("⚠️ Near budget limit")
        else:
            budget_score = 5
            details.append("❌ Over budget")
    else:
        budget_score = 10
        details.append("⚠️ No budgets set")
    score += budget_score
    factors["budget_adherence"] = {"score": budget_score, "max": 20, "value": f"{budget_usage:.1f}%" if total_budget > 0 else "N/A"}

    # Factor 3: Investment Diversity (20 points)
    cursor.execute("""
        SELECT COUNT(DISTINCT investment_type) FROM investments
        WHERE user_id = ?
    """, (user_id,))
    inv_types = cursor.fetchone()[0]

    cursor.execute("""
        SELECT COALESCE(SUM(quantity * current_price), 0) FROM investments
        WHERE user_id = ?
    """, (user_id,))
    total_invested = cursor.fetchone()[0]

    if inv_types >= 4:
        inv_score = 20
        details.append("✅ Well diversified portfolio")
    elif inv_types >= 2:
        inv_score = 15
        details.append("⚠️ Moderately diversified")
    elif inv_types >= 1:
        inv_score = 10
        details.append("⚠️ Low diversification")
    else:
        inv_score = 0
        details.append("❌ No investments")
    score += inv_score
    factors["investment_diversity"] = {"score": inv_score, "max": 20, "value": f"{inv_types} types"}

    # Factor 4: Goal Progress (15 points)
    cursor.execute("""
        SELECT COUNT(*), COALESCE(SUM(saved_amount), 0), COALESCE(SUM(target_amount), 0)
        FROM financial_goals
        WHERE user_id = ?
    """, (user_id,))
    goal_data = cursor.fetchone()
    goal_count = goal_data[0] if goal_data else 0
    total_saved = goal_data[1] if goal_data else 0
    total_target = goal_data[2] if goal_data else 0

    if goal_count > 0 and total_target > 0:
        goal_progress = (total_saved / total_target) * 100
        if goal_progress >= 75:
            goal_score = 15
            details.append("✅ Great goal progress")
        elif goal_progress >= 50:
            goal_score = 12
            details.append("✅ Good goal progress")
        elif goal_progress >= 25:
            goal_score = 8
            details.append("⚠️ Moderate goal progress")
        else:
            goal_score = 4
            details.append("⚠️ Low goal progress")
    else:
        goal_score = 0
        details.append("❌ No financial goals set")
    score += goal_score
    factors["goal_progress"] = {"score": goal_score, "max": 15, "value": f"{goal_progress:.1f}%" if goal_count > 0 and total_target > 0 else "N/A"}

    # Factor 5: Income Stability (15 points)
    cursor.execute("""
        SELECT COUNT(DISTINCT source) FROM income
        WHERE user_email = ?
    """, (email,))
    income_sources = cursor.fetchone()[0]

    if income_sources >= 3:
        income_score = 15
        details.append("✅ Multiple income sources")
    elif income_sources >= 2:
        income_score = 10
        details.append("✅ Two income sources")
    elif income_sources >= 1:
        income_score = 5
        details.append("⚠️ Single income source")
    else:
        income_score = 0
        details.append("❌ No income recorded")
    score += income_score
    factors["income_stability"] = {"score": income_score, "max": 15, "value": f"{income_sources} sources"}

    # Save health score to database
    cursor.execute("""
        INSERT INTO health_scores (user_email, score, calculated_date, details)
        VALUES (?, ?, ?, ?)
    """, (email, score, datetime.now().strftime("%Y-%m-%d %H:%M:%S"), json.dumps(details)))

    conn.commit()
    conn.close()

    # Determine rating
    if score >= 80:
        rating = "Excellent"
        color = "green"
    elif score >= 60:
        rating = "Good"
        color = "blue"
    elif score >= 40:
        rating = "Fair"
        color = "orange"
    else:
        rating = "Needs Improvement"
        color = "red"

    return {
        "score": score,
        "max_score": max_score,
        "rating": rating,
        "color": color,
        "factors": factors,
        "details": details
    }


# ============================================================
# 3. PERSONALIZED BUDGET RECOMMENDATIONS
# ============================================================

def generate_budget_recommendations(email):
    """
    Generate personalized budget recommendations based on
    spending patterns and industry benchmarks.
    """
    conn = get_db()
    cursor = conn.cursor()

    # Get user's monthly income
    cursor.execute("""
        SELECT monthly_income FROM users WHERE email = ?
    """, (email,))
    row = cursor.fetchone()
    monthly_income = row[0] if row and row[0] else 0

    if monthly_income == 0:
        cursor.execute("""
            SELECT COALESCE(AVG(amount), 0) FROM income
            WHERE user_email = ? AND is_recurring = 'Yes'
        """, (email,))
        monthly_income = cursor.fetchone()[0]

    # Get current spending by category (parse dates in Python for format compatibility)
    cursor.execute("""
        SELECT category, amount, expense_date FROM expenses
        WHERE user_email = ?
    """, (email,))
    all_exp = cursor.fetchall()
    
    current_month_int = datetime.now().month
    current_year_int = datetime.now().year
    current_spending = {}
    for cat, amt, exp_date in all_exp:
        d = parse_date(exp_date)
        if d and d.month == current_month_int and d.year == current_year_int:
            if cat not in current_spending:
                current_spending[cat] = 0
            current_spending[cat] += amt

    # Recommended budget percentages based on 50/30/20 rule
    recommendations_data = {
        "Needs (50%)": {
            "categories": ["Rent", "Bills", "Medical", "Insurance", "Fuel"],
            "percentage": 50,
            "color": "#4CAF50"
        },
        "Wants (30%)": {
            "categories": ["Food", "Shopping", "Entertainment", "Travel"],
            "percentage": 30,
            "color": "#FF9800"
        },
        "Savings (20%)": {
            "categories": ["Education", "Other"],
            "percentage": 20,
            "color": "#2196F3"
        }
    }

    recommendations = []
    total_current = sum(current_spending.values())

    for bucket_name, bucket_info in recommendations_data.items():
        recommended_amount = monthly_income * (bucket_info["percentage"] / 100)
        current_bucket_spend = sum(
            current_spending.get(cat, 0) for cat in bucket_info["categories"]
        )

        if total_current > 0:
            current_percentage = (current_bucket_spend / total_current) * 100
        else:
            current_percentage = 0

        recommendations.append({
            "bucket": bucket_name,
            "recommended_amount": recommended_amount,
            "current_amount": current_bucket_spend,
            "recommended_percentage": bucket_info["percentage"],
            "current_percentage": round(current_percentage, 1),
            "color": bucket_info["color"],
            "categories": bucket_info["categories"]
        })

    # Generate specific savings tips
    tips = []
    for cat, amount in sorted(current_spending.items(), key=lambda x: x[1], reverse=True)[:3]:
        if amount > monthly_income * 0.15:
            tips.append({
                "category": cat,
                "current_spend": amount,
                "suggested_reduction": amount * 0.2,
                "tip": f"Consider reducing {cat} spending by 20% to save ₹{amount * 0.2:,.2f}/month"
            })

    conn.close()

    return {
        "monthly_income": monthly_income,
        "recommendations": recommendations,
        "savings_tips": tips,
        "total_current_spending": total_current
    }


# ============================================================
# 4. INVESTMENT PERFORMANCE INSIGHTS
# ============================================================

def get_investment_insights(email):
    """
    Analyze investment portfolio performance and provide insights.
    """
    conn = get_db()
    cursor = conn.cursor()
    user_id = get_user_id(cursor, email)

    if not user_id:
        conn.close()
        return {"total_invested": 0, "current_value": 0, "profit_loss": 0, "roi": 0, "type_breakdown": {}, "insights": []}

    cursor.execute("""
        SELECT investment_type, investment_name, quantity, buy_price, current_price
        FROM investments
        WHERE user_id = ?
    """, (user_id,))

    investments = cursor.fetchall()
    conn.close()

    if not investments:
        return {"total_invested": 0, "current_value": 0, "profit_loss": 0, "roi": 0, "type_breakdown": {}, "insights": []}

    total_invested = sum(q * bp for _, _, q, bp, _ in investments)
    current_value = sum(q * cp for _, _, q, _, cp in investments)
    profit_loss = current_value - total_invested
    roi = ((current_value - total_invested) / total_invested * 100) if total_invested > 0 else 0

    # Type breakdown
    type_breakdown = {}
    for inv_type, name, qty, bp, cp in investments:
        if inv_type not in type_breakdown:
            type_breakdown[inv_type] = {"invested": 0, "current": 0}
        type_breakdown[inv_type]["invested"] += qty * bp
        type_breakdown[inv_type]["current"] += qty * cp

    insights = []
    if roi > 0:
        insights.append({"type": "positive", "message": f"📈 Overall portfolio return: +{roi:.2f}%"})
    else:
        insights.append({"type": "negative", "message": f"📉 Overall portfolio return: {roi:.2f}%"})

    # Best and worst performers
    performer_details = []
    for inv_type, name, qty, bp, cp in investments:
        inv_roi = ((cp - bp) / bp * 100) if bp > 0 else 0
        performer_details.append((name, inv_roi, inv_type))

    if performer_details:
        best = max(performer_details, key=lambda x: x[1])
        worst = min(performer_details, key=lambda x: x[1])
        insights.append({"type": "best", "message": f"🏆 Best performer: {best[0]} ({best[1]:.2f}%)"})
        insights.append({"type": "worst", "message": f"⚠️ Worst performer: {worst[0]} ({worst[1]:.2f}%)"})

    return {
        "total_invested": total_invested,
        "current_value": current_value,
        "profit_loss": profit_loss,
        "roi": roi,
        "type_breakdown": type_breakdown,
        "insights": insights
    }


# ============================================================
# 5. GENERATE SAVINGS RECOMMENDATIONS
# ============================================================

def generate_savings_recommendations(email):
    """
    Generate actionable savings recommendations based on
    spending analysis and financial goals.
    """
    conn = get_db()
    cursor = conn.cursor()

    # Get spending patterns
    spending = analyze_spending_patterns(email, 1)
    recommendations = []

    # Get expenses from last 30 days using Python date parsing
    thirty_days_ago = datetime.now() - timedelta(days=30)
    
    cursor.execute("""
        SELECT amount, description, expense_date FROM expenses
        WHERE user_email = ? AND category = 'Entertainment'
    """, (email,))
    all_entertainment = cursor.fetchall()
    
    entertainment_recent = []
    for amt, desc, exp_date in all_entertainment:
        d = parse_date(exp_date)
        if d and d >= thirty_days_ago:
            entertainment_recent.append((amt, desc))

    total_entertainment = sum(e[0] for e in entertainment_recent)
    if total_entertainment > 2000:
        recommendations.append({
            "type": "reduce_entertainment",
            "title": "Reduce Entertainment Spending",
            "description": f"You spent ₹{total_entertainment:,.2f} on entertainment this month. Consider reducing to save more.",
            "potential_savings": total_entertainment * 0.3
        })

    # Check eating out vs cooking
    cursor.execute("""
        SELECT amount, expense_date FROM expenses
        WHERE user_email = ? AND category = 'Food'
    """, (email,))
    all_food = cursor.fetchall()
    
    food_spending = sum(amt for amt, exp_date in all_food 
                        if (d := parse_date(exp_date)) and d >= thirty_days_ago)
    if food_spending > 3000:
        recommendations.append({
            "type": "reduce_food",
            "title": "Optimize Food Expenses",
            "description": f"Food costs are ₹{food_spending:,.2f}/month. Meal prepping could save 30%.",
            "potential_savings": food_spending * 0.3
        })

    # Check for high transport costs
    cursor.execute("""
        SELECT amount, expense_date FROM expenses
        WHERE user_email = ? AND category IN ('Travel', 'Fuel')
    """, (email,))
    all_transport = cursor.fetchall()
    
    travel_spending = sum(amt for amt, exp_date in all_transport 
                          if (d := parse_date(exp_date)) and d >= thirty_days_ago)
    if travel_spending > 5000:
        recommendations.append({
            "type": "reduce_travel",
            "title": "Reduce Travel Costs",
            "description": f"Travel/Fuel costs are ₹{travel_spending:,.2f}/month. Carpooling or public transport could help.",
            "potential_savings": travel_spending * 0.25
        })

    # Check for savings goal
    cursor.execute("""
        SELECT goal_name, target_amount, saved_amount FROM financial_goals
        WHERE user_id = (SELECT id FROM users WHERE email = ?)
        AND status = 'In Progress'
        ORDER BY priority DESC LIMIT 1
    """, (email,))
    goal = cursor.fetchone()
    if goal:
        remaining = goal[1] - goal[2]
        recommendations.append({
            "type": "goal_boost",
            "title": f"Boost '{goal[0]}' Goal",
            "description": f"Only ₹{remaining:,.2f} more needed to reach your goal. Consider increasing monthly savings.",
            "potential_savings": min(remaining, 5000)
        })

    # Save recommendations to database
    for rec in recommendations:
        cursor.execute("""
            INSERT INTO recommendations (user_email, recommendation_type, title, description, potential_savings, created_at)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (email, rec["type"], rec["title"], rec["description"], rec["potential_savings"],
              datetime.now().strftime("%Y-%m-%d %H:%M:%S")))

    conn.commit()
    conn.close()

    return recommendations


# ============================================================
# 6. GET FINANCIAL SUMMARY
# ============================================================

def get_financial_summary(email):
    """
    Get a comprehensive financial summary for the user.
    """
    conn = get_db()
    cursor = conn.cursor()
    user_id = get_user_id(cursor, email)

    # Total Income
    cursor.execute("SELECT COALESCE(SUM(amount), 0) FROM income WHERE user_email = ?", (email,))
    total_income = cursor.fetchone()[0]

    # Total Expenses
    cursor.execute("SELECT COALESCE(SUM(amount), 0) FROM expenses WHERE user_email = ?", (email,))
    total_expenses = cursor.fetchone()[0]

    # Current Month Income - use Python date parsing (handles DD/MM/YYYY and YYYY-MM-DD)
    cursor.execute("""
        SELECT amount, income_date FROM income
        WHERE user_email = ?
    """, (email,))
    all_income_rows = cursor.fetchall()
    
    current_month_int = datetime.now().month
    current_year_int = datetime.now().year
    monthly_income = 0
    for amt, inc_date in all_income_rows:
        d = parse_date(inc_date)
        if d and d.month == current_month_int and d.year == current_year_int:
            monthly_income += amt

    # Get current month values
    current_month_int = datetime.now().month
    current_year_int = datetime.now().year

    # Fetch all expenses for the user
    cursor.execute("""
        SELECT amount, category, expense_date FROM expenses
        WHERE user_email = ?
    """, (email,))
    all_expenses = cursor.fetchall()
    
    # Calculate monthly expenses (handles both YYYY-MM-DD and DD/MM/YYYY formats)
    monthly_expenses = 0
    category_monthly_spend = {}
    for amt, cat, exp_date in all_expenses:
        d = parse_date(exp_date)
        if d and d.month == current_month_int and d.year == current_year_int:
            monthly_expenses += amt
            if cat not in category_monthly_spend:
                category_monthly_spend[cat] = 0
            category_monthly_spend[cat] += amt

    # Total Budget - Get per-category budgets for current month
    cursor.execute("""
        SELECT category, budget_amount
        FROM budgets
        WHERE user_email = ? AND month = strftime('%m', 'now') AND year = strftime('%Y', 'now')
    """, (email,))
    budget_rows = cursor.fetchall()
    
    total_budget = sum(row[1] for row in budget_rows)
    
    # Calculate per-category budget remaining
    # Overspent categories contribute 0 (not negative)
    budget_remaining = 0
    for cat, budget_amt in budget_rows:
        spent = category_monthly_spend.get(cat, 0)
        budget_remaining += max(0, budget_amt - spent)

    # Investment Value
    if user_id:
        cursor.execute("""
            SELECT COALESCE(SUM(quantity * current_price), 0) FROM investments WHERE user_id = ?
        """, (user_id,))
        investment_value = cursor.fetchone()[0]
    else:
        investment_value = 0

    # Goal Progress
    if user_id:
        cursor.execute("""
            SELECT COALESCE(SUM(saved_amount), 0), COALESCE(SUM(target_amount), 0)
            FROM financial_goals WHERE user_id = ?
        """, (user_id,))
        goal_data = cursor.fetchone()
        goal_saved = goal_data[0] if goal_data else 0
        goal_target = goal_data[1] if goal_data else 0
    else:
        goal_saved = 0
        goal_target = 0

    conn.close()

    total_savings = total_income - total_expenses
    savings_rate = ((monthly_income - monthly_expenses) / monthly_income * 100) if monthly_income > 0 else 0

    return {
        "total_income": total_income,
        "total_expenses": total_expenses,
        "total_savings": total_savings,
        "balance": total_savings,
        "monthly_income": monthly_income,
        "monthly_expenses": monthly_expenses,
        "monthly_savings": monthly_income - monthly_expenses,
        "savings_rate": round(savings_rate, 1),
        "total_budget": total_budget,
        "budget_remaining": budget_remaining,
        "investment_value": investment_value,
        "goal_saved": goal_saved,
        "goal_target": goal_target,
        "goal_progress": round((goal_saved / goal_target * 100), 1) if goal_target > 0 else 0
    }


# ============================================================
# 7. RUN FULL ANALYSIS
# ============================================================

def run_full_analysis(email):
    """
    Run all analytics and return comprehensive results.
    """
    health = calculate_health_score(email)
    spending = analyze_spending_patterns(email)
    budget_recs = generate_budget_recommendations(email)
    investment = get_investment_insights(email)
    savings_recs = generate_savings_recommendations(email)
    summary = get_financial_summary(email)

    return {
        "health_score": health,
        "spending_analysis": spending,
        "budget_recommendations": budget_recs,
        "investment_insights": investment,
        "savings_recommendations": savings_recs,
        "financial_summary": summary
    }


if __name__ == "__main__":
    # Test with a sample email
    test_email = "test@example.com"
    print("=" * 60)
    print("FINSIGHT - ANALYTICS ENGINE TEST")
    print("=" * 60)

    result = run_full_analysis(test_email)
    print(f"\nHealth Score: {result['health_score']['score']}/100 - {result['health_score']['rating']}")
    print(f"Total Income: Rs.{result['financial_summary']['total_income']:,.2f}")
    print(f"Total Expenses: Rs.{result['financial_summary']['total_expenses']:,.2f}")
    print(f"Balance: Rs.{result['financial_summary']['balance']:,.2f}")
    print(f"Investment Value: Rs.{result['financial_summary']['investment_value']:,.2f}")
    print("\nAnalysis complete!")