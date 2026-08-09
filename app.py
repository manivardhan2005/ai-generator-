import streamlit as st
import pandas as pd
import json
from database.database import SessionLocal, engine, Base
from database.repository import get_all_datasets, get_runs_for_dataset, get_metadata_for_run
from services.metadata_service import process_dataset
from services.version_service import compute_metadata_diff
from search.search_engine import semantic_search

# Initialize DB tables
Base.metadata.create_all(bind=engine)

st.set_page_config(page_title="Active Metadata Platform", layout="wide")
st.title("Data Intelligence & Cataloging")

@st.cache_resource
def get_db():
    return SessionLocal()

db = get_db()

with st.sidebar:
    st.header("Configuration")
    provider = st.radio("AI Provider", ["Groq", "Gemini"])
    api_key = st.text_input(f"Enter {provider} API Key:", type="password")
    
    st.divider()
    uploaded_file = st.file_uploader("Upload CSV File", type=["csv"])

tab_dash, tab_dict, tab_search, tab_history, tab_diff = st.tabs([
    "📊 Profiling Dashboard", "📝 Data Dictionary", "🔍 Semantic Search", "🕒 Audit History", "🔄 Version Diff"
])

# State management
if "current_run_id" not in st.session_state:
    st.session_state.current_run_id = None
if "current_df" not in st.session_state:
    st.session_state.current_df = None

if uploaded_file is not None:
    if st.session_state.current_df is None:
        st.session_state.current_df = pd.read_csv(uploaded_file)
        
    df = st.session_state.current_df
    
    with tab_dash:
        st.subheader("Action")
        if st.button("✨ Profile & Generate AI Metadata", type="primary"):
            if not api_key:
                st.error("Please enter your API Key in the sidebar.")
            else:
                with st.spinner("Profiling data, running PII detection, and orchestrating AI..."):
                    try:
                        run, dictionary, queries = process_dataset(db, df, uploaded_file.name, provider, api_key)
                        st.session_state.current_run_id = run.id
                        st.success("Successfully processed and saved to database!")
                    except Exception as e:
                        st.error(f"Error: {e}")
else:
    with tab_dash:
        st.info("👋 Welcome to the Active Metadata Platform! Please upload a CSV file in the sidebar to begin profiling.")

# If we have a run to display
if st.session_state.current_run_id:
    run_id = st.session_state.current_run_id
    metadata_objs = get_metadata_for_run(db, run_id)
    
    with tab_dash:
        # Fetch the run object manually if needed, or rely on state. 
        # For simplicity, we just show stats if metadata exists.
        pass # The real dash would show the run stats. I'll add this below in the History tab context instead for V3.
        
    with tab_dict:
        st.subheader("Generated Dictionary")
        if metadata_objs:
            # Convert ORM to dict for dataframe
            dict_list = []
            for m in metadata_objs:
                dict_list.append({
                    "Column": m.column_name,
                    "Type": m.data_type,
                    "Description": m.description,
                    "Semantic Type": m.semantic_type,
                    "PII": "Yes" if m.pii else "No",
                    "Confidence": f"{m.confidence*100:.0f}%",
                    "Business Meaning": m.business_meaning
                })
            st.dataframe(pd.DataFrame(dict_list), use_container_width=True)

    with tab_search:
        st.subheader("Semantic Metadata Search")
        query = st.text_input("Ask a natural language question about the dataset (e.g., 'customer financial info')")
        if query:
            results = semantic_search(query, metadata_objs)
            if results:
                for res in results:
                    col = res['column']
                    st.markdown(f"**{col.column_name}** *(Score: {res['score']:.2f})*")
                    st.markdown(f"> {col.description} | {col.semantic_type}")
            else:
                st.info("No relevant columns found.")

# Always populate History
with tab_history:
    st.subheader("Historical Runs")
    datasets = get_all_datasets(db)
    for ds in datasets:
        with st.expander(f"Dataset: {ds.filename} (Hash: {ds.dataset_hash[:8]})"):
            runs = get_runs_for_dataset(db, ds.id)
            run_data = []
            for r in runs:
                run_data.append({
                    "Run ID": r.id,
                    "Date": r.created_at.strftime("%Y-%m-%d %H:%M"),
                    "Quality Score": f"{r.quality_score*100:.1f}%",
                    "Duplicates": r.duplicate_rows
                })
            st.dataframe(pd.DataFrame(run_data), use_container_width=True)

# Diff
with tab_diff:
    st.subheader("Metadata Version Diff")
    st.markdown("Compare two historical runs of a dataset to see how metadata evolved.")
    
    all_runs = []
    for ds in datasets:
        for r in get_runs_for_dataset(db, ds.id):
            all_runs.append((r.id, f"{ds.filename} - Run {r.id} ({r.created_at.strftime('%m/%d %H:%M')})"))
            
    if len(all_runs) >= 2:
        col1, col2 = st.columns(2)
        run1_id = col1.selectbox("Base Run", options=[r[0] for r in all_runs], format_func=lambda x: dict(all_runs)[x])
        run2_id = col2.selectbox("Compare Run", options=[r[0] for r in all_runs], format_func=lambda x: dict(all_runs)[x], index=1)
        
        if st.button("Compare"):
            old_meta = get_metadata_for_run(db, run1_id)
            new_meta = get_metadata_for_run(db, run2_id)
            diff = compute_metadata_diff(old_meta, new_meta)
            
            if diff['added']:
                st.success(f"Added {len(diff['added'])} columns")
            if diff['removed']:
                st.error(f"Removed {len(diff['removed'])} columns")
            if diff['modified']:
                st.warning(f"Modified {len(diff['modified'])} columns")
                for mod in diff['modified']:
                    st.markdown(f"**{mod['column']}**")
                    for c in mod['changes']:
                        st.markdown(f"- {c}")
    else:
        st.info("Run the profiler at least twice to compare versions.")
