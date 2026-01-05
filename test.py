from main import _fetch_markdown

text = _fetch_markdown("https://github.com/alexeygrigorev/minsearch")
print(len(text))
