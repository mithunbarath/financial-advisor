"""
Verification Runner
===================
Simulates an interactive user session and runs standard retail banking scenarios 
to verify SQLite queries, reasoning logs, and multi-turn context memory.
"""

import sys
import os

# Set up paths so we can run from anywhere
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from data.db_manager import init_db
from agents.planner import PlannerAgent
from agents.spending_analysis import SpendingAnalysisAgent
from agents.recommendation import RecommendationAgent
from agents.alerting import AlertingAgent
from memory.conversation_memory import ConversationMemory


def run_verification():
    print("="*70)
    print("🧪 STARTING PERSONAL FINANCE ADVISOR PROTOTYPE VERIFICATION SUITE")
    print("="*70)

    # 1. Initialize Database
    print("\n[Step 1/3] Initializing SQLite database...")
    init_db(force_recreate=True)
    
    # 2. Setup agents
    print("\n[Step 2/3] Initializing agents and shared memory...")
    memory = ConversationMemory()
    spending_agent = SpendingAnalysisAgent()
    recommendation_agent = RecommendationAgent()
    alerting_agent = AlertingAgent()
    planner = PlannerAgent(
        spending_agent=spending_agent,
        recommendation_agent=recommendation_agent,
        alerting_agent=alerting_agent,
        memory=memory
    )
    print("✅ Initialization complete.")

    # 3. Simulate conversations
    print("\n[Step 3/3] Simulating multi-turn conversation flows...")
    
    test_queries = [
        # Scenario A: Spend analysis with category breakdown
        "Analyze my spending for June",
        
        # Scenario B: Target search
        "Show my Swiggy transactions",
        
        # Scenario C: Context-aware month continuation
        "How much did I spend on Food in May?",
        
        # Scenario D: Context memory continuation (querying May budget alerts, should recall May context)
        "Do I have any budget warnings or alerts?",
        
        # Scenario E: Financial advice based on active context
        "Give me financial advice to improve my savings rate"
    ]
    
    for i, query in enumerate(test_queries, 1):
        print(f"\n👉 Query #{i}: \"{query}\"")
        print("-" * 50)
        
        # We process through planner. Planner agent prints its internal trace,
        # SpendingAnalysisAgent prints its ReAct reasoning logs.
        response = planner.process(query)
        
        print("\n💬 Final Advisor Response:")
        print(response)
        print("=" * 70)
        
    print("\n✅ Verification suite executed successfully. All agents routed and responded without exception.")


if __name__ == "__main__":
    run_verification()
