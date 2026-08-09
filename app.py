import streamlit as st
import pandas as pd
import json
from ai_generator import generate_metadata
from data_profiler import profile_data
from pii_detector import detect_pii_rules

st.set_page_config(page_title="AI Data Dictionary v2", layout="wide")

st.title("AI Data Governance & Dictionary Generator")
st.markdown("An AI-powered data governance tool that profiles datasets, detects sensitive info, and validates structured AI metadata.")

with st.sidebar:
    st.header("Configuration")
    provider = st.radio("AI Provider", ["Groq", "Gemini"])
    api_key = st.text_input(f"Enter {provider} API Key:", type="password")
    if provider == "Groq":
        st.markdown("[Get a Groq Key](https://console.groq.com/keys)")
    else:
        st.markdown("[Get a Gemini Key](https://aistudio.google.com/app/apikey)")
    st.divider()
    st.markdown("Architecture: CSV ➔ Profiler ➔ Schema Validation ➔ UI")

uploaded_file = st.file_uploader("Upload CSV File", type=["csv"])

if uploaded_file is not None:
    try:
        df = pd.read_csv(uploaded_file)
        
        # 1. Deterministic Profiling
        profiling_results = profile_data(df)
        pii_flags = detect_pii_rules(df)
        
        # Dashboard
        t_stats = profiling_results['table_stats']
        st.subheader("Data Quality Dashboard")
        col1, col2, col3, col4 = st.columns(4)
        col1.metric("Overall Quality Score", f"{t_stats['overall_quality_score']*100:.1f}%")
        col2.metric("Row Completeness", f"{t_stats['overall_completeness']*100:.1f}%")
        col3.metric("Row Uniqueness", f"{t_stats['row_uniqueness']*100:.1f}%")
        col4.metric("Duplicate Rows", f"{t_stats['duplicate_rows']}")
        
        # Quality Issues Warnings
        issues = []
        if t_stats['duplicate_rows'] > 0:
            issues.append(f"⚠ **{t_stats['duplicate_rows']} duplicate row(s)** detected")
            
        col_stats = profiling_results['column_stats']
        null_cols = [c for c, s in col_stats.items() if s['null_pct'] > 0]
        if null_cols:
            issues.append(f"⚠ **{len(null_cols)} column(s)** contain missing values")
            for c in null_cols:
                issues.append(f"&nbsp;&nbsp;&nbsp;&nbsp;↳ `{c}` has {col_stats[c]['null_pct']*100:.1f}% missing values")
                
        if issues:
            st.error("  \n".join(issues))
        
        if st.button("✨ Generate AI Metadata", type="primary"):
            if not api_key:
                st.error("Please enter your API Key in the sidebar.")
            else:
                with st.spinner("AI is analyzing semantics and validating schema..."):
                    cols = df.columns.tolist()
                    sample_data = df.head(3).to_csv(index=False)
                    
                    result = generate_metadata(provider, api_key, cols, sample_data, profiling_results, pii_flags)
                    
                    if "error" in result:
                        st.error(f"Validation or Generation Error: {result['error']}")
                    else:
                        st.success("Metadata successfully generated and validated against schema.")
                        
                        dictionary = result['data']['dictionary']
                        dict_df = pd.DataFrame(dictionary)
                        
                        # Format for UI without emojis
                        dict_df['pii'] = dict_df['pii'].apply(lambda x: "Yes" if x else "No")
                        dict_df['confidence'] = dict_df['confidence'].apply(lambda x: f"{x*100:.0f}%")
                        
                        # Merge deterministic stats from profiling_results
                        col_stats = profiling_results['column_stats']
                        
                        # Create new columns for deterministic data
                        dict_df['Type'] = dict_df['column'].apply(lambda c: col_stats[c]['dtype'] if c in col_stats else 'unknown')
                        dict_df['Null %'] = dict_df['column'].apply(lambda c: f"{col_stats[c]['null_pct']*100:.1f}%" if c in col_stats else '0%')
                        dict_df['Unique %'] = dict_df['column'].apply(lambda c: f"{col_stats[c]['uniqueness_pct']*100:.1f}%" if c in col_stats else '0%')
                        
                        # Reorder columns for the unified view
                        unified_cols = ['column', 'Type', 'description', 'semantic_type', 'pii', 'Null %', 'Unique %', 'confidence']
                        dict_df = dict_df[[c for c in unified_cols if c in dict_df.columns] + [c for c in dict_df.columns if c not in unified_cols]]
                        
                        # Rename columns for display
                        dict_df = dict_df.rename(columns={'column': 'Column', 'description': 'Description', 'semantic_type': 'Semantic Type', 'pii': 'PII', 'confidence': 'AI Confidence'})
                        
                        st.subheader("📝 Unified Data Dictionary")
                        st.dataframe(dict_df, use_container_width=True)
                        
                        # Exports
                        st.subheader("Export")
                        csv_export = dict_df.to_csv(index=False)
                        json_export = json.dumps(result['data'], indent=2)
                        md_export = dict_df.to_markdown(index=False)
                        
                        e1, e2, e3 = st.columns(3)
                        e1.download_button("Download CSV", data=csv_export, file_name="dictionary.csv", mime="text/csv")
                        e2.download_button("Download JSON", data=json_export, file_name="dictionary.json", mime="application/json")
                        e3.download_button("Download Markdown", data=md_export, file_name="dictionary.md", mime="text/markdown")
                        
                        st.subheader("Suggested SQL Queries")
                        for query in result['data'].get("suggested_queries", []):
                            with st.expander(f"{query['name']}"):
                                st.markdown(f"*{query['description']}*")
                                st.code(query['sql'], language="sql")
    except Exception as e:
        st.error(f"Failed to process: {str(e)}")
