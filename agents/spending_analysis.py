"""
Spending Analysis Agent — PRIMARY DEEP AGENT
=============================================
Responsible for understanding customer transaction behavior using SQL querying.
"""

from typing import List, Dict, Any
from data.db_manager import get_connection

class SpendingAnalysisAgent:
    """
    Deep spending analysis agent using SQLite backend.
    Logs its reasoning using a ReAct-style pattern (Thought -> Action -> Observation).
    """

    def __init__(self):
        self.name = "SpendingAnalysisAgent"
        self.budget_thresholds = {
            "Food": 5000.0,
            "Shopping": 6000.0,
            "Entertainment": 3000.0,
            "Travel": 5000.0,
            "Bills": 30000.0,
        }
        self.month_map = {
            "january": "01", "jan": "01",
            "february": "02", "feb": "02",
            "march": "03", "mar": "03",
            "april": "04", "apr": "04",
            "may": "05",
            "june": "06", "jun": "06",
            "july": "07", "jul": "07",
            "august": "08", "aug": "08",
            "september": "09", "sep": "09",
            "october": "10", "oct": "10",
            "november": "11", "nov": "11",
            "december": "12", "dec": "12"
        }

    def _get_month_num(self, month_name: str) -> str:
        """Helper to convert month name to MM numeric format."""
        if not month_name:
            return None
        return self.month_map.get(month_name.lower().strip(), None)

    def analyze(self, query: str = None) -> Dict[str, Any]:
        """
        Main analysis pipeline — orchestrates tool/SQL execution based on context.
        Logs autonomous ReAct reasoning flow.
        """
        print(f"\n🧠 [{self.name}] --- Reasoning Log ---")
        
        # Determine target month from query
        target_month_name = None
        target_month_num = None
        query_lower = query.lower() if query else ""
        
        for m_name in self.month_map.keys():
            if m_name in query_lower:
                # To prevent matching sub-strings poorly, check boundaries
                target_month_name = m_name.capitalize()
                target_month_num = self.month_map[m_name]
                break
        
        # Fallback to June (latest month in our mock dataset) if not specified
        if not target_month_num:
            target_month_name = "June"
            target_month_num = "06"
            print(f"Thought: No specific month detected in query. Defaulting to latest month ({target_month_name}).")
        else:
            print(f"Thought: Detected target month '{target_month_name}' (num: {target_month_num}) in query.")

        # ReAct Reasoning Flow
        print(f"Thought: I need to analyze spending details for {target_month_name}. I will:")
        print(f"         1. Calculate monthly summaries to get overall savings rate.")
        print(f"         2. Categorize transactions to find itemized spending.")
        print(f"         3. Find the top categories for {target_month_name}.")
        print(f"         4. Check for budget breaches (overspending).")
        print(f"         5. Identify recurring subscription costs.")
        
        # Action 1: Calculate monthly totals
        print(f"Action: Call tool 'calculate_monthly_totals'")
        monthly_totals = self.calculate_monthly_totals()
        obs_total = monthly_totals.get(target_month_name, {})
        print(f"Observation: {target_month_name} total income: ₹{obs_total.get('income', 0):,.2f}, "
              f"Expenses: ₹{obs_total.get('expenses', 0):,.2f}, Net: ₹{obs_total.get('savings_amount', 0):,.2f} "
              f"({obs_total.get('savings_rate_pct', 0)}% savings rate)")

        # Action 2: Categorize transactions
        print(f"Action: Call tool 'categorize_transactions' for month '{target_month_num}'")
        categorized = self.categorize_transactions(target_month_num)
        print(f"Observation: Categorized {len(categorized)} spending segments for {target_month_name}.")

        # Action 3: Top categories
        print(f"Action: Call tool 'find_top_categories' for month '{target_month_num}'")
        top_cats = self.find_top_categories(target_month_num)
        print(f"Observation: Top spend category is {top_cats[0]['category'] if top_cats else 'N/A'} at ₹{top_cats[0]['spent'] if top_cats else 0:,.2f}.")

        # Action 4: Detect overspending
        print(f"Action: Call tool 'detect_overspending' for month '{target_month_num}'")
        overspending = self.detect_overspending(target_month_num)
        print(f"Observation: Detected {len(overspending)} budget threshold breaches.")

        # Action 5: Recurring bills/subscriptions
        print(f"Action: Call tool 'detect_recurring_payments'")
        recurring = self.detect_recurring_payments()
        print(f"Observation: Identified {len(recurring)} active recurring payments/subscriptions.")

        print(f"Thought: Analysis complete. I have all the database insights needed to format the report.")
        print(f"🤖 [{self.name}] Reasoning Finished.\n")

        return {
            "target_month_name": target_month_name,
            "target_month_num": target_month_num,
            "categorized": categorized,
            "monthly_totals": monthly_totals,
            "top_categories": top_cats,
            "overspending": overspending,
            "recurring": recurring,
            "query_context": query
        }

    # ─────────────────────────────────────────────
    # TOOLS (SQL-based Function Calling)
    # ─────────────────────────────────────────────

    def categorize_transactions(self, month_num: str = None) -> List[Dict[str, Any]]:
        """
        Tool: Categorizes and aggregates expenses by category for a specific month.
        """
        conn = get_connection()
        cursor = conn.cursor()
        
        if month_num:
            query = """
                SELECT category, SUM(ABS(amount)) as spent, COUNT(*) as txn_count
                FROM transactions
                WHERE amount < 0 AND strftime('%m', date) = ?
                GROUP BY category
                ORDER BY spent DESC
            """
            cursor.execute(query, (month_num,))
        else:
            query = """
                SELECT category, SUM(ABS(amount)) as spent, COUNT(*) as txn_count
                FROM transactions
                WHERE amount < 0
                GROUP BY category
                ORDER BY spent DESC
            """
            cursor.execute(query)
            
        rows = cursor.fetchall()
        conn.close()
        
        return [{"category": r[0], "spent": round(r[1], 2), "count": r[2]} for r in rows]

    def calculate_monthly_totals(self) -> Dict[str, Any]:
        """
        Tool: Computes total income, expenses, net, and savings rate per month.
        """
        conn = get_connection()
        cursor = conn.cursor()
        
        query = """
            SELECT 
                CASE strftime('%m', date)
                    WHEN '01' THEN 'January'
                    WHEN '02' THEN 'February'
                    WHEN '03' THEN 'March'
                    WHEN '04' THEN 'April'
                    WHEN '05' THEN 'May'
                    WHEN '06' THEN 'June'
                    ELSE strftime('%m', date)
                END as month_name,
                SUM(CASE WHEN amount > 0 THEN amount ELSE 0 END) as income,
                SUM(CASE WHEN amount < 0 THEN ABS(amount) ELSE 0 END) as expenses
            FROM transactions
            GROUP BY strftime('%m', date)
            ORDER BY strftime('%m', date) DESC
        """
        cursor.execute(query)
        rows = cursor.fetchall()
        conn.close()
        
        monthly_data = {}
        for r in rows:
            month_name, income, expenses = r
            net = income - expenses
            rate = (net / income * 100) if income > 0 else 0
            monthly_data[month_name] = {
                "income": round(income, 2),
                "expenses": round(expenses, 2),
                "savings_amount": round(net, 2),
                "savings_rate_pct": round(rate, 1)
            }
        return monthly_data

    def find_top_categories(self, month_num: str = None, limit: int = 3) -> List[Dict[str, Any]]:
        """
        Tool: Identifies the highest spending categories.
        """
        conn = get_connection()
        cursor = conn.cursor()
        
        if month_num:
            query = """
                SELECT category, SUM(ABS(amount)) as spent
                FROM transactions
                WHERE amount < 0 AND strftime('%m', date) = ?
                GROUP BY category
                ORDER BY spent DESC
                LIMIT ?
            """
            cursor.execute(query, (month_num, limit))
        else:
            query = """
                SELECT category, SUM(ABS(amount)) as spent
                FROM transactions
                WHERE amount < 0
                GROUP BY category
                ORDER BY spent DESC
                LIMIT ?
            """
            cursor.execute(query, (limit,))
            
        rows = cursor.fetchall()
        conn.close()
        return [{"category": r[0], "spent": round(r[1], 2)} for r in rows]

    def detect_overspending(self, month_num: str) -> List[Dict[str, Any]]:
        """
        Tool: Compares spending against category budget limits.
        """
        categorized = self.categorize_transactions(month_num)
        overspend_alerts = []
        
        for cat_info in categorized:
            category = cat_info["category"]
            spent = cat_info["spent"]
            threshold = self.budget_thresholds.get(category, 999999.0)
            
            if spent > threshold:
                excess = spent - threshold
                pct = (excess / threshold) * 100
                overspend_alerts.append({
                    "category": category,
                    "spent": spent,
                    "threshold": threshold,
                    "excess": round(excess, 2),
                    "overspend_pct": round(pct, 1)
                })
        return overspend_alerts

    def detect_recurring_payments(self) -> List[Dict[str, Any]]:
        """
        Tool: Identifies recurring monthly payments (e.g. rent, bills, subscriptions)
        using SQL aggregations across active months.
        """
        conn = get_connection()
        cursor = conn.cursor()
        
        query = """
            SELECT description, category, AVG(ABS(amount)) as avg_amount, COUNT(DISTINCT strftime('%m', date)) as months_active
            FROM transactions
            WHERE amount < 0
            GROUP BY description, category
            HAVING months_active >= 3
            ORDER BY avg_amount DESC
        """
        cursor.execute(query)
        rows = cursor.fetchall()
        conn.close()
        
        return [{
            "description": r[0],
            "category": r[1],
            "avg_monthly_cost": round(r[2], 2),
            "frequency_months": r[3]
        } for r in rows]

    def search_transactions(self, keyword: str) -> List[Dict[str, Any]]:
        """
        Tool: Searches transaction descriptions or categories for a specific keyword.
        """
        conn = get_connection()
        cursor = conn.cursor()
        
        query = """
            SELECT date, description, amount, category, transaction_type
            FROM transactions
            WHERE description LIKE ? OR category LIKE ?
            ORDER BY date DESC
        """
        search_term = f"%{keyword}%"
        cursor.execute(query, (search_term, search_term))
        rows = cursor.fetchall()
        conn.close()
        
        return [{
            "date": r[0],
            "description": r[1],
            "amount": r[2],
            "category": r[3],
            "type": r[4]
        } for r in rows]

    def format_report(self, analysis: Dict[str, Any]) -> str:
        """Format the SQL analysis results into a readable markdown report."""
        month_name = analysis["target_month_name"]
        lines = []
        
        lines.append(f"📊 **SPENDING ANALYSIS REPORT — {month_name.upper()} 2026**")
        lines.append("="*45)
        
        # Monthly aggregates
        monthly = analysis["monthly_totals"]
        if month_name in monthly:
            m = monthly[month_name]
            lines.append(f"💰 **Monthly Cash Flow Summary:**")
            lines.append(f"  • Income:       ₹{m['income']:,.2f}")
            lines.append(f"  • Expenses:     ₹{m['expenses']:,.2f}")
            lines.append(f"  • Net Savings:  ₹{m['savings_amount']:,.2f} ({m['savings_rate_pct']}% savings rate)")
        
        lines.append("\n🏆 **Category Spend Breakdown:**")
        for cat in analysis["categorized"]:
            bar_len = min(int(cat["spent"] / 1000), 15)
            bar = "█" * bar_len + "░" * (15 - bar_len)
            lines.append(f"  • {cat['category']:<15} ₹{cat['spent']:>9,.2f}  {bar} ({cat['count']} txns)")
            
        # Overspending
        lines.append("\n⚠️ **Budget Threshold Auditing:**")
        if analysis["overspending"]:
            for o in analysis["overspending"]:
                lines.append(f"  • [OVER BUDGET] {o['category']}: Spent ₹{o['spent']:,.2f} vs Budget ₹{o['threshold']:,.2f} (+₹{o['excess']:,.2f}, +{o['overspend_pct']}%)")
        else:
            lines.append("  • ✅ All expense categories are within designated budget limits.")
            
        # Recurring Subscriptions
        lines.append("\n💳 **Recurring Payments Audit:**")
        rec_list = [r for r in analysis["recurring"] if r["category"] in ["Entertainment", "Bills"] or "Subscription" in r["description"]]
        for r in rec_list[:5]:
            lines.append(f"  • {r['description']:<30} | Avg Cost: ₹{r['avg_monthly_cost']:>8,.2f}/month")
            
        return "\n".join(lines)
