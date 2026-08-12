from database import get_db
"""
FinSight - AI Insights Module
================================
Machine Learning powered financial insights including:
- Spending pattern analysis
- Personalized budget recommendations
- Financial health predictions
- Investment insights
"""

import sqlite3
import numpy as np
from datetime import datetime, timedelta
from collections import defaultdict
from analytics_engine import get_financial_summary, parse_date

# Try to import ML libraries, install if not available
try:
    from sklearn.linear_model import LinearRegression
    from sklearn.cluster import KMeans
    from sklearn.preprocessing import StandardScaler
    ML_AVAILABLE = True
except ImportError:
    ML_AVAILABLE = False
    print("Warning: scikit-learn not installed. Install with: pip install scikit-learn")


def analyze_spending_patterns_ai(email):
    """
    AI-powered spending pattern analysis using ML.
    Identifies trends, patterns, and anomalies in spending.
    """
    if not ML_AVAILABLE:
        return {"error": "ML library not available", "patterns": []}
    
    conn = get_db()
    cursor = conn.cursor()
    
    # Get expense data for last 6 months
    cursor.execute("""
        SELECT amount, category, expense_date FROM expenses
        WHERE user_email = ?
        ORDER BY expense_date DESC
    """, (email,))
    expenses = cursor.fetchall()
    conn.close()
    
    if not expenses:
        return {"patterns": [], "insights": []}
    
    # Group expenses by date and category
    daily_spending = defaultdict(float)
    category_spending = defaultdict(float)
    
    for amount, category, date_str in expenses:
        d = parse_date(date_str)
        if d:
            date_key = d.strftime("%Y-%m-%d")
            daily_spending[date_key] += amount
            category_spending[category] += amount
    
    # AI Pattern Detection
    patterns = []
    insights = []
    
    # 1. Detect spending trends using linear regression
    if len(daily_spending) > 7:
        dates = sorted(daily_spending.keys())
        amounts = [daily_spending[d] for d in dates]
        
        # Prepare data for ML
        X = np.arange(len(amounts)).reshape(-1, 1)
        y = np.array(amounts)
        
        model = LinearRegression()
        model.fit(X, y)
        
        trend = model.coef_[0]
        
        if trend > 100:
            patterns.append({
                "type": "increasing_trend",
                "message": "Your daily spending is increasing over time",
                "severity": "warning",
                "trend_value": f"₹{trend:.2f}/day"
            })
        elif trend < -50:
            patterns.append({
                "type": "decreasing_trend",
                "message": "Great! Your daily spending is decreasing",
                "severity": "positive",
                "trend_value": f"₹{abs(trend):.2f}/day"
            })
    
    # 2. Detect high-spending categories using clustering
    if len(category_spending) > 2:
        categories = list(category_spending.keys())
        amounts = np.array(list(category_spending.values())).reshape(-1, 1)
        
        # Normalize and cluster
        scaler = StandardScaler()
        amounts_scaled = scaler.fit_transform(amounts)
        
        kmeans = KMeans(n_clusters=2, random_state=42, n_init=10)
        clusters = kmeans.fit_predict(amounts_scaled)
        
        # Find high-spending categories (cluster with higher mean)
        cluster_means = [amounts[clusters == i].mean() for i in range(2)]
        high_spend_cluster = np.argmax(cluster_means)
        
        for i, (cat, amt) in enumerate(category_spending.items()):
            if clusters[i] == high_spend_cluster and amt > 5000:
                patterns.append({
                    "type": "high_spending_category",
                    "message": f"High spending detected in '{cat}': ₹{amt:,.2f}",
                    "severity": "warning",
                    "category": cat,
                    "amount": amt
                })
    
    # 3. Detect spending anomalies
    if len(daily_spending) > 10:
        amounts_array = np.array(list(daily_spending.values()))
        mean_spend = amounts_array.mean()
        std_spend = amounts_array.std()
        
        anomalies = [(date, amount) for date, amount in daily_spending.items() if amount > mean_spend + 2 * std_spend]
        for date, amount in anomalies:
            patterns.append({
                "type": "anomaly",
                "message": f"Unusual spending on {date}: ₹{amount:,.2f} (avg: ₹{mean_spend:,.2f})",
                "severity": "warning",
                "date": date,
                "amount": amount
            })
    
    # Generate insights
    if category_spending:
        top_category = max(category_spending, key=category_spending.get)
        insights.append({
            "message": f"Your highest spending category is '{top_category}'",
            "type": "top_category"
        })
    
    return {
        "patterns": patterns[:5],  # Top 5 patterns
        "insights": insights,
        "total_categories": len(category_spending),
        "avg_daily_spend": np.mean(list(daily_spending.values())) if daily_spending else 0
    }


