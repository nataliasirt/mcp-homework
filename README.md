MCP Homework Project
====================

This project exposes a small set of MCP tools via `fastmcp` to showcase simple arithmetic, fetching web pages as Markdown, counting word occurrences, and searching the FastMCP documentation.

Available tools
---------------
- `add(a, b)`: return the sum of two integers.
- `fetch_markdown(url)`: fetch a URL through Jina Reader and return the page as Markdown.
- `count_word(url, word)`: count whole-word, case-insensitive matches of `word` in the page Markdown (uses Jina Reader).
- `search_docs(query)`: search FastMCP docs (from a downloaded zip of the repo) and return the top 5 filenames.

Requirements
------------
- Python 3.10+ (or a compatible runtime managed by `uv`)
- `uv` installed (recommended) https://github.com/astral-sh/uv
- Network access for `fetch_markdown`, `count_word`, and `search_docs` (downloads the FastMCP repo zip on first use)

Running the MCP server
----------------------
1. From the project root, start the server:
   - `uv run python main.py`
2. Your MCP client (per `mcp.json`) can connect using that command to expose the tools.

Using the search helper script directly
---------------------------------------
- To run a quick search for “demo” (or any query) without the MCP client:
  - `uv run python search.py`
  - The script downloads `fastmcp-main.zip` if missing, builds an index of all `.md`/`.mdx` files, and prints the top results.

Notes
-----
- The FastMCP docs zip (`fastmcp-main.zip`) is cached in the project directory after the first download.
- Word counting is whole-word and case-insensitive.
- If network access is restricted, the tools that fetch external content will fail until access is granted.
