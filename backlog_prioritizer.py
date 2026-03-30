"""
Agentic AI Backlog Prioritization Tool
=======================================
Uses an LLM to analyze and prioritize product backlog items
based on customer value, business impact, effort, and risk.

Author: Jayati Chaudhury
"""

import anthropic
import json
import csv
import os
from datetime import datetime


# ── Sample backlog (replace with your own or load from JSON file) ──────────────
SAMPLE_BACKLOG = [
    {
        "id": "US-001",
        "title": "Enable single sign-on (SSO) for enterprise customers",
        "description": "As an enterprise admin, I want SSO so that my team can log in with company credentials.",
        "type": "Feature"
    },
    {
        "id": "US-002",
        "title": "Add bulk order upload via CSV",
        "description": "As a B2B buyer, I want to upload a CSV of SKUs and quantities to place large orders quickly.",
        "type": "Feature"
    },
    {
        "id": "US-003",
        "title": "Fix checkout crash on Android 12 devices",
        "description": "App crashes during payment confirmation step on Android 12. Affects ~15% of Android users.",
        "type": "Bug"
    },
    {
        "id": "US-004",
        "title": "Product recommendation engine on homepage",
        "description": "As a shopper, I want personalized product recommendations so I discover relevant items faster.",
        "type": "Feature"
    },
    {
        "id": "US-005",
        "title": "Real-time order tracking on mobile",
        "description": "As a customer, I want live delivery tracking in the app so I know when my order will arrive.",
        "type": "Feature"
    },
    {
        "id": "US-006",
        "title": "Refactor legacy payment gateway integration",
        "description": "Current payment integration uses deprecated APIs. Needs modernization to prevent future failures.",
        "type": "Technical Debt"
    },
    {
        "id": "US-007",
        "title": "Add Arabic language support",
        "description": "Localize the app and web portal for Arabic-speaking users in the Middle East market.",
        "type": "Feature"
    },
    {
        "id": "US-008",
        "title": "Admin dashboard: export orders to Excel",
        "description": "As an operations manager, I want to export order data to Excel for reporting.",
        "type": "Feature"
    },
]


def build_prioritization_prompt(backlog_items: list) -> str:
    """Build the structured prompt for the LLM."""
    items_text = json.dumps(backlog_items, indent=2)

    return f"""You are an experienced Product Manager helping prioritize a product backlog.

Analyze each backlog item below and score it across four dimensions:

1. **Customer Value** (0-10): How directly and urgently does this address a real customer pain point?
2. **Business Impact** (0-10): Revenue potential, customer retention, competitive advantage, or strategic value.
3. **Effort** (0-10): Inverse score — 10 means low effort (quick win), 1 means very high effort.
4. **Risk** (0-10): Inverse score — 10 means low risk, 1 means high risk or many dependencies.

Weights: Customer Value = 40%, Business Impact = 30%, Effort = 20%, Risk = 10%

Composite Score = (CustomerValue × 0.4) + (BusinessImpact × 0.3) + (Effort × 0.2) + (Risk × 0.1)

Return your response as a valid JSON array only — no preamble, no explanation outside the JSON.

Format:
[
  {{
    "id": "US-XXX",
    "title": "...",
    "customer_value": <0-10>,
    "business_impact": <0-10>,
    "effort_score": <0-10>,
    "risk_score": <0-10>,
    "composite_score": <calculated to 2 decimal places>,
    "priority_label": "Critical | High | Medium | Low",
    "rationale": "<2-3 sentence plain English explanation of why this is ranked here>"
  }}
]

Sort the array by composite_score descending (highest priority first).

Backlog items to analyze:
{items_text}"""


def call_llm(prompt: str) -> str:
    """Call the Anthropic API and return the response text."""
    client = anthropic.Anthropic(api_key=os.environ.get("ANTHROPIC_API_KEY"))

    message = client.messages.create(
        model="claude-sonnet-4-20250514",
        max_tokens=4096,
        messages=[
            {"role": "user", "content": prompt}
        ]
    )
    return message.content[0].text


def parse_response(response_text: str) -> list:
    """Parse the JSON response from the LLM."""
    # Strip markdown code fences if present
    clean = response_text.strip()
    if clean.startswith("```"):
        clean = clean.split("```")[1]
        if clean.startswith("json"):
            clean = clean[4:]
    return json.loads(clean.strip())


def print_prioritized_backlog(items: list):
    """Print a formatted table to the console."""
    print("\n" + "="*90)
    print("  PRIORITIZED PRODUCT BACKLOG")
    print(f"  Generated: {datetime.now().strftime('%Y-%m-%d %H:%M')}")
    print("="*90)

    print(f"\n{'Rank':<5} {'ID':<8} {'Priority':<10} {'Score':<7} {'Title':<45}")
    print("-"*90)

    for rank, item in enumerate(items, 1):
        print(
            f"{rank:<5} "
            f"{item['id']:<8} "
            f"{item['priority_label']:<10} "
            f"{item['composite_score']:<7} "
            f"{item['title'][:44]:<45}"
        )

    print("\n" + "-"*90)
    print("\n📋 DETAILED RATIONALE\n")
    for rank, item in enumerate(items, 1):
        print(f"#{rank} [{item['id']}] {item['title']}")
        print(f"   Scores — Customer Value: {item['customer_value']} | "
              f"Business Impact: {item['business_impact']} | "
              f"Effort: {item['effort_score']} | "
              f"Risk: {item['risk_score']} | "
              f"Composite: {item['composite_score']}")
        print(f"   💡 {item['rationale']}")
        print()


def save_to_csv(items: list, output_path: str = "output/prioritized_backlog.csv"):
    """Save the prioritized backlog to a CSV file."""
    os.makedirs(os.path.dirname(output_path), exist_ok=True)

    fieldnames = [
        "rank", "id", "title", "priority_label", "composite_score",
        "customer_value", "business_impact", "effort_score", "risk_score", "rationale"
    ]

    with open(output_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        for rank, item in enumerate(items, 1):
            row = {"rank": rank, **item}
            writer.writerow({k: row.get(k, "") for k in fieldnames})

    print(f"✅ CSV saved to: {output_path}")


def load_backlog_from_file(filepath: str) -> list:
    """Load backlog from a JSON file."""
    with open(filepath, "r", encoding="utf-8") as f:
        return json.load(f)


def main():
    print("🤖 Agentic AI Backlog Prioritization Tool")
    print("------------------------------------------")

    # Load backlog — use file if provided, else use sample
    backlog_file = "sample_backlog.json"
    if os.path.exists(backlog_file):
        print(f"📂 Loading backlog from {backlog_file}...")
        backlog = load_backlog_from_file(backlog_file)
    else:
        print("📋 Using sample backlog (8 items)...")
        backlog = SAMPLE_BACKLOG

    print(f"   {len(backlog)} items to analyze\n")

    # Build prompt
    print("🔍 Sending backlog to AI for analysis...")
    prompt = build_prioritization_prompt(backlog)

    # Call LLM
    response_text = call_llm(prompt)

    # Parse response
    print("✅ Analysis complete. Parsing results...\n")
    prioritized_items = parse_response(response_text)

    # Display results
    print_prioritized_backlog(prioritized_items)

    # Save to CSV
    save_to_csv(prioritized_items)


if __name__ == "__main__":
    main()