def generate_ai_budget_recommendations(email):
    """
    AI-powered personalized budget recommendations based on spending history.
    """
    if not ML_AVAILABLE:
        return {"error": "ML library not available", "recommendations": []}
    
    summary = get_financial_summary(email)
    
    if summary['total_income'] == 0:
        return {"recommendations": [], "message": "No income data available"}
    
    conn = get_db()
    cursor = conn.cursor()
    
    # Get historical spending by category
    cursor.execute("""
        SELECT category, SUM(amount) as total, COUNT(*) as count
        FROM expenses
        WHERE user_email = ?
        GROUP BY category
    """, (email,))
    category_data = cursor.fetchall()
    conn.close()
    
    if not category_data:
        return {"recommendations": [], "message": "No expense history available"}
    
    # AI-based budget allocation using 50/30/20 rule with ML adjustments
    total_income = summary['total_income']
    monthly_income = summary['monthly_income'] if summary['monthly_income'] > 0 else total_income / 12
    
    recommendations = []
    
    # Calculate current spending patterns
    total_spending = sum(row[1] for row in category_data)
    category_spending = {row[0]: row[1] for row in category_data}
    
    # AI Recommendation 1: Essential expenses (50%)
    essential_categories = ['Food', 'Transportation', 'Utilities', 'Rent', 'Healthcare']
    essential_spend = sum(category_spending.get(cat, 0) for cat in essential_categories)
    essential_budget = monthly_income * 0.50
    
    recommendations.append({
        "bucket": "Essential Expenses (50%)",
        "recommended_percentage": 50,
        "recommended_amount": essential_budget,
        "current_amount": essential_spend,
        "current_percentage": (essential_spend / monthly_income * 100) if monthly_income > 0 else 0,
        "categories": essential_categories,
        "ai_insight": "Based on your spending history, adjust essential expenses to stay within 50% of income"
    })
    
    # AI Recommendation 2: Discretionary expenses (30%)
    discretionary_categories = ['Entertainment', 'Shopping', 'Dining', 'Travel', 'Lifestyle']
    discretionary_spend = sum(category_spending.get(cat, 0) for cat in discretionary_categories)
    discretionary_budget = monthly_income * 0.30
    
    recommendations.append({
        "bucket": "Discretionary Expenses (30%)",
        "recommended_percentage": 30,
        "recommended_amount": discretionary_budget,
        "current_amount": discretionary_spend,
        "current_percentage": (discretionary_spend / monthly_income * 100) if monthly_income > 0 else 0,
        "categories": discretionary_categories,
        "ai_insight": "Consider reducing discretionary spending to improve savings"
    })
    
    # AI Recommendation 3: Savings & Investments (20%)
    savings_budget = monthly_income * 0.20
    current_savings = summary['total_savings']
    
    recommendations.append({
        "bucket": "Savings & Investments (20%)",
        "recommended_percentage": 20,
        "recommended_amount": savings_budget,
        "current_amount": current_savings,
        "current_percentage": (current_savings / monthly_income * 100) if monthly_income > 0 else 0,
        "categories": ["Savings", "Investments", "Emergency Fund"],
        "ai_insight": "Increase savings to build financial security and achieve goals faster"
    })
    
    # AI-powered personalized tips
    tips = []
    
    if essential_spend > essential_budget:
        tips.append({
            "tip": f"Your essential expenses (₹{essential_spend:,.2f}) exceed the recommended budget (₹{essential_budget:,.2f}). Consider optimizing utility bills or finding cost-effective alternatives.",
            "priority": "high"
        })
    
    if discretionary_spend > discretionary_budget:
        tips.append({
            "tip": f"Discretionary spending is high at ₹{discretionary_spend:,.2f}. Reducing by 10% could save you ₹{discretionary_spend * 0.1:,.2f}/month.",
            "priority": "medium"
        })
    
    if current_savings < savings_budget:
        tips.append({
            "tip": f"Your savings rate is {(current_savings / monthly_income * 100):.1f}%. Aim for 20% to build a strong financial foundation.",
            "priority": "high"
        })
    
    return {
        "recommendations": recommendations,
        "savings_tips": tips,
        "monthly_income": monthly_income,
        "ai_confidence": "high" if len(category_data) > 10 else "medium"
    }


def predict_future_expenses(email, months=3):
    """
    Predict future expenses using time series analysis.
    """
    if not ML_AVAILABLE:
        return {"error": "ML library not available", "predictions": []}
    
    conn = get_db()
    cursor = conn.cursor()
    
    # Get monthly expenses for last 6 months
    cursor.execute("""
        SELECT strftime('%Y-%m', expense_date) as month, SUM(amount) as total
        FROM expenses
        WHERE user_email = ?
        GROUP BY month
        ORDER BY month DESC
        LIMIT 6
    """, (email,))
    monthly_data = cursor.fetchall()
    conn.close()
    
    if len(monthly_data) < 3:
        return {"predictions": [], "message": "Need at least 3 months of data for prediction"}
    
    # Prepare data for ML
    months_list = [row[0] for row in reversed(monthly_data)]
    amounts = np.array([row[1] for row in reversed(monthly_data)])
    
    # Train linear regression model
    X = np.arange(len(amounts)).reshape(-1, 1)
    y = amounts
    
    model = LinearRegression()
    model.fit(X, y)
    
    # Predict next months
    predictions = []
    last_month = datetime.strptime(months_list[-1], "%Y-%m")
    
    for i in range(1, months + 1):
        next_month = last_month + timedelta(days=32 * i)
        next_month = next_month.replace(day=1)
        
        pred_value = model.predict([[len(amounts) + i - 1]])[0]
        pred_value = max(0, pred_value)  # Ensure non-negative
        
        predictions.append({
            "month": next_month.strftime("%B %Y"),
            "predicted_expense": pred_value,
            "confidence": "high" if len(monthly_data) >= 6 else "medium"
        })
    
    return {
        "predictions": predictions,
        "trend": "increasing" if model.coef_[0] > 0 else "decreasing",
        "avg_predicted": np.mean([p["predicted_expense"] for p in predictions])
    }


