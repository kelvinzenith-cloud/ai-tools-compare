import html
import json
import os
from datetime import datetime, timezone
from google import genai
from google.genai import types

TOPICS_FILE = "topics.json"
POSTS_DIR = "posts"


def get_base_url():
    repo = os.environ.get("GITHUB_REPOSITORY", "")
    if "/" in repo:
        owner, name = repo.split("/", 1)
        if name.lower() == f"{owner.lower()}.github.io":
            return f"https://{owner}.github.io/"
        return f"https://{owner}.github.io/{name}/"
    return ""


def load_topics():
    with open(TOPICS_FILE, "r", encoding="utf-8") as f:
        return json.load(f)


def save_topics(topics):
    with open(TOPICS_FILE, "w", encoding="utf-8") as f:
        json.dump(topics, f, indent=2, ensure_ascii=False)


def generate_comparison(item):
    client = genai.Client()
    prompt = f"""
Compare {item['tool_a']} vs {item['tool_b']} in the category "{item['category']}" (as of late 2026).
Return ONLY valid JSON with these exact keys:
- "title": SEO page title (e.g., "{item['tool_a']} vs {item['tool_b']} (2026): Which Is Better?")
- "verdict": 2-sentence clear summary of who should pick which tool.
- "rows": list of 5 objects, each with "feature", "a", "b" (e.g., Pricing, Best For, Ease of Use, Free Plan, Integrations).
- "pros_a": list of 3 short bullet strings.
- "pros_b": list of 3 short bullet strings.
- "faq": list of 2 objects with "q" and "a".
Keep facts concise, objective, and accurate. Avoid unverified exact prices if unsure; state "Check official site" or typical tier structure.
"""
    response = client.models.generate_content(
        model="gemini-4-hydrogen",
        contents=prompt,
        config=types.GenerateContentConfig(response_mime_type="application/json"),
    )
    return json.loads(response.text)


def render_post(item, data):
    e = html.escape
    rows_html = "\n".join(
        f"<tr><td><strong>{e(r['feature'])}</strong></td><td>{e(r['a'])}</td><td>{e(r['b'])}</td></tr>"
        for r in data["rows"]
    )
    pros_a = "\n".join(f"<li>{e(p)}</li>" for p in data["pros_a"])
    pros_b = "\n".join(f"<li>{e(p)}</li>" for p in data["pros_b"])
    faqs = "\n".join(
        f"<div class='faq'><h3>{e(f['q'])}</h3><p>{e(f['a'])}</p></div>"
        for f in data["faq"]
    )
    today = datetime.now(timezone.utc).strftime("%Y-%m-%d")

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>{e(data['title'])}</title>
  <style>
    body {{ font-family: system-ui, -apple-system, sans-serif; max-width: 820px; margin: 40px auto; padding: 0 20px; line-height: 1.6; color: #1f2937; }}
    a {{ color: #2563eb; }}
    .meta {{ color: #6b7280; font-size: 0.9rem; margin-bottom: 24px; }}
    .verdict {{ background: #f3f4f6; padding: 16px 20px; border-left: 4px solid #2563eb; border-radius: 6px; margin-bottom: 28px; }}
    table {{ width: 100%; border-collapse: collapse; margin: 24px 0; }}
    th, td {{ border: 1px solid #e5e7eb; padding: 12px; text-align: left; }}
    th {{ background: #f9fafb; }}
    .grid {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(260px, 1fr)); gap: 20px; margin: 24px 0; }}
    .card {{ border: 1px solid #e5e7eb; border-radius: 8px; padding: 16px; }}
    .btn {{ display: inline-block; background: #2563eb; color: #fff; padding: 10px 16px; border-radius: 6px; text-decoration: none; font-weight: 600; margin-top: 8px; }}
    .faq {{ margin-bottom: 16px; }}
  </style>
</head>
<body>
  <p><a href="../index.html">&larr; All Comparisons</a></p>
  <h1>{e(data['title'])}</h1>
  <p class="meta">Category: {e(item['category'])} &middot; Updated: {today}</p>
  <div class="verdict"><strong>Quick Verdict:</strong> {e(data['verdict'])}</div>
  <h2>Side-by-Side Comparison</h2>
  <table>
    <thead><tr><th>Feature</th><th>{e(item['tool_a'])}</th><th>{e(item['tool_b'])}</th></tr></thead>
    <tbody>{rows_html}</tbody>
  </table>
  <div class="grid">
    <div class="card">
      <h3>Why Choose {e(item['tool_a'])}</h3>
      <ul>{pros_a}</ul>
      <a class="btn" href="{e(item['url_a'])}" target="_blank" rel="nofollow sponsored noopener">Try {e(item['tool_a'])} &rarr;</a>
    </div>
    <div class="card">
      <h3>Why Choose {e(item['tool_b'])}</h3>
      <ul>{pros_b}</ul>
      <a class="btn" href="{e(item['url_b'])}" target="_blank" rel="nofollow sponsored noopener">Try {e(item['tool_b'])} &rarr;</a>
    </div>
  </div>
  <h2>Frequently Asked Questions</h2>
  {faqs}
</body>
</html>"""


def render_index(topics):
    e = html.escape
    done_items = [t for t in topics if t.get("done")]
    cards = "\n".join(
        f"<li><a href='posts/{e(t['slug'])}.html'><strong>{e(t['tool_a'])} vs {e(t['tool_b'])}</strong></a> <span>({e(t['category'])})</span></li>"
        for t in done_items
    ) or "<li>First comparison generating soon...</li>"

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>AI & SaaS Tool Comparisons</title>
  <style>
    body {{ font-family: system-ui, -apple-system, sans-serif; max-width: 780px; margin: 48px auto; padding: 0 20px; line-height: 1.7; color: #111827; }}
    ul {{ padding-left: 20px; }}
    li {{ margin: 10px 0; }}
    span {{ color: #6b7280; font-size: 0.9rem; }}
  </style>
</head>
<body>
  <h1>AI &amp; SaaS Tool Comparisons</h1>
  <p>Objective, side-by-side comparisons of popular AI and automation software.</p>
  <ul>{cards}</ul>
</body>
</html>"""


def write_seo_files(topics):
    base = get_base_url()
    if not base:
        return
    done_items = [t for t in topics if t.get("done")]
    urls = [f"<url><loc>{base}</loc></url>"] + [
        f"<url><loc>{base}posts/{t['slug']}.html</loc></url>" for t in done_items
    ]
    sitemap = (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        + "\n".join(urls)
        + "\n</urlset>\n"
    )
    with open("sitemap.xml", "w", encoding="utf-8") as f:
        f.write(sitemap)
    with open("robots.txt", "w", encoding="utf-8") as f:
        f.write(f"User-agent: *\nAllow: /\nSitemap: {base}sitemap.xml\n")


def main():
    os.makedirs(POSTS_DIR, exist_ok=True)
    topics = load_topics()
    target = next((t for t in topics if not t.get("done")), None)
    if not target:
        print("All topics completed.")
        return

    data = generate_comparison(target)
    post_path = os.path.join(POSTS_DIR, f"{target['slug']}.html")
    with open(post_path, "w", encoding="utf-8") as f:
        f.write(render_post(target, data))

    target["done"] = True
    save_topics(topics)

    with open("index.html", "w", encoding="utf-8") as f:
        f.write(render_index(topics))
    write_seo_files(topics)
    print(f"Published: {post_path}")


if __name__ == "__main__":
    main()
