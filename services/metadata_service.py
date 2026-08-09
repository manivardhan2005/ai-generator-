import pandas as pd
import hashlib
from sqlalchemy.orm import Session
from core.profiler import profile_data
from core.pii_detector import detect_pii_rules
from ai.generator import generate_metadata
from database.repository import (
    get_dataset_by_hash, 
    create_dataset, 
    create_profiling_run, 
    create_column_metadata
)

def compute_hash(df: pd.DataFrame) -> str:
    # A simple deterministic hash based on the raw CSV data
    csv_str = df.to_csv(index=False)
    return hashlib.sha256(csv_str.encode('utf-8')).hexdigest()

def process_dataset(db: Session, df: pd.DataFrame, filename: str, provider: str, api_key: str):
    dataset_hash = compute_hash(df)
    
    dataset = get_dataset_by_hash(db, dataset_hash)
    if not dataset:
        dataset = create_dataset(db, filename, dataset_hash, len(df))
        
    # Profiling
    profiling_results = profile_data(df)
    pii_flags = detect_pii_rules(df)
    
    t_stats = profiling_results['table_stats']
    
    # Save Run
    run = create_profiling_run(
        db=db,
        dataset_id=dataset.id,
        quality_score=t_stats['overall_quality_score'],
        completeness=t_stats['overall_completeness'],
        uniqueness=t_stats['row_uniqueness'],
        duplicate_rows=t_stats['duplicate_rows']
    )
    
    # Generate Metadata
    cols = df.columns.tolist()
    sample_data = df.head(3).to_csv(index=False)
    
    ai_result = generate_metadata(provider, api_key, cols, sample_data, profiling_results, pii_flags)
    if "error" in ai_result:
        raise Exception(f"AI Generation Failed: {ai_result['error']}")
        
    dictionary = ai_result['data']['dictionary']
    
    # Save Metadata to DB
    col_stats = profiling_results['column_stats']
    for col_meta in dictionary:
        col_name = col_meta['column']
        dtype = col_stats[col_name]['dtype'] if col_name in col_stats else "Unknown"
        create_column_metadata(db, run.id, col_meta, dtype)
        
    return run, dictionary, ai_result['data'].get('suggested_queries', [])
