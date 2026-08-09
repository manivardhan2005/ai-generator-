import pandas as pd
from core.pii_detector import detect_pii_rules

def test_pii_email():
    df = pd.DataFrame({'contact': ['test@example.com']})
    flags = detect_pii_rules(df)
    assert flags['contact'] == True

def test_pii_name():
    df = pd.DataFrame({'category': ['Hardware']})
    flags = detect_pii_rules(df)
    assert flags['category'] == False
