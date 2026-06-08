"""
Recommendation Agent
====================
Generates personalized, actionable financial guidance based on 
the structured output of the Spending Analysis Agent.
"""

from typing import Dict, List, Any


class RecommendationAgent:
    """Rule-based reasoning engine for personal finance advice."""

    def __init__(self):
        self.name = "RecommendationAgent"

    def generate(self, analysis: Dict[str, Any], query: str = "") -> str:
        """
        Processes analysis results and outputs prioritized recommendations.
        
        Reasoning Flow:
        1. Evaluate Savings Rate benchmarks
        2. Identify Overspending remediation options
        3. Audit subscription costs
        4. Suggest cash allocation/investment strategies
        """
        print(f"  [{self.name}] 💡 Formulating personalized advisor recommendations...")
        
        recommendations = []
        month_name = analysis.get("target_month_name", "June")
        savings = analysis.get("monthly_totals", {}).get(month_name, {})
        overspending = analysis.get("overspending", [])
        recurring = analysis.get("recurring", [])
        
        # 1. Savings Rate Analysis
        if savings:
            rate = savings.get("savings_rate_pct", 0)
            amount = savings.get("savings_amount", 0)
            income = savings.get("income", 0)
            
            if rate < 20.0:
                recommended_savings = int(income * 0.20)
                sip_shortfall = recommended_savings - 10000  # Assume 10k is current SIP
                sip_suggestion = f" Consider starting or increasing an auto-SIP by ₹{max(sip_shortfall, 2000):,.0f}/month to automate your savings." if sip_shortfall > 0 else ""
                recommendations.append(
                    f"📈 **Boost Your Savings Rate:** In {month_name}, your savings rate was {rate}% "
                    f"(₹{amount:,.2f} saved). The standard personal finance benchmark is 20-30%.{sip_suggestion}"
                )
            else:
                recommendations.append(
                    f"✅ **Excellent Savings Rate:** You saved {rate}% (₹{amount:,.2f}) of your income in {month_name}. "
                    f"Since your savings rate is healthy, consider moving this surplus from your savings account "
                    f"into a low-cost Nifty 50 Index Fund or ELSS (tax-saver) to protect it from inflation."
                )

        # 2. Category-Specific Overspending Advice
        for o in overspending:
            cat = o["category"]
            excess = o["excess"]
            pct = o["overspend_pct"]
            
            if cat == "Food":
                recommendations.append(
                    f"🍔 **Optimize Dining Expenses:** You exceeded your Food budget by ₹{excess:,.2f} (+{pct}%). "
                    f"Reducing Swiggy/Zomato delivery orders by just 2 times a week and opting for home cooking "
                    f"can easily save ₹2,000 - ₹3,000 per month."
                )
            elif cat == "Shopping":
                recommendations.append(
                    f"🛍️ **Combat Impulse Shopping:** Your Shopping category is ₹{excess:,.2f} over budget. "
                    f"Implement a **48-hour cool-down rule**: leave non-essential items in your cart for 48 hours "
                    f"before purchasing. This simple delay reduces impulse buying by up to 60%."
                )
            elif cat == "Entertainment":
                recommendations.append(
                    f"🎬 **Streamline Subscriptions:** Entertainment is over limit by ₹{excess:,.2f}. "
                    f"Audit active video/music platforms and temporarily pause the ones you haven't used in the past 30 days."
                )
            elif cat == "Travel":
                recommendations.append(
                    f"🚗 **Carpool or Public Transport:** Travel budget is exceeded. "
                    f"Consider taking the metro or carpooling for daily commutes on peak traffic days to cut ride-hailing app fares."
                )

        # 3. Subscription Optimization
        subs = [r for r in recurring if r["category"] == "Entertainment" or "Subscription" in r["description"]]
        if len(subs) >= 3:
            total_cost = sum(s["avg_monthly_cost"] for s in subs)
            recommendations.append(
                f"💳 **Subscription Consolidation:** We identified {len(subs)} monthly subscriptions costing "
                f"₹{total_cost:,.2f}/month. Check if you can consolidate family plans or switch to annual billings "
                f"which typically save 15-20% on subscription costs."
            )

        # 4. Investment Planning Allocation
        if savings and savings.get("savings_amount", 0) > 15000:
            saved = savings["savings_amount"]
            recommendations.append(
                f"💰 **Smart Allocation Plan:** Out of the ₹{saved:,.2f} saved this month, we recommend: \n"
                f"    • **₹{saved*0.5:,.0f} (50%)** -> Equity Mutual Funds (for long-term wealth compounding)\n"
                f"    • **₹{saved*0.3:,.0f} (30%)** -> Liquid Fund / FD (for emergency buffer preservation)\n"
                f"    • **₹{saved*0.2:,.0f} (20%)** -> Keep in HDFC Savings Account (as transactional buffer)"
            )

        # Fallback if everything is perfect
        if not recommendations:
            recommendations.append("Your financial habits look perfect! Maintain this cash flow structure and reinvest returns.")

        # Formatting response
        result = "💬 **PERSONALIZED FINANCIAL RECOMMENDATIONS**\n\n"
        for i, rec in enumerate(recommendations, 1):
            result += f"{i}. {rec}\n\n"
            
        return result
