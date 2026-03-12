#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.12"
# dependencies = ["markdown"]
# ///

"""
Static site generator for Claude Code session summaries.
Reads markdown files from ~/vault/sessions/ and builds a
reverse-chronological feed as a static HTML site.
"""

import markdown
import os
import re
from pathlib import Path

SESSIONS_DIR = Path(os.environ.get("SESSIONS_DIR", Path.home() / "vault" / "sessions"))
OUTPUT_DIR = Path(os.environ.get("OUTPUT_DIR", Path(__file__).parent / "dist"))


def parse_summary(filepath: Path) -> dict | None:
    """Parse a session summary markdown file into structured data."""
    text = filepath.read_text()

    # Extract title (first h1)
    title_match = re.search(r"^# (.+)$", text, re.MULTILINE)
    title = title_match.group(1) if title_match else filepath.stem

    # Extract date
    date_match = re.search(r"\*\*Date:\*\* (.+)", text)
    date = date_match.group(1).strip() if date_match else ""

    # Extract tags
    tags_match = re.search(r"\*\*Tags:\*\* (.+)", text)
    tags = [t.strip() for t in tags_match.group(1).split(",")] if tags_match else []

    # Extract summary section
    summary_match = re.search(
        r"## Summary\s+(.+?)(?=\n## |\Z)", text, re.DOTALL
    )
    summary = summary_match.group(1).strip() if summary_match else ""

    # Extract sample prompts section
    prompts_match = re.search(
        r"## Sample Prompts\s+(.+?)(?=\n## |\Z)", text, re.DOTALL
    )
    prompts_md = prompts_match.group(1).strip() if prompts_match else ""

    # Extract links section
    links_match = re.search(
        r"## Links\s+(.+?)(?=\n## |\Z)", text, re.DOTALL
    )
    links_md = links_match.group(1).strip() if links_match else ""

    if not summary:
        return None

    return {
        "title": title,
        "date": date,
        "tags": tags,
        "summary": summary,
        "prompts_md": prompts_md,
        "links_md": links_md,
        "sort_key": filepath.stem,
    }


def render_entry(entry: dict) -> str:
    """Render a single feed entry as HTML."""
    md = markdown.Markdown(extensions=["smarty"])

    tags_html = "".join(
        f'<span class="tag">{t}</span>' for t in entry["tags"]
    )

    prompts_html = md.convert(entry["prompts_md"]) if entry["prompts_md"] else ""
    links_html = md.convert(entry["links_md"]) if entry["links_md"] else ""
    md.reset()

    links_section = ""
    if links_html:
        links_section = f"""
        <details class="links">
          <summary>Links</summary>
          {links_html}
        </details>"""

    return f"""
    <article class="entry">
      <header>
        <h2>{entry["title"]}</h2>
        <time>{entry["date"]}</time>
      </header>
      <div class="tags">{tags_html}</div>
      <p class="summary">{entry["summary"]}</p>
      <details class="prompts">
        <summary>Sample prompts</summary>
        {prompts_html}
      </details>
      {links_section}
    </article>"""


def build():
    """Build the static site."""
    # Collect all markdown files
    md_files = sorted(SESSIONS_DIR.rglob("*.md"), reverse=True)
    entries = []
    for f in md_files:
        entry = parse_summary(f)
        if entry:
            entries.append(entry)

    # Sort by filename (which contains timestamp) in reverse chronological order
    entries.sort(key=lambda e: e["sort_key"], reverse=True)

    entries_html = "\n".join(render_entry(e) for e in entries)

    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Claude Feed</title>
  <style>
    :root {{
      --bg: #011627;
      --surface: #0a2240;
      --border: #1d3b53;
      --text: #bdc1c6;
      --text-muted: #7c8f8f;
      --accent: #82aaff;
      --green: #a1cd5e;
      --yellow: #e7d37a;
      --magenta: #c792ea;
      --cyan: #7fdbca;
      --red: #fc514e;
    }}

    * {{ margin: 0; padding: 0; box-sizing: border-box; }}

    body {{
      font-family: 'JetBrains Mono', 'Fira Code', 'Cascadia Code', monospace;
      background: var(--bg);
      color: var(--text);
      line-height: 1.6;
      padding: 2rem 1rem;
      max-width: 800px;
      margin: 0 auto;
    }}

    header.site-header {{
      margin-bottom: 3rem;
      padding-bottom: 1.5rem;
      border-bottom: 1px solid var(--border);
    }}

    header.site-header h1 {{
      color: var(--accent);
      font-size: 1.5rem;
      font-weight: 600;
    }}

    header.site-header p {{
      color: var(--text-muted);
      font-size: 0.85rem;
      margin-top: 0.25rem;
    }}

    .entry {{
      margin-bottom: 2.5rem;
      padding: 1.5rem;
      background: var(--surface);
      border: 1px solid var(--border);
      border-radius: 8px;
    }}

    .entry header {{
      display: flex;
      justify-content: space-between;
      align-items: baseline;
      flex-wrap: wrap;
      gap: 0.5rem;
      margin-bottom: 0.75rem;
    }}

    .entry h2 {{
      color: var(--green);
      font-size: 1.1rem;
      font-weight: 600;
    }}

    .entry time {{
      color: var(--text-muted);
      font-size: 0.8rem;
      white-space: nowrap;
    }}

    .tags {{
      display: flex;
      flex-wrap: wrap;
      gap: 0.4rem;
      margin-bottom: 0.75rem;
    }}

    .tag {{
      background: var(--border);
      color: var(--cyan);
      padding: 0.15rem 0.5rem;
      border-radius: 4px;
      font-size: 0.75rem;
    }}

    .summary {{
      margin-bottom: 0.75rem;
      font-size: 0.9rem;
    }}

    details {{
      margin-top: 0.5rem;
    }}

    details summary {{
      cursor: pointer;
      color: var(--magenta);
      font-size: 0.85rem;
      font-weight: 500;
    }}

    details summary:hover {{
      color: var(--yellow);
    }}

    details[open] summary {{
      margin-bottom: 0.5rem;
    }}

    details ul {{
      list-style: none;
      padding-left: 0;
    }}

    details li {{
      padding: 0.25rem 0;
      font-size: 0.85rem;
      color: var(--text-muted);
    }}

    details li::before {{
      content: "› ";
      color: var(--accent);
    }}

    details a {{
      color: var(--accent);
      text-decoration: none;
    }}

    details a:hover {{
      text-decoration: underline;
    }}

    .entry-count {{
      color: var(--text-muted);
      font-size: 0.8rem;
      text-align: center;
      margin-top: 2rem;
      padding-top: 1.5rem;
      border-top: 1px solid var(--border);
    }}
  </style>
</head>
<body>
  <header class="site-header">
    <h1>Claude Feed</h1>
    <p>What Anderson and Claude have been up to</p>
  </header>

  <main>
    {entries_html}
  </main>

  <div class="entry-count">{len(entries)} sessions</div>
</body>
</html>"""

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    (OUTPUT_DIR / "index.html").write_text(html)
    print(f"Built {len(entries)} entries → {OUTPUT_DIR / 'index.html'}")


if __name__ == "__main__":
    build()
