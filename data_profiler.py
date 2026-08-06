import pandas as pd
import numpy as np

def map_dtype(pandas_dtype: str) -> str:
    pd_type = str(pandas_dtype).lower()
    if 'int' in pd_type: return 'Integer'
    if 'float' in pd_type: return 'Float'
    if 'bool' in pd_type: return 'Boolean'
    if 'datetime' in pd_type: return 'Date/Time'
    if 'object' in pd_type or 'string' in pd_type: return 'String'
    return 'Unknown'

def profile_data(df: pd.DataFrame) -> dict:
    """
    Deterministically profiles a pandas DataFrame.
    Calculates row/col uniqueness, null percentages, min/max/mean.
    """
    total_rows = len(df)
    
    # Row-level stats
    duplicate_rows = df.duplicated().sum()
    row_duplication_rate = (duplicate_rows / total_rows) if total_rows > 0 else 0
    row_uniqueness = 1.0 - row_duplication_rate
    
    col_stats = {}
    completeness_scores = []
    
    for col in df.columns:
        col_data = df[col]
        null_count = col_data.isnull().sum()
        null_pct = null_count / total_rows if total_rows > 0 else 0
        completeness = 1.0 - null_pct
        completeness_scores.append(completeness)
        
        unique_count = col_data.nunique()
        col_uniqueness = unique_count / total_rows if total_rows > 0 else 0
        
        dtype = str(col_data.dtype)
        
        stats = {
            "dtype": map_dtype(dtype),
            "raw_dtype": dtype,
            "null_pct": float(null_pct),
            "unique_count": int(unique_count),
            "uniqueness_pct": float(col_uniqueness),
        }
        
        # Numeric stats
        if pd.api.types.is_numeric_dtype(col_data):
            stats["min"] = float(col_data.min()) if not pd.isna(col_data.min()) else None
            stats["max"] = float(col_data.max()) if not pd.isna(col_data.max()) else None
            stats["mean"] = float(col_data.mean()) if not pd.isna(col_data.mean()) else None
            
        col_stats[col] = stats

    overall_completeness = np.mean(completeness_scores) if completeness_scores else 0
    overall_score = (overall_completeness * 0.5) + (row_uniqueness * 0.5)

    return {
        "table_stats": {
            "total_rows": total_rows,
            "total_columns": len(df.columns),
            "duplicate_rows": int(duplicate_rows),
            "row_duplication_rate": float(row_duplication_rate),
            "row_uniqueness": float(row_uniqueness),
            "overall_completeness": float(overall_completeness),
            "overall_quality_score": float(overall_score)
        },
        "column_stats": col_stats
    }
