# 💳 Personal Finance Advisor Agent: Architecture & Concept Demonstration

This document explains how the prototype implements the core architectural expectations of the Retail Banking Personal Finance Advisor. It maps the requested demonstration factors directly to the codebase.

---

## 🏗️ System Architecture Diagram

```mermaid
graph TD
    %% Styling
    classDef supervisor fill:#4f46e5,stroke:#312e81,stroke-width:2px,color:#fff;
    classDef worker fill:#0ea5e9,stroke:#0369a1,stroke-width:2px,color:#fff;
    classDef database fill:#10b981,stroke:#047857,stroke-width:2px,color:#fff;
    classDef memory fill:#f59e0b,stroke:#b45309,stroke-width:2px,color:#fff;
    classDef client fill:#6b7280,stroke:#374151,stroke-width:2px,color:#fff;

    %% Nodes
    User([🧑 User Query]):::client
    
    subgraph supervisor_layer["Supervisor Layer"]
        Planner[🎯 Planner Agent]:::supervisor
    end
    
    subgraph memory_layer["Memory Layer"]
        Mem[(🧠 Conversation Memory)]:::memory
        Cache[(♻️ Context Cache)]:::memory
    end

    subgraph worker_layer["Worker Layer"]
        Spending[📊 Spending Analysis Agent]:::worker
        Alerting[🚨 Alerting Agent]:::worker
        Recommend[💬 Recommendation Agent]:::worker
    end

    subgraph data_layer["Data Layer"]
        DB[(🗄️ SQLite Database)]:::database
        CSV[📄 banking_transactions.csv]:::database
    end

    %% Interactions
    User -->|1. Natural Language Query| Planner
    Planner <-->|2. Log Turns & Check Context| Mem
    Planner <-->|3. Read/Write Analysis| Cache
    
    Planner -->|4. targeted search / analyze| Spending
    Planner -->|6. check alerts| Alerting
    Planner -->|7. generate advice| Recommend
    
    %% Worker tools & SQL
    Spending -->|5. SQL Queries| DB
    Alerting -->|SQL Queries| DB
    DB <---|Loads Seed Data| CSV
    
    %% Output
    Spending -.->|Structured Analysis Output| Recommend
    
    Recommend -->|Formatted Advice| Planner
    Spending -->|Formatted Report| Planner
    Alerting -->|Formatted Warnings| Planner
    
    Planner -->|8. Aggregated Response| User
```

---

## 1. Multi-Agent Architecture
The system is designed with a **Hierarchical (Supervisor-Worker) Multi-Agent Architecture** containing four specialized agents. Each agent has a single responsibility and maintains high cohesion:

* **Planner Agent (Supervisor/Orchestrator):** Coordinates the execution. It acts as the gatekeeper, deciding which specialized agents need to run, passing parameters between them, and merging their outputs into a unified response.
* **Spending Analysis Agent (Worker/Deep Agent):** Responsible for deep quantitative analysis of transaction records. It queries the simulated banking ledger and categorizes spending patterns.
* **Alerting Agent (Worker):** Continuously monitors the customer's financial health, auditing budget overruns, monthly spikes, and subscription accumulations.
* **Recommendation Agent (Worker):** Analyzes spending analytics and generates personalized, actionable financial advice (e.g. SIP recommendations, savings allocation plans).

