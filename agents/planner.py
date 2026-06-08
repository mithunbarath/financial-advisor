"""
Planner Agent — System Orchestrator
=====================================
Acts as the supervisor that detects intent, extracts entities, 
manages context caching, and coordinates agent responses.
"""

from typing import List, Dict, Any
import re
from agents.spending_analysis import SpendingAnalysisAgent
from agents.recommendation import RecommendationAgent
from agents.alerting import AlertingAgent
from memory.conversation_memory import ConversationMemory


class PlannerAgent:
    """
    Supervisor agent coordinating routing, entity extraction, and memory caching.
    """

    def __init__(self, spending_agent: SpendingAnalysisAgent,
                 recommendation_agent: RecommendationAgent,
                 alerting_agent: AlertingAgent,
                 memory: ConversationMemory):
        
        self.name = "PlannerAgent"
        self.spending_agent = spending_agent
        self.recommendation_agent = recommendation_agent
        self.alerting_agent = alerting_agent
        self.memory = memory

        # Intent map based on keywords
        self.intent_map = {
            "spending": ["spending"],
            "analysis": ["spending"],
            "analyze": ["spending"],
            "how much": ["spending"],
            "categories": ["spending"],
            "trends": ["spending"],
            "advice": ["spending", "recommendation"],
            "improve": ["spending", "recommendation"],
            "suggest": ["spending", "recommendation"],
            "recommend": ["spending", "recommendation"],
            "save": ["spending", "recommendation"],
            "savings": ["spending", "recommendation"],
            "invest": ["spending", "recommendation"],
            "alert": ["alerting"],
            "warning": ["alerting"],
            "budget": ["alerting"],
            "exceed": ["alerting"],
            "over": ["alerting"],
            "recurring": ["spending"],
            "subscription": ["spending", "alerting"],
            "search": ["search"],
            "find": ["search"],
            "show": ["search"]
        }
        
        # Recognized merchants to support targeted transaction searches
        self.merchants = [
            "swiggy", "zomato", "uber", "ola", "netflix", "spotify", 
            "amazon", "flipkart", "myntra", "bescom", "jio", "airtel"
        ]

    def _detect_intent_and_entities(self, query: str) -> Dict[str, Any]:
        """
        Extracts target month, search keywords, and agent routing list from the query.
        """
        query_lower = query.lower()
        agents_needed = set()
        
        # Check for explicit keywords
        for keyword, agents in self.intent_map.items():
            if keyword in query_lower:
                for agent in agents:
                    agents_needed.add(agent)
                    
        # Check if user is referencing a specific merchant (triggers search agent path)
        search_keyword = None
        for m in self.merchants:
            if m in query_lower:
                agents_needed.add("search")
                search_keyword = m
                break
                
        # Default: if no specific intent matches, execute full suite
        if not agents_needed:
            agents_needed = {"spending", "recommendation", "alerting"}
            
        return {
            "agents": list(agents_needed),
            "search_keyword": search_keyword
        }

    def process(self, user_query: str, transactions: List[Dict] = None) -> str:
        """
        Orchestration lifecycle:
        1. Context recall (Memory retrieval)
        2. Intent routing & Entity extraction
        3. Agent execution (with Caching)
        4. Response formatting & session storage
        """
        print(f"\n🎯 [{self.name}] Orchestrating workflow for query: '{user_query}'")
        
        # 1. Update Conversation Memory with user's query
        self.memory.add_turn("user", user_query)
        
        # 2. Extract intent and parameters
        analysis_context = self._detect_intent_and_entities(user_query)
        agents_to_run = analysis_context["agents"]
        search_keyword = analysis_context["search_keyword"]
        
        # Check for target month to update memory focus
        target_month = None
        for month in ["january", "february", "march", "april", "may", "june"]:
            if month in user_query.lower():
                target_month = month.capitalize()
                self.memory.update_financial_context("current_month_focus", target_month)
                break
                
        # Recall month focus from memory if it wasn't specified in the query
        if not target_month:
            target_month = self.memory.get_financial_context("current_month_focus")
            if target_month:
                print(f"  [{self.name}] 🧠 Context recalled: Continuing focus on {target_month}")
                # Append month to query internally to steer spending analysis
                user_query = f"{user_query} for {target_month}"

        # 3. Execution Pipeline
        response_parts = []
        
        # Special Path: Transaction Search
        if "search" in agents_to_run and search_keyword:
            print(f"  [{self.name}] 🔍 Routing to transaction search for '{search_keyword}'")
            results = self.spending_agent.search_transactions(search_keyword)
            
            if results:
                response = f"🔍 **Found {len(results)} transactions matching '{search_keyword.capitalize()}':**\n\n"
                for r in results[:10]: # Limit to top 10 for display
                    sign = "-" if r["amount"] < 0 else "+"
                    response += f"  • `{r['date']}` | {r['description']:<30} | {sign}₹{abs(r['amount']):,.2f} ({r['category']})\n"
                if len(results) > 10:
                    response += f"\n*...and {len(results) - 10} more transactions.*"
                response_parts.append(response)
            else:
                response_parts.append(f"🔍 I couldn't find any transaction matches for '{search_keyword.capitalize()}' in your records.")
            
        else:
            # Standard Path: Run Spending, Alerts, and Recommendations
            analysis = None
            
            # Run Spending Analysis (if required)
            if "spending" in agents_to_run or "recommendation" in agents_to_run:
                # Use query caching to avoid redundant SQLite queries if the focus hasn't changed
                cache_key = f"spending_summary_{target_month or 'June'}"
                cached = self.memory.get_financial_context(cache_key)
                
                if cached:
                    print(f"  [{self.name}] ♻️  Using cached analysis for {target_month or 'June'}")
                    analysis = cached
                else:
                    analysis = self.spending_agent.analyze(user_query)
                    self.memory.update_financial_context(cache_key, analysis)
                    
            if "spending" in agents_to_run and analysis:
                report = self.spending_agent.format_report(analysis)
                response_parts.append(report)
                
            if "recommendation" in agents_to_run and analysis:
                recommendations = self.recommendation_agent.generate(analysis)
                response_parts.append(recommendations)
                
            if "alerting" in agents_to_run:
                # Alerting agent runs dynamically
                alerts = self.alerting_agent.check_alerts(target_month or "June")
                formatted_alerts = self.alerting_agent.format_alerts(alerts)
                response_parts.append(formatted_alerts)

        # 4. Construct final response
        if response_parts:
            final_response = "\n─────────────────────────────────────────────\n".join(response_parts)
        else:
            final_response = "I'm not sure how to handle that query. Try asking about your spending, budget alerts, or recommendations for a specific month (e.g., 'Analyze my May spending')."
            
        # Add memory context note for multi-turn validation
        if self.memory.turn_count > 2:
            session_summary = self.memory.get_summary()
            final_response += f"\n\n💭 *[Session summary: {session_summary}]*"
            
        # Record turn in memory
        self.memory.add_turn("assistant", final_response[:200] + "...")
        
        return final_response
