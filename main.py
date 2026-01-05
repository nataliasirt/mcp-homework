from fastmcp import FastMCP
import requests
import re
import os
import zipfile
from minsearch import Index

mcp = FastMCP("Demo 🚀")

# -----------------------------
# Q2: demo tool
# -----------------------------
@mcp.tool
def add(a: int, b: int) -> int:
    """Add two numbers."""
    return a + b


# -----------------------------
# Q3/Q4: Jina Reader fetch + counter
# -----------------------------
def _fetch_markdown(url: str) -> str:
    """
    Plain Python helper function.
    Fetch webpage content as markdown using Jina Reader.
    """
    if not url.startswith("http"):
        url = "https://" + url
    jina_url = "https://r.jina.ai/" + url
    response = requests.get(jina_url, timeout=30)
    response.raise_for_status()
    return response.text


@mcp.tool
def fetch_markdown(url: str) -> str:
    """Fetch webpage content as markdown using Jina Reader."""
    return _fetch_markdown(url)


@mcp.tool
def count_word(url: str, word: str) -> int:
    """
    Count how many times a word appears in the page markdown.
    Case-insensitive, whole-word match.
    """
    text = _fetch_markdown(url)
    pattern = rf"\b{re.escape(word)}\b"
    return len(re.findall(pattern, text, flags=re.IGNORECASE))


# -----------------------------
# Q6 (ungraded): docs search tool
# -----------------------------
ZIP_URL = "https://github.com/jlowin/fastmcp/archive/refs/heads/main.zip"
ZIP_NAME = "fastmcp-main.zip"
_INDEX_CACHE: Index | None = None


def _ensure_zip_downloaded() -> None:
    """Download the FastMCP repo zip only if it isn't already downloaded."""
    if os.path.exists(ZIP_NAME):
        return

    r = requests.get(ZIP_URL, stream=True, timeout=60)
    r.raise_for_status()
    with open(ZIP_NAME, "wb") as f:
        for chunk in r.iter_content(1024 * 64):
            if chunk:
                f.write(chunk)


def _iter_md_files_from_zip(zip_path: str):
    """
    Iterate over md/mdx files inside a zip, yielding:
      (filename_without_first_segment, content)
    Example:
      fastmcp-main/docs/getting-started/welcome.mdx -> docs/getting-started/welcome.mdx
    """
    with zipfile.ZipFile(zip_path, "r") as z:
        for name in z.namelist():
            lower = name.lower()
            if not (lower.endswith(".md") or lower.endswith(".mdx")):
                continue

            raw = z.read(name)
            content = raw.decode("utf-8", errors="replace")

            # Remove first path segment
            if "/" in name:
                _, stripped = name.split("/", 1)
            else:
                stripped = name

            yield stripped, content


def _build_index() -> Index:
    """
    Build a minsearch index from all zip files in the current directory.
    Index fields:
      content (text)
      filename (keyword)
    """
    _ensure_zip_downloaded()

    docs = []
    for fname in os.listdir("."):
        if fname.lower().endswith(".zip"):
            for filename, content in _iter_md_files_from_zip(fname):
                docs.append({"filename": filename, "content": content})

    idx = Index(text_fields=["content"], keyword_fields=["filename"])
    idx.fit(docs)
    return idx


def _get_index() -> Index:
    """Cache the index so we don't rebuild it every call."""
    global _INDEX_CACHE
    if _INDEX_CACHE is None:
        _INDEX_CACHE = _build_index()
    return _INDEX_CACHE


@mcp.tool
def search_docs(query: str) -> list[str]:
    """Search FastMCP docs and return top 5 filenames."""
    idx = _get_index()
    results = idx.search(query, num_results=5)
    return [r["filename"] for r in results]


if __name__ == "__main__":
    mcp.run()
