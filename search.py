import os
import zipfile
import requests
from minsearch import Index

ZIP_URL = "https://github.com/jlowin/fastmcp/archive/refs/heads/main.zip"
ZIP_NAME = "fastmcp-main.zip"


def ensure_zip_downloaded() -> None:
    """Download the zip only if it's not already there."""
    if os.path.exists(ZIP_NAME):
        return

    resp = requests.get(ZIP_URL, stream=True, timeout=60)
    resp.raise_for_status()

    with open(ZIP_NAME, "wb") as f:
        for chunk in resp.iter_content(chunk_size=1024 * 64):
            if chunk:
                f.write(chunk)


def iter_md_files_from_zip(zip_path: str):
    """
    Iterate over .md and .mdx files inside a zip.
    Remove the first path segment:
      fastmcp-main/docs/getting-started/welcome.mdx -> docs/getting-started/welcome.mdx
    """
    with zipfile.ZipFile(zip_path, "r") as z:
        for name in z.namelist():
            lower = name.lower()
            if not (lower.endswith(".md") or lower.endswith(".mdx")):
                continue

            # read + decode
            raw = z.read(name)
            text = raw.decode("utf-8", errors="replace")

            # strip first path segment
            if "/" in name:
                _, stripped = name.split("/", 1)
            else:
                stripped = name

            yield stripped, text


def build_index() -> Index:
    """
    Look at ALL zip files in the current folder.
    Index documents with fields:
      content: text
      filename: path
    """
    docs = []
    for fname in os.listdir("."):
        if fname.lower().endswith(".zip"):
            for filename, content in iter_md_files_from_zip(fname):
                docs.append({"filename": filename, "content": content})

    idx = Index(text_fields=["content"], keyword_fields=["filename"])
    idx.fit(docs)
    return idx


def search(query: str, top_k: int = 5):
    idx = build_index()
    return idx.search(query, num_results=top_k)


def main():
    ensure_zip_downloaded()
    results = search("demo", top_k=5)

    # print results (filename order)
    for r in results:
        print(r["filename"])

    # answer for homework:
    if results:
        print("\nFIRST:", results[0]["filename"])


if __name__ == "__main__":
    main()
