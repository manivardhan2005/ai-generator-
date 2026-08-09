from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
import numpy as np

def semantic_search(query: str, metadata_list: list, top_k: int = 3):
    if not metadata_list:
        return []
        
    # Combine business meaning and description for better context
    documents = [f"{m.column_name} {m.description} {m.business_meaning} {m.semantic_type}" for m in metadata_list]
    
    vectorizer = TfidfVectorizer(stop_words='english')
    # Fit transform all documents + the query
    all_texts = documents + [query]
    tfidf_matrix = vectorizer.fit_transform(all_texts)
    
    doc_vectors = tfidf_matrix[:-1]
    query_vector = tfidf_matrix[-1]
    
    similarities = cosine_similarity(query_vector, doc_vectors).flatten()
    
    # Get top k indices
    top_indices = similarities.argsort()[-top_k:][::-1]
    
    results = []
    for idx in top_indices:
        if similarities[idx] > 0.01: # Return if there is some overlap
            results.append({
                "column": metadata_list[idx],
                "score": float(similarities[idx])
            })
            
    return results
