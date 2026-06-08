"""
Alerting Agent
==============
Proactively identifies financial risks, threshold breaches, 
and monthly trends using database checks.
"""

from typing import List, Dict, Any
from collections import defaultdict
from data.db_manager import get_connection


class AlertingAgent:
    """Proactive financial risk detection using SQLite databases."""

    def __init__(self):
        self.name = "AlertingAgent"
        # Monthly budget limits
        self.budgets = {
            "Food": 5000.0,
            "Shopping": 6000.0,
            "Entertainment": 3000.0,
            "Travel": 5000.0,
            "Bills": 30000.0,
        }
        self.month_num_map = {
            "January": "01", "February": "02", "March": "03", 
            "April": "04", "May": "05", "June": "06"
        }
        self.prev_month_map = {
            "06": "05", "05": "04", "04": "03", "03": "02", "02": "01"
        }

    def check_alerts(self, month_name: str = "June") -> List[str]:
        """
        Run all alert checks on database:
        1. Budget threshold breaches
        2. Month-over-month spending spikes (>30% increase)
        3. Subscription accumulation
        4. Low savings warning
        """
        print(f"  [{self.name}] 🚨 Running proactive alert audits for {month_name}...")
        
        alerts = []
        month_num = self.month_num_map.get(month_name, "06")
        
        conn = get_connection()
        cursor = conn.cursor()
        
        # Check 1: Budget threshold breaches
        query = """
            SELECT category, SUM(ABS(amount)) as spent
            FROM transactions
            WHERE amount < 0 AND strftime('%m', date) = ?
            GROUP BY category
        """
        cursor.execute(query, (month_num,))
        category_spending = cursor.fetchall()
        
        for cat, spent in category_spending:
            budget = self.budgets.get(cat, 999999.0)
            usage_pct = (spent / budget) * 100
            
            if usage_pct >= 90 and usage_pct < 100:
                alerts.append(
                    f"⚠️  NEAR LIMIT: You've used {usage_pct:.0f}% of your {cat} budget "
                    f"(₹{spent:,.2f} / ₹{budget:,.2f}). Only ₹{budget-spent:,.2f} remaining."
                )
            elif usage_pct >= 100:
                alerts.append(
                    f"🔴 BUDGET EXCEEDED: {cat} spending is ₹{spent:,.2f}, "
                    f"exceeding your ₹{budget:,.2f} budget by ₹{spent-budget:,.2f}."
                )

        # Check 2: MoM spending spike detection (>30%)
        prev_month_num = self.prev_month_map.get(month_num)
        if prev_month_num:
            query_spike = """
                SELECT category, 
                       SUM(CASE WHEN strftime('%m', date) = ? THEN ABS(amount) ELSE 0 END) as prev_spend,
                       SUM(CASE WHEN strftime('%m', date) = ? THEN ABS(amount) ELSE 0 END) as curr_spend
                FROM transactions
                WHERE amount < 0 AND strftime('%m', date) IN (?, ?)
                GROUP BY category
            """
            cursor.execute(query_spike, (prev_month_num, month_num, prev_month_num, month_num))
            spikes = cursor.fetchall()
            
            # Find matching month name for prev_month
            prev_month_name = [name for name, num in self.month_num_map.items() if num == prev_month_num]
            prev_name = prev_month_name[0] if prev_month_name else "Last Month"
            
            for cat, prev_spend, curr_spend in spikes:
                if prev_spend > 500: # Filter out low base amounts to avoid noise
                    change_pct = ((curr_spend - prev_spend) / prev_spend) * 100
                    if change_pct > 30:
                        alerts.append(
                            f"📈 SPENDING SPIKE: {cat} spending increased by {change_pct:.0f}% "
                            f"vs {prev_name} (₹{prev_spend:,.2f} → ₹{curr_spend:,.2f})."
                        )

        # Check 3: Subscription accumulation
        query_subs = """
            SELECT description, ABS(amount)
            FROM transactions
            WHERE amount < 0 
              AND strftime('%m', date) = ?
              AND (description LIKE '%Netflix%' 
                   OR description LIKE '%Spotify%' 
                   OR description LIKE '%Premium%' 
                   OR description LIKE '%Prime%' 
                   OR description LIKE '%Hotstar%')
        """
        cursor.execute(query_subs, (month_num,))
        subs = cursor.fetchall()
        
        if len(subs) >= 2:
            total_subs_cost = sum(s[1] for s in subs)
            sub_names = ", ".join([s[0].split()[0] for s in subs])
            alerts.append(
                f"💳 SUBSCRIPTION ALERT: You have {len(subs)} active subscriptions ({sub_names}) "
                f"costing ₹{total_subs_cost:,.2f}/month. Review if all are actively used."
            )

        # Check 4: Low savings warning
        query_cashflow = """
            SELECT 
                SUM(CASE WHEN amount > 0 THEN amount ELSE 0 END) as income,
                SUM(CASE WHEN amount < 0 THEN ABS(amount) ELSE 0 END) as expenses
            FROM transactions
            WHERE strftime('%m', date) = ?
        """
        cursor.execute(query_cashflow, (month_num,))
        income, expenses = cursor.fetchone()
        income = income or 0
        expenses = expenses or 0
        
        if income > 0:
            net = income - expenses
            rate = (net / income) * 100
            if rate < 15.0:
                alerts.append(
                    f"⚠️  LOW SAVINGS RATE: Your savings rate for {month_name} dropped to {rate:.1f}% "
                    f"(saved ₹{net:,.2f} of ₹{income:,.2f} income). Standard benchmark is >=20%."
                )

        conn.close()
        
        if not alerts:
            alerts.append("✅ No financial alerts at this time. Your spending is on track!")
            
        return alerts

    def format_alerts(self, alerts: List[str]) -> str:
        """Formats the list of alerts into a readable report."""
        result = "🚨 **PROACTIVE FINANCIAL ALERTS**\n\n"
        for alert in alerts:
            result += f"• {alert}\n\n"
        return result
