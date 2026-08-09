import pandas as pd
from core.profiler import profile_data

def test_profiler_nulls():
    df = pd.DataFrame({'Name': ['Alice', None, 'Bob']})
    res = profile_data(df)
    assert res['column_stats']['Name']['null_pct'] == 1/3

def test_profiler_duplicates():
    df = pd.DataFrame({'Name': ['Alice', 'Alice', 'Bob']})
    res = profile_data(df)
    assert res['table_stats']['duplicate_rows'] == 1
