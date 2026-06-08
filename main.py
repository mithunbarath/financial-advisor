"""
Agentic AI Personal Finance Advisor
Retail Banking Domain | Thoughtscrest Assessment
=================================================
Architecture: Multi-Agent System using supervisor orchestration.
"""

import os
import sys

# Ensure the app directories are in Python path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from data.db_manager import init_db
from agents.planner import PlannerAgent
from agents.spending_analysis import SpendingAnalysisAgent
from agents.recommendation import RecommendationAgent
from agents.alerting import AlertingAgent
from memory.conversation_memory import ConversationMemory


def main():
    print("\n" + "="*60)
    print("  💳 Personal Finance Advisor — Agentic AI System")
    print("  Retail Banking Domain | Multi-Agent Orchestration")
    print("="*60 + "\n")

    # Step 1: Initialize Database (mock Kaggle ledger)
    print("⚙️  Initializing Core Banking Ledger Database...")
    try:
        init_db(force_recreate=True)
        print("✅ Database successfully initialized with 6 months of transaction history.\n")
    except Exception as e:
        print(f"❌ Error initializing database: {e}")
        sys.exit(1)

    # Step 2: Initialize Shared Memory and Specialized Agents
    memory = ConversationMemory()
    spending_agent = SpendingAnalysisAgent()
    recommendation_agent = RecommendationAgent()
    alerting_agent = AlertingAgent()
    
    # Step 3: Initialize Planner (Supervisor)
    planner = PlannerAgent(
        spending_agent=spending_agent,
        recommendation_agent=recommendation_agent,
        alerting_agent=alerting_agent,
        memory=memory
    )

    print("🚀 Personal Finance Advisor is ready!")
    print("Customer: Arjun Sharma | Account: HDFC-XXXX-4521\n")
    
    print("💡 Try asking queries like:")
    print("  - 'Analyze my spending for June'")
    print("  - 'How much did I spend on Food in May?'")
    print("  - 'Do I have any budget warnings or alerts?'")
    print("  - 'Search for Swiggy transactions'")
    print("  - 'What about May?' (test multi-turn context recall)")
    print("  - 'Give me financial advice to improve my savings'\n")
    print("Type 'exit' or 'quit' to end the session.")
    print("-"*60)

    # Conversational Loop
    while True:
        try:
            user_input = input("\n🧑 You: ").strip()
        except (KeyboardInterrupt, EOFError):
            print("\n👋 Session ended. Goodbye!")
            break

        if user_input.lower() in ['exit', 'quit', 'bye']:
            print("\n👋 Thank you for using your Personal Finance Advisor. Goodbye!\n")
            break
            
        if not user_input:
            continue

        print("\n🤖 Advisor: Processing query...")
        try:
            response = planner.process(user_input)
            print(f"\n🤖 Advisor:\n{response}")
            print("\n" + "-"*60)
        except Exception as e:
            print(f"\nAdvisor: Sorry, I encountered an error processing that query: {e}")
            import traceback
            traceback.print_exc()


if __name__ == "__main__":
    main()
