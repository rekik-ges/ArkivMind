import io
import json
from datetime import datetime
import streamlit as st
import arxiv
import pandas as pd

# Page configuration
st.set_page_config(
    page_title="ArkivMind - Scientific Publication Monitor", 
    page_icon="🧠", 
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for better styling
st.markdown("""
<style>
    .main-header {
        text-align: center;
        padding: 2rem 0;
        background: linear-gradient(90deg, #667eea 0%, #764ba2 100%);
        color: white;
        border-radius: 10px;
        margin-bottom: 2rem;
    }
    .article-card {
        border: 1px solid #e0e0e0;
        border-radius: 8px;
        padding: 1rem;
        margin: 1rem 0;
        background-color: #f9f9f9;
    }
    .metric-card {
        background-color: #f0f2f6;
        padding: 1rem;
        border-radius: 8px;
        text-align: center;
    }
</style>
""", unsafe_allow_html=True)

# Header
st.markdown("""
<div class="main-header">
    <h1>🧠 ArkivMind</h1>
    <h3>Scientific Publication Monitor</h3>
    <p>Monitor and analyze the latest research from arXiv</p>
</div>
""", unsafe_allow_html=True)

# Sidebar for search parameters
with st.sidebar:
    st.header("🔍 Search Parameters")
    
    query = st.text_input(
        "Research Topic / Keywords", 
        value="",
        placeholder="e.g., machine learning, quantum computing, neural networks",
        help="Enter keywords related to your research interest"
    )
    
    max_results = st.slider(
        "Number of Articles", 
        min_value=3, 
        max_value=20, 
        value=8,
        help="Select how many recent articles to retrieve"
    )
    
    # Advanced search options
    st.subheader("📊 Advanced Options")
    
    sort_options = {
        "Most Recent": arxiv.SortCriterion.SubmittedDate,
        "Most Relevant": arxiv.SortCriterion.Relevance,
        "Most Recent Updated": arxiv.SortCriterion.LastUpdatedDate
    }
    
    sort_by = st.selectbox(
        "Sort by",
        options=list(sort_options.keys()),
        index=0
    )
    
    date_filter = st.date_input(
        "Articles from date",
        value=None,
        help="Filter articles published after this date (optional)"
    )
    
    # Categories filter
    categories = st.multiselect(
        "Filter by Categories (optional)",
        options=[
            "cs.AI", "cs.LG", "cs.CV", "cs.CL", "cs.RO", 
            "stat.ML", "math.OC", "physics.data-an", "q-bio.QM"
        ],
        help="Select specific arXiv categories to focus your search"
    )

# Main search button
col1, col2, col3 = st.columns([1, 2, 1])
with col2:
    run = st.button("🚀 Generate Report", type="primary", use_container_width=True)

def search_arxiv(query: str, n: int, sort_criterion=arxiv.SortCriterion.SubmittedDate, categories=None):
    """Enhanced arXiv search with additional parameters"""
    
    # Build search query with categories if specified
    search_query = query
    if categories:
        category_filter = " OR ".join([f"cat:{cat}" for cat in categories])
        search_query = f"({query}) AND ({category_filter})"
    
    search = arxiv.Search(
        query=search_query,
        max_results=n,
        sort_by=sort_criterion,
        sort_order=arxiv.SortOrder.Descending,
    )
    
    items = []
    for r in search.results():
        items.append({
            "title": (r.title or "").strip(),
            "authors": [a.name for a in r.authors] if r.authors else [],
            "year": r.published.year if r.published else None,
            "published_date": r.published.strftime("%Y-%m-%d") if r.published else None,
            "summary": (r.summary or "").strip(),
            "url_pdf": r.pdf_url,
            "entry_id": r.entry_id,
            "categories": r.categories if r.categories else [],
            "doi": r.doi if hasattr(r, 'doi') else None,
        })
    return items

def mini_summary(text: str, max_chars: int = 500):
    if not text:
        return "Résumé indisponible."
    t = " ".join(text.split())
    return (t[:max_chars] + "…") if len(t) > max_chars else t

def build_markdown_report(query: str, items: list[dict]) -> str:
    """Generate a comprehensive markdown report"""
    lines = []
    lines.append(f"# Scientific Literature Report — {query}")
    lines.append(f"_Generated on {datetime.now().strftime('%Y-%m-%d at %H:%M')}_")
    lines.append(f"_Total articles analyzed: {len(items)}_\n")
    
    # Executive Summary
    lines.append("## 📊 Executive Summary")
    if items:
        years = [item.get('year') for item in items if item.get('year')]
        categories = []
        for item in items:
            categories.extend(item.get('categories', []))
        
        lines.append(f"- **Total Publications**: {len(items)}")
        lines.append(f"- **Year Range**: {min(years) if years else 'N/A'} - {max(years) if years else 'N/A'}")
        lines.append(f"- **Most Common Categories**: {', '.join(list(set(categories))[:5])}")
        lines.append("")
        
        # Key insights
        lines.append("### 🔍 Key Research Themes")
        for i, item in enumerate(items[:3], 1):
            lines.append(f"{i}. {mini_summary(item.get('summary', ''), 120)}")
        lines.append("")
    
    # Detailed Articles
    lines.append("## 📚 Detailed Article Analysis\n")
    for i, p in enumerate(items, 1):
        lines.append(f"### {i}. {p.get('title','(No title available)')}")
        
        # Metadata
        metadata = []
        if p.get("authors"):
            metadata.append(f"**Authors**: {', '.join(p['authors'][:3])}{'...' if len(p['authors']) > 3 else ''}")
        if p.get("published_date"):
            metadata.append(f"**Published**: {p['published_date']}")
        if p.get("categories"):
            metadata.append(f"**Categories**: {', '.join(p['categories'][:3])}")
        
        lines.extend(metadata)
        
        # Links
        if p.get("url_pdf"):
            lines.append(f"**PDF Link**: [{p['url_pdf']}]({p['url_pdf']})")
        if p.get("entry_id"):
            lines.append(f"**arXiv ID**: {p['entry_id'].split('/')[-1]}")
        
        # Abstract
        if p.get("summary"):
            lines.append(f"\n**Abstract**: {mini_summary(p['summary'], 800)}\n")
        
        lines.append("---\n")
    
    lines.append("## 📈 Research Trends & Insights")
    lines.append("This report provides a snapshot of current research trends in your specified domain.")
    lines.append("Consider following up on highly cited works and emerging methodologies.\n")
    
    lines.append("---")
    lines.append("_Generated by ArkivMind - Scientific Publication Monitor_")
    lines.append("_Data source: arXiv.org_")
    
    return "\n".join(lines)

def create_dataframe(items: list[dict]) -> pd.DataFrame:
    """Convert articles to pandas DataFrame for analysis"""
    df_data = []
    for item in items:
        df_data.append({
            'Title': item.get('title', 'N/A'),
            'Authors': ', '.join(item.get('authors', [])[:2]) + ('...' if len(item.get('authors', [])) > 2 else ''),
            'Year': item.get('year', 'N/A'),
            'Published': item.get('published_date', 'N/A'),
            'Categories': ', '.join(item.get('categories', [])[:2]),
            'PDF_URL': item.get('url_pdf', ''),
            'Summary_Length': len(item.get('summary', ''))
        })
    return pd.DataFrame(df_data)

# Main application logic
if run:
    if not query.strip():
        st.warning("⚠️ Please enter a research topic or keywords first.")
        st.stop()

    # Progress tracking
    progress_bar = st.progress(0)
    status_text = st.empty()
    
    try:
        # Search arXiv
        status_text.text("🔍 Searching arXiv database...")
        progress_bar.progress(25)
        
        items = search_arxiv(
            query, 
            max_results, 
            sort_options[sort_by],
            categories if categories else None
        )
        
        progress_bar.progress(50)
        
        if not items:
            st.error("❌ No articles found. Try different keywords or expand your search criteria.")
            st.stop()
        
        # Filter by date if specified
        if date_filter:
            filtered_items = []
            for item in items:
                if item.get('published_date'):
                    pub_date = datetime.strptime(item['published_date'], '%Y-%m-%d').date()
                    if pub_date >= date_filter:
                        filtered_items.append(item)
            items = filtered_items
            
            if not items:
                st.warning(f"⚠️ No articles found after {date_filter}. Try an earlier date.")
                st.stop()
        
        progress_bar.progress(75)
        status_text.text("📊 Analyzing results...")
        
        # Create DataFrame for analysis
        df = create_dataframe(items)
        
        progress_bar.progress(100)
        status_text.text("✅ Analysis complete!")
        
        # Display results
        st.success(f"🎉 Found {len(items)} relevant articles!")
        
        # Metrics row
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.metric("📚 Total Articles", len(items))
        
        with col2:
            years = [item.get('year') for item in items if item.get('year')]
            year_range = f"{min(years)}-{max(years)}" if years else "N/A"
            st.metric("📅 Year Range", year_range)
        
        with col3:
            avg_summary_length = df['Summary_Length'].mean() if not df.empty else 0
            st.metric("📝 Avg Summary Length", f"{int(avg_summary_length)} chars")
        
        with col4:
            categories_count = sum(len(item.get('categories', [])) for item in items)
            st.metric("🏷️ Total Categories", categories_count)
        
        # Tabs for different views
        tab1, tab2, tab3, tab4 = st.tabs(["📋 Article List", "📊 Data Table", "📄 Full Report", "💾 Downloads"])
        
        with tab1:
            st.subheader("📚 Found Articles")
            
            for i, item in enumerate(items, 1):
                with st.container():
                    st.markdown(f"""
                    <div class="article-card">
                        <h4>{i}. {item.get('title', '(No title)')}</h4>
                    </div>
                    """, unsafe_allow_html=True)
                    
                    # Article metadata
                    col1, col2 = st.columns([2, 1])
                    
                    with col1:
                        if item.get('authors'):
                            authors_display = ', '.join(item['authors'][:3])
                            if len(item['authors']) > 3:
                                authors_display += f" +{len(item['authors'])-3} more"
                            st.caption(f"👥 **Authors**: {authors_display}")
                        
                        if item.get('published_date'):
                            st.caption(f"📅 **Published**: {item['published_date']}")
                        
                        if item.get('categories'):
                            st.caption(f"🏷️ **Categories**: {', '.join(item['categories'][:3])}")
                    
                    with col2:
                        if item.get('url_pdf'):
                            st.link_button("📄 View PDF", item['url_pdf'])
                    
                    # Abstract
                    if item.get('summary'):
                        with st.expander("📖 Read Abstract"):
                            st.write(mini_summary(item['summary'], 1000))
                    
                    st.divider()
        
        with tab2:
            st.subheader("📊 Articles Data Table")
            st.dataframe(
                df,
                use_container_width=True,
                hide_index=True,
                column_config={
                    "PDF_URL": st.column_config.LinkColumn("PDF Link"),
                    "Summary_Length": st.column_config.NumberColumn("Summary Length", format="%d chars")
                }
            )
        
        with tab3:
            st.subheader("📄 Comprehensive Report")
            report_md = build_markdown_report(query, items)
            st.markdown(report_md)
        
        with tab4:
            st.subheader("💾 Download Options")
            
            col1, col2, col3 = st.columns(3)
            
            with col1:
                # Markdown report
                st.download_button(
                    "📄 Download Report (Markdown)",
                    data=report_md.encode("utf-8"),
                    file_name=f"arxiv_report_{query.replace(' ', '_')}_{datetime.now().strftime('%Y%m%d')}.md",
                    mime="text/markdown",
                    use_container_width=True
                )
            
            with col2:
                # CSV data
                csv_data = df.to_csv(index=False)
                st.download_button(
                    "📊 Download Data (CSV)",
                    data=csv_data.encode("utf-8"),
                    file_name=f"arxiv_data_{query.replace(' ', '_')}_{datetime.now().strftime('%Y%m%d')}.csv",
                    mime="text/csv",
                    use_container_width=True
                )
            
            with col3:
                # JSON data
                json_data = json.dumps(items, indent=2, ensure_ascii=False)
                st.download_button(
                    "🔧 Download Raw Data (JSON)",
                    data=json_data.encode("utf-8"),
                    file_name=f"arxiv_raw_{query.replace(' ', '_')}_{datetime.now().strftime('%Y%m%d')}.json",
                    mime="application/json",
                    use_container_width=True
                )
        
        # Clear progress indicators
        progress_bar.empty()
        status_text.empty()
        
    except Exception as e:
        st.error(f"❌ An error occurred: {str(e)}")
        st.info("💡 Try simplifying your search terms or check your internet connection.")

# Footer
st.markdown("---")
st.markdown("""
<div style='text-align: center; color: #666; padding: 2rem;'>
    <p>🧠 <strong>ArkivMind</strong> - Scientific Publication Monitor</p>
    <p>Powered by arXiv.org | Built with Streamlit</p>
    <p><em>Stay updated with the latest research in your field</em></p>
</div>
""", unsafe_allow_html=True)
