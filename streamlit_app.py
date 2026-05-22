"""Streamlit interface for the report line-finder.

Type a phrase or line of text, and the app ranks which project documents are
most likely to contain it, then surfaces the exact matching line from the
single most likely document.

Run with:  streamlit run streamlit_app.py
"""

import streamlit as st

st.set_page_config(
    page_title="Report Line Finder",
    page_icon="🔎",
    layout="centered",
)


@st.cache_resource(show_spinner="Loading the model and parsing report PDFs (first run only)...")
def load_finder():
    # imported lazily and cached so the heavy model load + PDF parse runs only once
    from finder import get_similar_docs
    return get_similar_docs


@st.cache_data(show_spinner="Searching the reports...")
def search(text):
    get_similar_docs = load_finder()
    return get_similar_docs(text)


# --- styling -----------------------------------------------------------------
st.markdown(
    """
    <style>
    .block-container { max-width: 820px; }
    .doc-card {
        border: 1px solid #e3e3e3;
        border-radius: 10px;
        padding: 12px 16px;
        margin-bottom: 10px;
        background: #fafafa;
    }
    .doc-card.top {
        border-color: #2e7d32;
        background: #f1f8f2;
    }
    .doc-rank {
        display: inline-block;
        width: 26px; height: 26px;
        line-height: 26px;
        text-align: center;
        border-radius: 50%;
        background: #444; color: #fff;
        font-weight: 600; font-size: 13px;
        margin-right: 10px;
    }
    .doc-card.top .doc-rank { background: #2e7d32; }
    .doc-name { font-weight: 600; font-size: 15px; }
    .doc-bar-bg {
        background: #e7e7e7; border-radius: 6px;
        height: 8px; margin-top: 8px; width: 100%;
    }
    .doc-bar-fill { background: #2e7d32; height: 8px; border-radius: 6px; }
    .doc-score { color: #666; font-size: 12px; margin-top: 4px; }
    </style>
    """,
    unsafe_allow_html=True,
)

# --- header ------------------------------------------------------------------
st.title("Text Finder")
st.caption(
    "Enter a phrase or line of text. The app ranks which report PDFs most likely "
    "contain it, then returns the exact matching line from the top-ranked document."
)

query = st.text_area(
    "Text to search for",
    height=120,
    placeholder="e.g. 31.8%   —   or paste a full sentence from a report",
)

go = st.button("Search reports", type="primary", use_container_width=True)

# --- results -----------------------------------------------------------------
if go:
    if not query.strip():
        st.warning("Please enter some text to search for.")
        st.stop()

    ranked_docs, exact_lines = search(query)

    st.subheader("Documents to look in")
    st.caption("Ranked most likely → least likely to contain your text.")

    top_score = ranked_docs[0][1] if ranked_docs else 1.0
    for rank, (name, score) in enumerate(ranked_docs, start=1):
        width = int((score / top_score) * 100) if top_score else 0
        css_class = "doc-card top" if rank == 1 else "doc-card"
        st.markdown(
            f"""
            <div class="{css_class}">
                <span class="doc-rank">{rank}</span>
                <span class="doc-name">{name}</span>
                <div class="doc-bar-bg">
                    <div class="doc-bar-fill" style="width:{width}%;"></div>
                </div>
                <div class="doc-score">match confidence: {score * 100:.2f}%</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    st.divider()

    top_doc = ranked_docs[0][0]
    st.subheader("Exact line match")
    if exact_lines:
        st.success(f"Found {len(exact_lines)} matching line(s) in **{top_doc}**:")
        for line in exact_lines:
            st.markdown(f"> {line}")
    else:
        st.info(
            f"No exact line containing your text was found in the top document "
            f"(**{top_doc}**). Try the other ranked documents above, or search "
            f"with a shorter / more exact phrase."
        )
