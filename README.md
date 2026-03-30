# Agentic AI Product POC — LLM-Powered Backlog Prioritization Tool

A Python proof-of-concept demonstrating how an LLM (Large Language Model) can assist Product Managers and Product Owners in analyzing, scoring, and prioritizing product backlog items using AI-powered reasoning.

> This POC reflects hands-on experimentation with Agentic AI tooling as part of product delivery leadership at N5 Sensors, Inc.

---

## 🎯 What This Does

1. Accepts a list of product backlog items (user stories or feature requests)
2. Sends them to an LLM with a structured prioritization prompt
3. Returns a scored, ranked, and reasoned prioritization recommendation
4. Outputs a clean prioritized backlog in both console and CSV format

---

## 🚀 Quick Start

### Prerequisites

```bash
pip install anthropic pandas tabulate
```

### Set your API key

```bash
export ANTHROPIC_API_KEY=your_api_key_here
```

### Run

```bash
python backlog_prioritizer.py
```

---

## 📄 Files

| File | Description |
|---|---|
| `backlog_prioritizer.py` | Main prioritization script |
| `sample_backlog.json` | Sample backlog input file |
| `output/prioritized_backlog.csv` | Example output |

---

## 💡 How It Works

The tool sends your backlog items to the LLM with a structured prompt that instructs it to evaluate each item across four dimensions:

| Dimension | Weight | Description |
|---|---|---|
| Customer Value | 40% | How directly does this address a customer pain point? |
| Business Impact | 30% | Revenue, retention, or strategic value |
| Effort / Complexity | 20% | Estimated development effort (inverse scoring) |
| Risk / Dependency | 10% | Technical or delivery risk |

The LLM returns a structured JSON with scores, a composite priority score, and a plain-English rationale for each item.

---

## 👩‍💻 Author

**Jayati Chaudhury** — [LinkedIn](https://www.linkedin.com/in/jayatic) | [Email](mailto:jayati.chaudhury.in@gmail.com)
