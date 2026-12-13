import html
import json
import os
from datetime import datetime, timezone
from google import genai
from google.genai import types

TOPICS_FILE = "topics.json"
POSTS_DIR = "posts"

FAVICON_SVG = (
    "data:image/svg+xml,"
    "%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 64 64'%3E"
    "%3Crect x='4' y='10' width='25' height='44' rx='6' fill='%232563eb'/%3E"
    "%3Crect x='35' y='10' width='25' height='44' rx='6' fill='%234338ca'/%3E"
    "%3Cpath d='M32 22l3 7 7 3-7 3-3 7-3-7-7-3 7-3z' fill='%23ffffff'/%3E"
    "%3C/svg%3E"
)

POST_TEMPLATE = """<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>__TITLE__</title>
  <meta name="description" content="__META_DESC__" />
  __CANONICAL_TAG__
  <meta property="og:title" content="__TITLE__" />
  <meta property="og:description" content="__META_DESC__" />
  <meta property="og:type" content="article" />
  <link rel="icon" type="image/svg+xml" href="__FAVICON__" />
  <script type="application/ld+json">__FAQ_SCHEMA__</script>
  <style>
    :root { --bg: #f8fafc; --card: #ffffff; --text: #0f172a; --muted: #64748b; --border: #e2e8f0; --primary: #2563eb; --primary-dark: #1d4ed8; }
    * { box-sizing: border-box; }
    body { font-family: system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif; background: var(--bg); color: var(--text); margin: 0; line-height: 1.65; }
    header { background: var(--card); border-bottom: 1px solid var(--border); padding: 14px 20px; }
    .nav { max-width: 880px; margin: 0 auto; display: flex; justify-content: space-between; align-items: center; }
    .brand { font-weight: 700; color: var(--text); text-decoration: none; font-size: 1.05rem; }
    main { max-width: 880px; margin: 32px auto; padding: 0 20px; }
    .article-card { background: var(--card); border: 1px solid var(--border); border-radius: 12px; padding: 28px; box-shadow: 0 1px 3px rgba(0,0,0,0.04); }
    .badge { display: inline-block; background: #eff6ff; color: var(--primary); font-size: 0.8rem; font-weight: 600; padding: 4px 10px; border-radius: 999px; }
    h1 { margin: 12px 0 8px; font-size: 1.9rem; line-height: 1.25; }
    .meta { color: var(--muted); font-size: 0.9rem; margin-bottom: 22px; }
    .verdict { background: #eff6ff; padding: 16px 20px; border-left: 4px solid var(--primary); border-radius: 8px; margin-bottom: 28px; }
    .table-wrap { overflow-x: auto; margin: 20px 0 28px; }
    table { width: 100%; border-collapse: collapse; min-width: 500px; }
    th, td { border: 1px solid var(--border); padding: 12px 14px; text-align: left; }
    th { background: #f1f5f9; font-weight: 600; }
    .grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(260px, 1fr)); gap: 20px; margin: 24px 0 32px; }
    .card { border: 1px solid var(--border); border-radius: 10px; padding: 20px; background: #fcfcfd; display: flex; flex-direction: column; justify-content: space-between; }
    .card h3 { margin-top: 0; }
    .card ul { padding-left: 18px; margin-bottom: 18px; }
    .btn { display: inline-block; background: var(--primary); color: #fff; padding: 11px 18px; border-radius: 8px; text-decoration: none; font-weight: 600; text-align: center; transition: background 0.15s; }
    .btn:hover { background: var(--primary-dark); }
    .faq { border-top: 1px solid var(--border); padding: 14px 0; }
    .faq h3 { margin: 0 0 6px; font-size: 1.05rem; }
    .faq p { margin: 0; color: #334155; }
    .related { margin-top: 28px; background: var(--card); border: 1px solid var(--border); border-radius: 12px; padding: 22px 28px; }
    .related h2 { margin-top: 0; font-size: 1.2rem; }
    .related ul { margin: 0; padding-left: 18px; }
    .related li { margin: 8px 0; }
    .related a { color: var(--primary); text-decoration: none; font-weight: 500; }
    footer { max-width: 880px; margin: 28px auto 48px; padding: 0 20px; color: var(--muted); font-size: 0.85rem; text-align: center; }
    footer a { color: var(--muted); }
    @media (max-width: 600px) { .article-card { padding: 20px; } h1 { font-size: 1.5rem; } }
  </style>
</head>
<body>
  <header>
    <div class="nav">
      <a class="brand" href="../index.html">AI &amp; SaaS Tool Comparisons</a>
      <a href="../index.html" style="color:#2563eb;text-decoration:none;font-size:0.9rem;font-weight:600;">&larr; All Comparisons</a>
    </div>
  </header>
  <main>
    <article class="article-card">
      <span class="badge">__CATEGORY__</span>
      <h1>__TITLE__</h1>
      <p class="meta">Updated: __TODAY__ &middot; Independent Software Comparison</p>
      <div class="verdict"><strong>Quick Verdict:</strong> __VERDICT__</div>
      <h2>Side-by-Side Comparison</h2>
      <div class="table-wrap">
        <table>
          <thead><tr><th>Feature</th><th>__TOOL_A__</th><th>__TOOL_B__</th></tr></thead>
          <tbody>__ROWS_HTML__</tbody>
        </table>
      </div>
      <div class="grid">
        <div class="card">
          <div>
            <h3>Why Choose __TOOL_A__</h3>
            <ul>__PROS_A__</ul>
          </div>
          <a class="btn" href="__URL_A__" target="_blank" rel="nofollow sponsored noopener">Try __TOOL_A__ &rarr;</a>
        </div>
        <div class="card">
          <div>
            <h3>Why Choose __TOOL_B__</h3>
            <ul>__PROS_B__</ul>
          </div>
          <a class="btn" href="__URL_B__" target="_blank" rel="nofollow sponsored noopener">Try __TOOL_B__ &rarr;</a>
        </div>
      </div>
      <h2>Frequently Asked Questions</h2>
      __FAQS_HTML__
    </article>
    __RELATED_HTML__
  </main>
  <footer>
    <p><strong>Affiliate Disclosure:</strong> Some links on this page are affiliate links. If you sign up or purchase through them, we may earn a commission at no extra cost to you.</p>
    <p>&copy; __YEAR__ AI &amp; SaaS Tool Comparisons &middot; <a href="../about.html">About &amp; Methodology</a></p>
  </footer>
</body>
</html>"""

