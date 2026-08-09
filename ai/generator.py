import json
import google.generativeai as genai
from groq import Groq
from core.validators import DataDictionary

def generate_metadata(provider: str, api_key: str, column_names: list, sample_data: str, profiling_stats: dict, deterministic_pii: dict) -> dict:
    """
    Calls the selected LLM to generate structured metadata, using profiling stats and PII rules as context.
    Treats LLM as untrusted and validates via Pydantic.
    """
    
    prompt = f"""
You are an expert Data Engineer and Metadata Architect. I have a raw CSV dataset.
I have already profiled the data deterministically. Use these statistics to inform your metadata.

Columns: {column_names}
Deterministic PII Flags (Rule-based): {json.dumps(deterministic_pii, indent=2)}
Profiling Statistics: {json.dumps(profiling_stats['column_stats'], indent=2)}

Sample Data (First 3 rows):
{sample_data}

Please generate a structured Data Dictionary and 3 suggested SQL queries.

CRITICAL RULES FOR SQL GENERATION:
1. Generate SQL using ONLY columns present in the uploaded dataset. Do not invent column names.
2. Use the detected data types and semantic metadata.
3. Queries must be executable against the uploaded schema.

Return ONLY valid JSON that matches this exact schema:
{{
  "dictionary": [
    {{
      "column": "col_name",
      "description": "Clear explanation",
      "semantic_type": "e.g., email, currency, identifier",
      "business_meaning": "Business context",
      "pii": true/false,
      "confidence": 0.95, // Provide realistic, calibrated model confidence (e.g. 0.88, 0.94), not just 1.0 for everything
      "data_quality_notes": ["Note about nulls or uniqueness from the stats provided"]
    }}
  ],
  "suggested_queries": [
    {{"name": "Query", "sql": "SELECT...", "description": "..."}}
  ]
}}
"""
    try:
        if provider == "Groq":
            client = Groq(api_key=api_key)
            response = client.chat.completions.create(
                messages=[{"role": "user", "content": prompt}],
                model='llama-3.1-8b-instant',
                temperature=0,
                response_format={"type": "json_object"}
            )
            text = response.choices[0].message.content.strip()
        else:
            genai.configure(api_key=api_key)
            model = genai.GenerativeModel('gemini-1.5-flash', generation_config={"response_mime_type": "application/json"})
            response = model.generate_content(prompt)
            text = response.text.strip()
            
        if text.startswith("```json"): text = text[7:]
        if text.startswith("```"): text = text[3:]
        if text.endswith("```"): text = text[:-3]
        
        raw_json = json.loads(text.strip())
        
        # Pydantic Validation Layer (The LLM is untrusted)
        validated_data = DataDictionary(**raw_json)
        
        return {"data": validated_data.model_dump()}
    except Exception as e:
        return {"error": str(e)}
