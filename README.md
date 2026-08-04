# AI Data Dictionary Generator

An AI-powered data governance tool that profiles raw datasets, detects sensitive information, infers business meaning, and automatically generates structured metadata and data-quality insights.

## Architecture

                 ┌──────────────┐
                 │   CSV File   │
                 └──────┬───────┘
                        ↓
              ┌───────────────────┐
              │ Python Data       │
              │ Profiler          │
              └─────────┬─────────┘
                        ↓
        ┌───────────────┼────────────────┐
        ↓               ↓                ↓
   Statistics      Schema Analysis    PII Detection
        └───────────────┼────────────────┘
                        ↓
                 ┌─────────────┐
                 │ AI Provider │ (Groq / Gemini)
                 └──────┬──────┘
                        ↓
              Structured Metadata
                        ↓
              ┌─────────────────┐
              │ Schema Validat. │ (Pydantic)
              └────────┬────────┘
                       ↓
          ┌────────────┼────────────┐
          ↓            ↓            ↓
      Quality       SQL Queries   Export
       Report

## Core Engineering Principle: Deterministic Facts, AI for Meaning
This application strictly separates deterministic calculations from semantic generation:
- **Python decides**: Null percentages, uniqueness, duplicate counts, min/max/mean, and basic PII regex patterns.
- **LLM decides**: Business meaning, semantic type, contextual descriptions, and metadata recommendations.
- **Validator (Pydantic) decides**: Structural validity, required fields, and bounds checking (e.g., confidence 0-1).

## Features
- **Deterministic Profiling**: Calculates row/column uniqueness, null percentages, and statistics using Pandas to prevent LLM hallucinations.
- **Hybrid PII Detection**: Uses strict regex heuristics combined with AI semantic classification to accurately flag sensitive data.
- **Untrusted AI Handling**: LLM outputs are routed through a strict Pydantic validation layer to ensure the generated schema, types, and confidence scores are correct before entering the UI.
- **Multi-Provider Support**: Switch seamlessly between Groq (Llama 3.1) and Google Gemini via the UI.
- **Actionable Exports**: Download the validated Data Dictionary as CSV, JSON, or Markdown.

## How to Run Locally

1. Clone the repository and navigate into it.
2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
3. Run the Streamlit dashboard:
   ```bash
   streamlit run app.py
   ```
4. Enter your preferred API key (Groq or Gemini) in the sidebar.
5. Upload the provided `sample_data/messy_sales.csv` to see the profiling and metadata generation in action.
