# 💳 Agentic AI Personal Finance Advisor
**Thoughtscrest Assessment — Part B | Retail Banking Domain**

---

## 🏗️ Architecture Overview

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

## 🤖 Agent Details

### 1. Planner Agent (Orchestrator)
- **Pattern**: Hierarchical / Supervisor Agent
- **Routing**: Keyword-based intent detection → routes to 1-3 agents
- **Memory**: Caches spending analysis to avoid redundant computation
- **Output**: Aggregated, formatted final response

### 2. Spending Analysis Agent ⭐ (Primary Deep Agent)
- **5 Tool/Function calls** demonstrating function-calling pattern:
  1. `categorize_transactions` — Groups by category/month
  2. `calculate_monthly_totals` — Income/expense/net per month
  3. `find_top_categories` — Top 5 spending categories
  4. `detect_overspending` — Budget threshold breach detection
  5. `calculate_savings_rate` — Savings % calculation
- **Reasoning Flow**: Sequential pipeline with structured output
- **In Production**: Each tool maps to a microservice API call

### 3. Recommendation Agent
- **Pattern**: Rule-based reasoning on structured analysis
- **Triggers**: Savings rate < 20%, overspending, investment opportunity
- **Output**: Numbered, actionable personalized advice

### 4. Alerting Agent
- **Pattern**: Proactive monitoring + threshold rules
- **Checks**: Budget ≥90%, MoM spikes >30%, subscription accumulation
- **Output**: Real-time alert messages with severity indicators

---

## 🧠 Key AI Engineering Concepts Demonstrated

| Concept | Implementation |
|---|---|
| Multi-agent architecture | 4 specialized agents with distinct roles |
| Agent orchestration | PlannerAgent routes, aggregates, manages flow |
| Autonomous reasoning | Intent detection → dynamic agent selection |
| Tool/function calling | 5 modular tools in SpendingAnalysisAgent |
| Basic memory handling | ConversationMemory with caching + history |
| Personalized recommendations | Rule-based analysis on financial patterns |
| Conversational interaction | Multi-turn CLI loop with context |

---

## 📁 Project Structure

```
finance_advisor/
├── main.py                         # Entry point / Interactive CLI
├── verify_advisor.py               # Automated verification script
├── PROJECT_EXPLANATION.md          # Architectural factor explanation
├── agents/
│   ├── planner.py                  # Orchestrator agent (Supervisor)
│   ├── spending_analysis.py        # Deep agent running SQL (PRIMARY)
│   ├── recommendation.py           # Advice/SIP generation rules
│   └── alerting.py                 # Proactive threshold alerts
├── data/
│   ├── db_manager.py               # Seed data & SQLite management
│   ├── banking_transactions.csv    # Kaggle-modeled mock ledger CSV
│   ├── finance.db                  # Local SQLite database file
│   └── mock_transactions.py        # Legacy static data fallback
└── memory/
    └── conversation_memory.py      # Multi-turn context & caching memory
```

---

## 🚀 Running the Prototype

```bash
# 1. Run the interactive CLI session:
python main.py

# 2. Run the automated multi-turn verification flow:
python verify_advisor.py
```

For a detailed walkthrough of how this prototype satisfies the assessment's engineering criteria (Multi-agent architecture, Orchestration, ReAct reasoning, Tool calling, and Context memory), please refer to:
👉 **[PROJECT_EXPLANATION.md](file:///C:/Users/navee/Downloads/Thoughtcrest_1b/finance_advisor_prototype/finance_advisor/PROJECT_EXPLANATION.md)**

---

*Built for Thoughtscrest Software Assessment | Mithun Barath | June 2026*
