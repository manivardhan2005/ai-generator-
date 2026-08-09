from services.version_service import compute_metadata_diff
from database.models import ColumnMetadata

def test_diff_added_removed():
    old = [ColumnMetadata(column_name="A", pii=False, semantic_type="id", description="a", data_type="int")]
    new = [ColumnMetadata(column_name="B", pii=True, semantic_type="email", description="b", data_type="str")]
    
    diff = compute_metadata_diff(old, new)
    assert len(diff['added']) == 1
    assert diff['added'][0].column_name == "B"
    assert len(diff['removed']) == 1
    assert diff['removed'][0].column_name == "A"
    
def test_diff_modified():
    old = [ColumnMetadata(column_name="A", pii=False, semantic_type="id", description="a", data_type="int")]
    new = [ColumnMetadata(column_name="A", pii=True, semantic_type="id", description="a", data_type="int")]
    
    diff = compute_metadata_diff(old, new)
    assert len(diff['modified']) == 1
    assert diff['modified'][0]['column'] == "A"
    assert "PII: False → True" in diff['modified'][0]['changes']
