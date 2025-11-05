import io
from datetime import datetime
import streamlit as st
import arxiv

st.set_page_config(page_title="ArkivMind", page_icon="🧠", layout="centered")
st.title("ArkivMind — veille scientifique (MVP)")
st.caption("Tape un mot-clé (ex: agentic), clique → articles + rapport téléchargeable.")

query = st.text_input("Sujet / mot-clé", value="")
max_results = st.slider("Nombre d'articles", 3, 12, 8)
run = st.button("Générer le rapport")

def search_arxiv(query: str, n: int):
    search = arxiv.Search(
        query=query,
        max_results=n,
        sort_by=arxiv.SortCriterion.SubmittedDate,
        sort_order=arxiv.SortOrder.Descending,
    )
    items = []
    for r in search.results():
        items.append({
            "title": (r.title or "").strip(),
            "authors": [a.name for a in r.authors] if r.authors else [],
            "year": r.published.year if r.published else None,
            "summary": (r.summary or "").strip(),
            "url_pdf": r.pdf_url,
            "entry_id": r.entry_id,
        })
    return items

def mini_summary(text: str, max_chars: int = 500):
    if not text:
        return "Résumé indisponible."
    t = " ".join(text.split())
    return (t[:max_chars] + "…") if len(t) > max_chars else t

def build_markdown_report(query: str, items: list[dict]) -> str:
    lines = []
    lines.append(f"# Rapport de veille — {query}")
    lines.append(f"_Généré le {datetime.now().strftime('%Y-%m-%d %H:%M')}_\n")
    lines.append("## Synthèse rapide")
    if items:
        bullets = "\n".join([f"- {mini_summary(p.get('summary',''))[:160]}{'…' if len(p.get('summary',''))>160 else ''}" for p in items[:6]])
        lines.append(bullets + "\n")
    lines.append("## Articles sélectionnés\n")
    for i, p in enumerate(items, 1):
        lines.append(f"### {i}. {p.get('title','(sans titre)')}")
        if p.get("authors"):
            lines.append(f"- Auteurs : {', '.join(p['authors'])}")
        if p.get("year"):
            lines.append(f"- Année : {p['year']}")
        if p.get("url_pdf"):
            lines.append(f"- Lien PDF : {p['url_pdf']}")
        if p.get("summary"):
            lines.append(f"\n> **Résumé court** : {mini_summary(p['summary'])}\n")
    lines.append("\n---\n_Source: arXiv (MVP)_")
    return "\n".join(lines)

if run:
    if not query.strip():
        st.warning("Saisis un mot-clé d'abord.")
        st.stop()

    with st.spinner("Recherche d'articles sur arXiv..."):
        items = search_arxiv(query, max_results)

    if not items:
        st.error("Aucun résultat.")
        st.stop()

    st.subheader("Articles trouvés")
    for i, it in enumerate(items, 1):
        st.markdown(f"**{i}. {it.get('title','(sans titre)')}**")
        st.caption(f"Auteurs: {', '.join(it.get('authors', []))} — Année: {it.get('year','?')}")
        if it.get("url_pdf"):
            st.markdown(f"[PDF]({it['url_pdf']})")
        if it.get("summary"):
            st.write(mini_summary(it["summary"]))
        st.divider()

    report_md = build_markdown_report(query, items)
    st.subheader("Rapport")
    st.code(report_md, language="markdown")
    st.download_button(
        "Télécharger le rapport (.md)",
        data=io.BytesIO(report_md.encode("utf-8")),
        file_name=f"report_{query.replace(' ','_')}.md",
        mime="text/markdown",
    )
    st.success("Rapport généré ✅")