INDEX_TEMPLATE = """<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>AI &amp; SaaS Tool Comparisons (2026) — Side-by-Side Software Reviews</title>
  <meta name="description" content="Objective, side-by-side comparisons of popular AI, automation, productivity, and SaaS tools to help you pick the right software." />
  <link rel="icon" type="image/svg+xml" href="__FAVICON__" />
  <style>
    :root { --bg: #f8fafc; --card: #ffffff; --text: #0f172a; --muted: #64748b; --border: #e2e8f0; --primary: #2563eb; }
    * { box-sizing: border-box; }
    body { font-family: system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif; background: var(--bg); color: var(--text); margin: 0; line-height: 1.6; }
    .hero { background: linear-gradient(135deg, #1e3a8a 0%, #2563eb 100%); color: #fff; padding: 48px 20px; text-align: center; }
    .hero h1 { margin: 0 0 10px; font-size: 2.1rem; }
    .hero p { margin: 0 auto 22px; max-width: 600px; opacity: 0.92; }
    .search-box { max-width: 460px; margin: 0 auto; }
    .search-box input { width: 100%; padding: 12px 16px; border-radius: 8px; border: none; font-size: 1rem; outline: none; box-shadow: 0 4px 12px rgba(0,0,0,0.12); }
    main { max-width: 960px; margin: 32px auto; padding: 0 20px; }
    .filters { display: flex; flex-wrap: wrap; gap: 8px; margin-bottom: 24px; }
    .filter-btn { background: var(--card); border: 1px solid var(--border); padding: 6px 14px; border-radius: 999px; cursor: pointer; font-size: 0.85rem; color: var(--text); }
    .filter-btn.active { background: var(--primary); color: #fff; border-color: var(--primary); }
    .cards { display: grid; grid-template-columns: repeat(auto-fill, minmax(270px, 1fr)); gap: 18px; }
    .card { background: var(--card); border: 1px solid var(--border); border-radius: 10px; padding: 20px; text-decoration: none; color: inherit; display: flex; flex-direction: column; justify-content: space-between; transition: transform 0.12s, box-shadow 0.12s; }
    .card:hover { transform: translateY(-2px); box-shadow: 0 6px 18px rgba(15,23,42,0.08); border-color: #bfdbfe; }
    .cat { font-size: 0.78rem; font-weight: 600; color: var(--primary); text-transform: uppercase; letter-spacing: 0.03em; margin-bottom: 8px; }
    .title { font-size: 1.15rem; font-weight: 700; margin: 0 0 12px; }
    .read-more { font-size: 0.9rem; font-weight: 600; color: var(--primary); }
    footer { max-width: 960px; margin: 40px auto; padding: 0 20px; color: var(--muted); font-size: 0.85rem; text-align: center; }
    footer a { color: var(--muted); }
  </style>
</head>
<body>
  <section class="hero">
    <h1>AI &amp; SaaS Tool Comparisons</h1>
    <p>Side-by-side features, pricing breakdowns, and clear recommendations for modern software tools.</p>
    <div class="search-box">
      <input type="text" id="searchInput" placeholder="Search tools (e.g. Notion, Webflow, ClickUp)..." />
    </div>
  </section>
  <main>
    <div class="filters" id="filters">__FILTER_BTNS__</div>
    <div class="cards" id="cardsGrid">__CARDS_HTML__</div>
  </main>
  <footer>
    <p><strong>Affiliate Disclosure:</strong> Some outbound links on this website are affiliate links, meaning we may earn a commission if you sign up or purchase at no extra cost to you.</p>
    <p>&copy; __YEAR__ AI &amp; SaaS Tool Comparisons &middot; <a href="about.html">About &amp; Methodology</a></p>
  </footer>
  <script>
    const searchInput = document.getElementById('searchInput');
    const cards = Array.from(document.querySelectorAll('.card'));
    const filterBtns = Array.from(document.querySelectorAll('.filter-btn'));
    let activeCat = 'all';

    function applyFilter() {
      const q = searchInput.value.toLowerCase().trim();
      cards.forEach(c => {
        const matchCat = activeCat === 'all' || c.dataset.cat === activeCat;
        const matchText = c.textContent.toLowerCase().includes(q);
        c.style.display = (matchCat && matchText) ? 'flex' : 'none';
      });
    }

    searchInput.addEventListener('input', applyFilter);
    filterBtns.forEach(btn => {
      btn.addEventListener('click', () => {
        filterBtns.forEach(b => b.classList.remove('active'));
        btn.classList.add('active');
        activeCat = btn.dataset.cat;
        applyFilter();
      });
    });
  </script>
</body>
</html>"""

