# Tech Stack Decision Assistant

An AI-powered tool that helps users choose the right technology stack
by comparing options and explaining trade-offs based on their requirements.

## Problem Statement
Choosing a tech stack is difficult because different options involve
trade-offs between cost, scalability, learning curve, and performance.

Most tools give one answer. This project helps users decide.

## Solution
The Tech Stack Decision Assistant:
- Accepts natural language project descriptions
- Considers multiple user priorities
- Compares technologies within the same category
- Explains pros, cons, and trade-offs
- Ranks options instead of forcing a single choice

## Key Features
- Dynamic comparison (no hard-coded decisions)
- Multi-priority reasoning
- Category-wise comparison (Frontend, Backend, Database)
- Clear trade-off explanations
- AI-assisted decision logic using Kiro

## Tech Stack
- Backend: Python, Flask
- Frontend: HTML, CSS, JavaScript
- AI Assistance: Kiro
- Data-driven configuration: JSON-based tech catalog

## How Kiro Was Used
Kiro accelerated development by:
- Designing project architecture
- Generating backend and frontend boilerplate
- Implementing decision logic
- Refining trade-off explanations
- Improving UI clarity

Prompt history and notes are available in the `.kiro/` directory.

## How to Run Locally
```bash
pip install -r requirements.txt
python app.py
