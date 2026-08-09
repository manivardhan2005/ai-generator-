import re
import pandas as pd

def detect_pii_rules(df: pd.DataFrame) -> dict:
    """
    Apply deterministic regex rules to a sample of data to flag potential PII.
    Returns a dict mapping column names to a boolean (True if likely PII).
    """
    pii_flags = {}
    
    # Simple regex patterns for common PII
    patterns = {
        'email': re.compile(r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'),
        'phone': re.compile(r'^\+?1?\s*\(?-*\.*(\d{3})\)?\.*-*\s*(\d{3})\.*-*\s*(\d{4})$'),
        'ssn': re.compile(r'^\d{3}-\d{2}-\d{4}$'),
        'credit_card': re.compile(r'(?:\d[ -]*?){13,16}')
    }
    
    # Also check column names heuristically
    pii_keywords = ['email', 'phone', 'ssn', 'social', 'address', 'card', 'credit', 'name', 'password']
    
    for col in df.columns:
        col_lower = col.lower()
        is_pii = False
        
        # 1. Check column name heuristics
        if any(keyword in col_lower for keyword in pii_keywords):
            is_pii = True
            
        # 2. Check data values if not already flagged
        if not is_pii:
            sample_vals = df[col].dropna().astype(str).head(50)
            for val in sample_vals:
                for p_name, pattern in patterns.items():
                    if pattern.search(val):
                        is_pii = True
                        break
                if is_pii:
                    break
                    
        pii_flags[col] = is_pii
        
    return pii_flags
