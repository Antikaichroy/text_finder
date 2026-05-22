# Text Finder

A small Streamlit app that locates a phrase or line of text across a set of
report PDFs. Given some input text, it:

1. **Ranks the documents** most likely → least likely to contain the text.
2. **Returns the exact matching line(s)** from the single most likely document.

Ranking uses a composite score that blends semantic similarity
(`sentence-transformers/all-MiniLM-L6-v2`) with ROUGE word-overlap. Short
queries lean on word overlap; longer queries lean on semantics.

## Project layout

| File | Role |
|------|------|
| `streamlit_app.py` | Streamlit UI — text box, ranked document list, exact-line result. |
| `finder.py` | `get_similar_docs(text)` — scores documents and finds the exact line. |
| `prep_data.py` | Parses every PDF in this folder into a `{filename: text}` dictionary. |
| `models.py` | Loads the sentence-transformer embedding model. |

> **Note:** the report PDFs are **not** committed to the repository. Place the
> `.pdf` files you want to search in this folder before running the app —
> `prep_data.py` picks up every `.pdf` it finds here automatically.

## Setup

Requires **Python 3.10**. Install the dependencies:

```bash
pip install streamlit sentence-transformers evaluate rouge_score pymupdf numpy tqdm
```

## Run

From this folder:

```bash
streamlit run streamlit_app.py
```

The app opens at `http://localhost:8501`.

## Usage

1. Type or paste the text you are looking for into the text box.
2. Click **Search reports**.
3. Review the ranked documents (each shows a match-confidence bar).
4. If the text appears verbatim in the top-ranked document, the matching
   line(s) are shown under **Exact line match**.

The embedding model and PDF parsing load once on the first search (cached for
the rest of the session), so the first query is slower than later ones.
