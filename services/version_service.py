def compute_metadata_diff(old_metadata: list, new_metadata: list):
    old_dict = {m.column_name: m for m in old_metadata}
    new_dict = {m.column_name: m for m in new_metadata}
    
    added = []
    removed = []
    modified = []
    
    for col, new_m in new_dict.items():
        if col not in old_dict:
            added.append(new_m)
        else:
            old_m = old_dict[col]
            changes = []
            if old_m.pii != new_m.pii:
                changes.append(f"PII: {old_m.pii} → {new_m.pii}")
            if old_m.semantic_type != new_m.semantic_type:
                changes.append(f"Semantic Type: {old_m.semantic_type} → {new_m.semantic_type}")
            if old_m.description != new_m.description:
                changes.append("Description changed")
            if old_m.data_type != new_m.data_type:
                changes.append(f"Type: {old_m.data_type} → {new_m.data_type}")
            
            if changes:
                modified.append({"column": col, "changes": changes, "new_meta": new_m})
                
    for col, old_m in old_dict.items():
        if col not in new_dict:
            removed.append(old_m)
            
    return {"added": added, "removed": removed, "modified": modified}