def detect_financial_anomalies(email):
    """
    Detect unusual financial patterns and potential issues.
    """
    if not ML_AVAILABLE:
        return {"error": "ML library not available", "anomalies": []}
    
    summary = get_financial_summary(email)
    anomalies = []
    
    # Anomaly 1: Savings rate too low
    if summary['savings_rate'] < 10 and summary['total_income'] > 0:
        anomalies.append({
            "type": "low_savings_rate",
            "severity": "high",
            "message": f"Your savings rate is only {summary['savings_rate']}%. Financial experts recommend at least 20%.",
            "recommendation": "Review your expenses and identify areas to cut back"
        })
    
    # Anomaly 2: Budget overrun
    if summary['budget_remaining'] < 0:
        anomalies.append({
            "type": "budget_overrun",
            "severity": "high",
            "message": f"You've exceeded your budget by ₹{abs(summary['budget_remaining']):,.2f}",
            "recommendation": "Reduce non-essential spending for the rest of the month"
        })
    
    # Anomaly 3: High debt-to-income ratio (if loans table exists)
    try:
        conn = get_db()
        cursor = conn.cursor()
        cursor.execute("""
            SELECT SUM(loan_amount) FROM loans
            WHERE user_email = ?
        """, (email,))
        total_debt = cursor.fetchone()[0] or 0
        conn.close()
        
        if total_debt > 0 and summary['monthly_income'] > 0:
            debt_ratio = (total_debt / summary['monthly_income']) * 100
            if debt_ratio > 40:
                anomalies.append({
                    "type": "high_debt_ratio",
                    "severity": "warning",
                    "message": f"Your debt-to-income ratio is {debt_ratio:.1f}%. Consider debt consolidation.",
                    "recommendation": "Focus on debt repayment before new investments"
                })
    except sqlite3.OperationalError:
        # Loans table doesn't exist, skip this check
        pass
    
    # Anomaly 4: Investment concentration risk
    if summary['investment_value'] > 0:
        conn = get_db()
        cursor = conn.cursor()
        cursor.execute("""
            SELECT investment_type, SUM(quantity * current_price) as total
            FROM investments
            WHERE user_id = (SELECT id FROM users WHERE email = ?)
            GROUP BY investment_type
        """, (email,))
        investments = cursor.fetchall()
        conn.close()
        
        if investments:
            total_inv = sum(row[1] for row in investments)
            for inv_type, amount in investments:
                concentration = (amount / total_inv) * 100
                if concentration > 70:
                    anomalies.append({
                        "type": "concentration_risk",
                        "severity": "warning",
                        "message": f"Over {concentration:.1f}% of your portfolio is in {inv_type}. Consider diversifying.",
                        "recommendation": "Diversify your investment portfolio to reduce risk"
                    })
    
    return {
        "anomalies": anomalies,
        "risk_score": len([a for a in anomalies if a['severity'] == 'high']) * 20 + 
                      len([a for a in anomalies if a['severity'] == 'warning']) * 10
    }


def get_ai_financial_insights(email):
    """
    Comprehensive AI-powered financial insights combining all analyses.
    """
    insights = {
        "spending_patterns": analyze_spending_patterns_ai(email),
        "budget_recommendations": generate_ai_budget_recommendations(email),
        "expense_predictions": predict_future_expenses(email),
        "anomalies": detect_financial_anomalies(email)
    }
    
    # Generate overall AI assessment
    risk_score = insights['anomalies'].get('risk_score', 0)
    
    if risk_score >= 50:
        insights['overall_assessment'] = {
            "status": "needs_attention",
            "message": "AI analysis indicates several areas that need immediate attention",
            "priority_actions": [a['recommendation'] for a in insights['anomalies'].get('anomalies', [])]
        }
    elif risk_score >= 20:
        insights['overall_assessment'] = {
            "status": "moderate",
            "message": "Your finances are stable but have room for improvement",
            "priority_actions": [a['recommendation'] for a in insights['anomalies'].get('anomalies', [])[:2]]
        }
    else:
        insights['overall_assessment'] = {
            "status": "healthy",
            "message": "Great job! Your financial health looks good",
            "priority_actions": ["Continue your current financial habits"]
        }
    
    return insights