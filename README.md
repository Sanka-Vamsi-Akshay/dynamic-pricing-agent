# Dynamic Pricing Agent

A competitor-aware pricing agent for D2C brands, built using Python,
LangGraph, SQLite, and Streamlit.

## Live Demo

[![Open in Streamlit](https://static.streamlit.io/badges/streamlit_badge_black_white.svg)](https://dynamic-competitor-price-matching-agent.streamlit.app/)

**Live Application:** https://dynamic-competitor-price-matching-agent.streamlit.app/

**GitHub Repository:** https://github.com/Sanka-Vamsi-Akshay/dynamic-pricing-agent

The application is deployed on Streamlit Community Cloud.
No local installation is required to explore the live demo.

## Problem Statement

D2C brands lose sales to quick-commerce and marketplace rivals
when their pricing is not updated against competitor discounts.
Price managers cannot manually track hundreds of fast-moving
SKUs across multiple retail platforms simultaneously.

## Target Users

- D2C pricing analysts
- Category managers

## Solution

The Dynamic Pricing Agent retrieves competitor pricing and stock
availability from mock retail feeds, evaluates financial constraints,
and generates explainable pricing recommendations.

The agent recommends whether to match, undercut, or maintain the
current selling price while protecting the minimum floor price
and target profit margin.

Every pricing decision is recorded in a SQLite database along
with its justification, financial impact, and competitor snapshots.

## Key Features

- Product selection using SKU
- Configurable current selling price
- Minimum floor price protection
- Target margin validation
- Mock competitor price and stock retrieval
- Automated pricing strategy selection
- Financial margin variance reporting
- Structured JSON pricing action payload
- SQLite pricing history and audit logging
- Interactive Streamlit dashboard
- JSON action payload and CSV history downloads

## Extra Credit Features

### Shipping-Aware Pricing

The agent considers competitor shipping fees before comparing
effective selling prices.

Effective Competitor Price = Listed Price + Shipping Fee

### Competitor Stock Alerts

The agent compares previous and current competitor stock
availability to detect out-of-stock events.

When a competitor becomes unavailable, the agent evaluates
a temporary price increase while respecting financial constraints
and remaining competitive against available competitors.

Duplicate stock alerts are prevented.

## Technology Stack

| Technology | Purpose |
|---|---|
| Python | Core application and pricing logic |
| LangGraph | Agent workflow orchestration |
| Streamlit | Interactive user interface |
| SQLite | Pricing history and audit persistence |
| pandas | Data presentation and CSV reporting |
| JSON | Mock product and competitor feeds |
| pytest | Automated testing |

## Agent Architecture

```mermaid
flowchart TD
    A[Streamlit User Input] --> B[Load Product]
    B --> C[Fetch Competitor Data]
    C --> D[Pricing Decision Engine]
    D --> E[Stock Alert Evaluation]
    E --> F[Generate Action Payload]
    F --> G[Save Audit Log]
    G --> H[Display Results]

    I[Mock JSON Feeds] --> B
    I --> C
    J[(SQLite Database)] --> E
    G --> J
```

The agent uses a deterministic, rule-based LangGraph workflow.
No external LLM API or paid API key is required.

## Pricing Strategies

| Strategy | Description |
|---|---|
| UNDERCUT | Recommend a price ₹1 below the cheapest available competitor when financially safe |
| MATCH | Match the competitor when undercutting would violate financial constraints |
| STAY_FIRM | Maintain the current price when already competitive or when a reduction is unsafe |
| TEMPORARY_INCREASE | Evaluate a safe price increase after a competitor goes out of stock |
| MANUAL_REVIEW | Flag an existing selling price that violates financial constraints |

Out-of-stock competitors are excluded from competitive pricing
calculations.

## Financial Calculations

### Profit per Unit

Profit = Selling Price - Cost Price

### Profit Margin

Margin (%) = ((Selling Price - Cost Price) / Selling Price) × 100

### Minimum Safe Selling Price

Minimum Safe Price = max(Floor Price, Cost Price / (1 - Target Margin / 100))

The minimum safe price is rounded upward to two decimal places.

### Margin Variance

Margin Variance = Recommended Margin - Current Margin

Margin variance is expressed in percentage points.

## Example Pricing Recommendations

The following results use the default mock product and competitor
data.

| SKU | Product | Current Price | Recommended Price | Strategy |
|---|---|---:|---:|---|
| FW001 | Face Wash | ₹500 | ₹449 | UNDERCUT |
| SH002 | Shampoo | ₹350 | ₹350 | STAY_FIRM |
| SP003 | Sunscreen | ₹600 | ₹600 | STAY_FIRM |
| MC004 | Moisturizer | ₹400 | ₹359 | UNDERCUT |
| LB005 | Lip Balm | ₹150 | ₹90 | MATCH |

### Example Financial Impact

For FW001 — Face Wash:

| Metric | Current | Recommended |
|---|---:|---:|
| Selling Price | ₹500 | ₹449 |
| Profit per Unit | ₹200 | ₹149 |
| Profit Margin | 40.00% | 33.18% |

- Price change: -₹51
- Profit variance per unit: -₹51
- Margin variance: -6.82 percentage points
- Minimum floor price: ₹400
- Target margin: 25%

Both financial constraints are satisfied.

### Example Stock Alert Scenario

When Blinkit goes out of stock for FW001:

- Current selling price: ₹449
- Temporary recommended price: ₹469
- Additional profit per unit: ₹20
- Margin improvement: 2.85 percentage points

When Blinkit returns to stock, the agent can recommend reducing
the selling price back to ₹449.

## Project Structure

```text
dynamic-pricing-agent/
├── agent/
│   ├── __init__.py
│   ├── graph.py
│   ├── nodes.py
│   └── state.py
├── data/
│   ├── competitors.json
│   └── products.json
├── database/
│   ├── __init__.py
│   ├── audit_service.py
│   ├── db.py
│   └── schema.sql
├── services/
│   ├── __init__.py
│   ├── action_service.py
│   ├── data_service.py
│   ├── margin_calculator.py
│   ├── pricing_engine.py
│   └── stock_service.py
├── tests/
│   ├── __init__.py
│   ├── test_agent_workflow.py
│   └── test_pricing_engine.py
├── .gitignore
├── app.py
├── requirements.txt
└── README.md
```

## Installation and Setup

Python 3.13 was used to develop and test this project.

Download or clone this repository and open a terminal inside
the project directory.

### 1. Create a Virtual Environment

```bash
python -m venv venv
```

### 2. Activate the Virtual Environment

Windows PowerShell:

```powershell
.\venv\Scripts\Activate.ps1
```

Linux or macOS:

```bash
source venv/bin/activate
```

### 3. Install Dependencies

```bash
python -m pip install -r requirements.txt
```

### 4. Run the Application

```bash
python -m streamlit run app.py
```

Open the application in your browser at:

http://localhost:8501

The SQLite database is automatically initialized when required.
No manual database setup is necessary.

## How to Use

1. Select a product using its SKU.
2. Enter the current selling price.
3. Configure the minimum floor price.
4. Configure the target profit margin.
5. Click Generate Pricing Recommendation.
6. Review the recommended price and decision justification.
7. Inspect competitor prices and stock availability.
8. Review the financial margin report.
9. View or download the JSON action payload.
10. Inspect historical audit records or download pricing history.

## Automated Testing

Run the complete test suite:

```bash
python -m pytest tests/ -v
```

### Test Results

| Test Category | Passed |
|---|---:|
| Pricing Engine and Financial Calculations | 18/18 |
| Agent Workflow and Backend Integration | 12/12 |
| Total | 30/30 |

All 30 automated tests passed during local development.

The tests cover pricing strategies, financial constraints,
shipping fees, stock transitions, temporary price increases,
action payloads, invalid inputs, and SQLite audit persistence.

Integration tests use isolated temporary databases to avoid
modifying application pricing history.

## Audit Logging

Every agent execution records:

- Product SKU
- UTC timestamp
- Current and recommended selling prices
- Pricing strategy and decision justification
- Financial constraints
- Old and new profit margins
- Margin and profit variance
- Competitor price and stock snapshots
- Stock alerts
- Generated action payload

## Scope and Limitations

- This project is a functional proof of concept.
- Competitor data is retrieved from mock JSON feeds rather than
  live marketplace APIs.
- The demonstration dataset contains five products and three
  competitor platforms.
- Pricing recommendations are generated for one target SKU
  per execution.
- Stock transitions are evaluated during agent execution,
  rather than through continuous background monitoring.
- The application generates pricing action payloads but does
  not execute actual marketplace price changes.
- Internal shipping charges are assumed to be zero for price
  parity calculations.
- SQLite history is stored locally and may not persist across
  cloud application restarts or redeployments.

## Conclusion

The Dynamic Pricing Agent demonstrates how automated competitor
monitoring, financial constraints, and explainable pricing rules
can support D2C pricing analysts and category managers.

The application combines structured agent orchestration,
financial safety checks, stock-aware pricing, and auditable
recommendations in a single interactive dashboard.