ABOUT_TEMPLATE = """<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>About &amp; Methodology — AI &amp; SaaS Tool Comparisons</title>
  <link rel="icon" type="image/svg+xml" href="__FAVICON__" />
  <style>
    body { font-family: system-ui, -apple-system, sans-serif; background: #f8fafc; color: #0f172a; margin: 0; line-height: 1.7; }
    main { max-width: 760px; margin: 48px auto; background: #fff; border: 1px solid #e2e8f0; border-radius: 12px; padding: 32px; }
    a { color: #2563eb; }
    h1 { margin-top: 0; }
  </style>
</head>
<body>
  <main>
    <p><a href="index.html">&larr; Back to All Comparisons</a></p>
    <h1>About AI &amp; SaaS Tool Comparisons</h1>
    <p>We publish clear, side-by-side comparisons of modern AI, automation, productivity, and SaaS platforms to help startups, creators, and small businesses choose the right software quickly.</p>
    <h2>How We Compare Tools</h2>
    <ul>
      <li><strong>Core Capabilities:</strong> Evaluating everyday usability, integrations, and key differentiators.</li>
      <li><strong>Pricing &amp; Free Tiers:</strong> Highlighting entry-level options and typical upgrade paths.</li>
      <li><strong>Best-Fit Scenarios:</strong> Summarizing which type of team or workflow benefits most from each tool.</li>
    </ul>
    <h2>Affiliate &amp; Privacy Disclosure</h2>
    <p>Some outbound links on this site are affiliate links. If you sign up or subscribe through them, we may earn a commission at no additional cost to you. This site does not collect personal user accounts or store cookies directly.</p>
  </main>
</body>
</html>"""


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