*Code references:* 
* Supervisor: [planner.py](file:///C:/Users/navee/Downloads/Thoughtcrest_1b/finance_advisor_prototype/finance_advisor/agents/planner.py)
* Workers: [spending_analysis.py](file:///C:/Users/navee/Downloads/Thoughtcrest_1b/finance_advisor_prototype/finance_advisor/agents/spending_analysis.py), [alerting.py](file:///C:/Users/navee/Downloads/Thoughtcrest_1b/finance_advisor_prototype/finance_advisor/agents/alerting.py), and [recommendation.py](file:///C:/Users/navee/Downloads/Thoughtcrest_1b/finance_advisor_prototype/finance_advisor/agents/recommendation.py).

---

## 2. Agent Orchestration
Orchestration is managed dynamically by the `PlannerAgent` acting as a centralized router. Rather than executing a static, hardcoded pipeline, the supervisor orchestrates worker execution based on **user intent and active context**:

1. **Intent and Parameter Routing:** The planner parses the query to determine target agents and parameters (e.g., if a user asks only about alerts, the planner executes only the `AlertingAgent`).
2. **Context Passing:** The planner retrieves active focus parameters (e.g., the target month) from shared session memory and passes them to downstream worker agents.
3. **Data Dependency Management:** The `RecommendationAgent` depends on the output of the `SpendingAnalysisAgent`. The planner manages this by first invoking the spending analysis, caching the output in memory, and then passing the structured results to the recommendation engine.

*Code reference:* [planner.py:process()](file:///C:/Users/navee/Downloads/Thoughtcrest_1b/finance_advisor_prototype/finance_advisor/agents/planner.py#L87-L151)

---

## 3. Autonomous Reasoning
Reasoning is demonstrated in two ways:
* **Supervisor Routing Reasoner:** In `PlannerAgent`, the system uses keywords and semantic cues to extract the user's intent. It extracts entities like target months or merchant names. If the user asks a follow-up query like *"Do I have any alerts?"* without specifying a month, the system reasons from context memory that they are referring to the month discussed in the previous turn.
* **Agent ReAct Loop (Thought-Action-Observation):** In `SpendingAnalysisAgent`, the agent executes an internal reasoning trace. Before making calls to the database, it logs a **Thought** explaining its analytical path. It then executes an **Action** (calling a database tool) and logs the **Observation** (analyzing the SQL return set) before concluding. This mimics a ReAct reasoning agent:
  ```
  Thought: I need to analyze spending details for June. I will calculate monthly summaries...
  Action: Call tool 'calculate_monthly_totals'
  Observation: June income: ₹85,000.00, Expenses: ₹62,492.00, Net: ₹22,508.00 (26.5% savings rate)
  ...
  Thought: Analysis complete. I have all the database insights needed to format the report.
  ```

*Code reference:* [spending_analysis.py:analyze()](file:///C:/Users/navee/Downloads/Thoughtcrest_1b/finance_advisor_prototype/finance_advisor/agents/spending_analysis.py#L52-L91)

---

## 4. Tool / Function Calling
The `SpendingAnalysisAgent` exposes 6 modular, SQLite-backed tools that represent production-level banking API integrations:

1. `categorize_transactions(month_num)`: Queries and aggregates expenses grouped by category for a specific month.
2. `calculate_monthly_totals()`: Calculates monthly cash flow totals (Income, Expenses, Net, and Savings Rate).
3. `find_top_categories(month_num, limit)`: Identifies the highest spending categories.
4. `detect_overspending(month_num)`: Flags categories that have exceeded budget thresholds.
5. `detect_recurring_payments()`: Automatically identifies repeating transactions (e.g., subscriptions, rent, utility bills) by aggregating occurrences across active months.
6. `search_transactions(keyword)`: Allows targeted keyword searches across transaction descriptions and merchant names.

The agent decides which tool to call based on the orchestration parameters passed by the planner.

*Code reference:* [spending_analysis.py:93-193](file:///C:/Users/navee/Downloads/Thoughtcrest_1b/finance_advisor_prototype/finance_advisor/agents/spending_analysis.py#L93-L193)

---

## 5. Basic Memory Handling
Session state is preserved across multiple interaction turns by `ConversationMemory`:

* **Log Persistance:** It saves raw user queries and final assistant answers to compile a chronological turn-history.
* **Context Preservation (Parameter Focus):** It tracks active session parameters (e.g. `current_month_focus`). If the user sets the focus to a month in turn 1 ("Analyze May"), memory stores that state. In turn 2, if the user asks "Show my alerts", the memory recalls that the active focus is "May", steering downstream SQL queries to May data instead of defaulting to June.
* **Query Caching:** To simulate high-performance database design, analytical summaries are cached in `financial_context` (e.g., `spending_summary_June`). If a follow-up query is routed to the spending agent for the same month, the Planner retrieves it from memory instead of executing duplicate SQL database queries.

*Code reference:* [conversation_memory.py](file:///C:/Users/navee/Downloads/Thoughtcrest_1b/finance_advisor_prototype/finance_advisor/memory/conversation_memory.py)

---

## 6. Personalized Recommendation Generation
Personalized, high-fidelity recommendations are generated by the `RecommendationAgent` analyzing the structured results of the SQL query tools:

* **Savings Optimization:** It evaluates the monthly savings rate. If it falls below the 20% benchmark, it computes the exact budget deficit relative to their income and recommends a proportional increase in their auto-SIP mutual fund.
* **Targeted Budget Advice:** Rather than general tips, it checks for overspending in specific categories (e.g., Food, Shopping) and gives practical remediation advice tailored to those categories (like the 48-hour cart cool-down rule).
* **Asset Allocation:** Based on the client's actual savings surplus, it advises on a structured capital split (e.g. 50% equity funds, 30% liquid debt funds, 20% cash buffers).

*Code reference:* [recommendation.py](file:///C:/Users/navee/Downloads/Thoughtcrest_1b/finance_advisor_prototype/finance_advisor/agents/recommendation.py)

---

## 7. Conversational Interaction
The conversational experience is implemented in the `main.py` command-line loop. It simulates a natural, multi-turn chat experience:

* **Startup Initialization:** The program automatically builds and indexes the database on start, ensuring a seamless setup.
* **Smart Prompting:** Provides suggestions for retail banking queries to guide user interaction.
* **Context Logging:** Appends a small visual summary trace at the bottom of responses showing active memory tracking (e.g. `[Session summary: 3 turns | Focus Month: May]`) to confirm to the user (and evaluators) that context is being remembered.
* **Robust Error Boundaries:** Catches user interrupts gracefully and wraps database queries in try-except blocks to prevent crashes.

*Code reference:* [main.py](file:///C:/Users/navee/Downloads/Thoughtcrest_1b/finance_advisor_prototype/finance_advisor/main.py)