def refill_topics(topics):
    client = genai.Client()
    existing_slugs = {t["slug"] for t in topics}
    prompt = f"""
Suggest 10 high-demand AI or SaaS software comparison pairs (Tool A vs Tool B) that are NOT in this existing slug list: {sorted(existing_slugs)}.
Return ONLY a JSON list of 10 objects, each with keys:
- "slug": lowercase-hyphenated (e.g. "framer-vs-wix")
- "tool_a": string
- "tool_b": string
- "category": short category string
- "url_a": official https URL for tool_a
- "url_b": official https URL for tool_b
"""
    response = client.models.generate_content(
        model="gemini-4-hydrogen",
        contents=prompt,
        config=types.GenerateContentConfig(response_mime_type="application/json"),
    )
    new_items = json.loads(response.text)
    for item in new_items:
        if item.get("slug") and item["slug"] not in existing_slugs:
            item["done"] = False
            topics.append(item)
            existing_slugs.add(item["slug"])
    save_topics(topics)
    return topics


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
- "faq": list of 3 objects with "q" and "a".
Keep facts concise, objective, and accurate. Avoid unverified exact prices if unsure; state "Check official site" or typical tier structure.
"""
    response = client.models.generate_content(
        model="gemini-4-hydrogen",
        contents=prompt,
        config=types.GenerateContentConfig(response_mime_type="application/json"),
    )
    return json.loads(response.text)


def render_post(item, data, all_topics):
    e = html.escape
    now = datetime.now(timezone.utc)
    today = now.strftime("%Y-%m-%d")
    year = str(now.year)
    base = get_base_url()
    canonical_tag = (
        f'<link rel="canonical" href="{e(base)}posts/{e(item["slug"])}.html" />'
        if base
        else ""
    )

    rows_html = "\n".join(
        f"<tr><td><strong>{e(r['feature'])}</strong></td><td>{e(r['a'])}</td><td>{e(r['b'])}</td></tr>"
        for r in data["rows"]
    )
    pros_a = "\n".join(f"<li>{e(p)}</li>" for p in data["pros_a"])
    pros_b = "\n".join(f"<li>{e(p)}</li>" for p in data["pros_b"])
    faqs_html = "\n".join(
        f"<div class='faq'><h3>{e(f['q'])}</h3><p>{e(f['a'])}</p></div>"
        for f in data["faq"]
    )

    faq_schema = json.dumps(
        {
            "@context": "https://schema.org",
            "@type": "FAQPage",
            "mainEntity": [
                {
                    "@type": "Question",
                    "name": f["q"],
                    "acceptedAnswer": {"@type": "Answer", "text": f["a"]},
                }
                for f in data["faq"]
            ],
        },
        ensure_ascii=False,
    )

    related = [
        t for t in all_topics if t.get("done") and t["slug"] != item["slug"]
    ][:4]
    related_html = ""
    if related:
        links = "\n".join(
            f"<li><a href='{e(t['slug'])}.html'>{e(t['tool_a'])} vs {e(t['tool_b'])}</a> ({e(t['category'])})</li>"
            for t in related
        )
        related_html = f"<section class='related'><h2>Related Comparisons</h2><ul>{links}</ul></section>"

    meta_desc = e(data["verdict"][:155])
    out = POST_TEMPLATE
    for k, v in {
        "__TITLE__": e(data["title"]),
        "__META_DESC__": meta_desc,
        "__CANONICAL_TAG__": canonical_tag,
        "__FAVICON__": FAVICON_SVG,
        "__FAQ_SCHEMA__": faq_schema,
        "__CATEGORY__": e(item["category"]),
        "__TODAY__": today,
        "__VERDICT__": e(data["verdict"]),
        "__TOOL_A__": e(item["tool_a"]),
        "__TOOL_B__": e(item["tool_b"]),
        "__ROWS_HTML__": rows_html,
        "__PROS_A__": pros_a,
        "__PROS_B__": pros_b,
        "__URL_A__": e(item["url_a"]),
        "__URL_B__": e(item["url_b"]),
        "__FAQS_HTML__": faqs_html,
        "__RELATED_HTML__": related_html,
        "__YEAR__": year,
    }.items():
        out = out.replace(k, v)
    return out


def render_index(topics):
    e = html.escape
    year = str(datetime.now(timezone.utc).year)
    done_items = [t for t in topics if t.get("done")]
    categories = sorted({t["category"] for t in done_items})

    filter_btns = ['<button class="filter-btn active" data-cat="all">All</button>'] + [
        f'<button class="filter-btn" data-cat="{e(c)}">{e(c)}</button>'
        for c in categories
    ]

    cards = [
        f'<a class="card" data-cat="{e(t["category"])}" href="posts/{e(t["slug"])}.html">'
        f'<div><div class="cat">{e(t["category"])}</div>'
        f'<div class="title">{e(t["tool_a"])} vs {e(t["tool_b"])}</div></div>'
        f'<div class="read-more">Compare features &rarr;</div></a>'
        for t in done_items
    ]
    cards_html = "\n".join(cards) if cards else "<p>First comparison generating soon...</p>"

    out = INDEX_TEMPLATE
    for k, v in {
        "__FAVICON__": FAVICON_SVG,
        "__FILTER_BTNS__": "\n".join(filter_btns),
        "__CARDS_HTML__": cards_html,
        "__YEAR__": year,
    }.items():
        out = out.replace(k, v)
    return out


def write_seo_files(topics):
    base = get_base_url()
    if not base:
        return
    done_items = [t for t in topics if t.get("done")]
    urls = [f"<url><loc>{base}</loc></url>", f"<url><loc>{base}about.html</loc></url>"] + [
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
        topics = refill_topics(topics)
        target = next((t for t in topics if not t.get("done")), None)
        if not target:
            print("No new topics generated.")
            return

    data = generate_comparison(target)
    target["done"] = True
    post_path = os.path.join(POSTS_DIR, f"{target['slug']}.html")
    with open(post_path, "w", encoding="utf-8") as f:
        f.write(render_post(target, data, topics))

    save_topics(topics)
    with open("index.html", "w", encoding="utf-8") as f:
        f.write(render_index(topics))
    with open("about.html", "w", encoding="utf-8") as f:
        f.write(ABOUT_TEMPLATE.replace("__FAVICON__", FAVICON_SVG))
    write_seo_files(topics)
    print(f"Published: {post_path}")


if __name__ == "__main__":
    main()
