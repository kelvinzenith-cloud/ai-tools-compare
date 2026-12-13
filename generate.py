import json
import os
import re
import time
import html as html_lib
from datetime import datetime, timezone
from urllib.parse import urlparse
from google import genai
from google.genai import types

# --- Configuration ---
SITE_URL = "https://kelvinzenith-cloud.github.io/ai-tools-compare"
SITE_NAME = "AI Tools Compare"
TOPICS_FILE = "topics.json"
DATA_DIR = "data"
DEFAULT_GA_ID = ""  # Optional fallback GA4 ID, e.g. "G-XXXXXXXXXX"
GA_ID = os.getenv("GA_MEASUREMENT_ID", "").strip() or DEFAULT_GA_ID
REBUILD_ALL = os.getenv("REBUILD_ALL", "false").lower() == "true"
MODEL_NAME = "gemini-4-hydrogen"

# Featured high-commission SaaS tools (prioritized on homepage)
FEATURED_TOOLS = {
    "Webflow", "Notion", "GetResponse", "ActiveCampaign",
    "monday.com", "Surfer", "ClickUp", "Descript", "Semrush", "Shopify"
}

# Domain mapping so real brand logos persist even after swapping url_a/url_b to affiliate links
TOOL_DOMAINS = {
    "Make": "make.com",
    "Zapier": "zapier.com",
    "Notion": "notion.so",
    "ClickUp": "clickup.com",
    "monday.com": "monday.com",
    "Asana": "asana.com",
    "Webflow": "webflow.com",
    "Framer": "framer.com",
    "Wix": "wix.com",
    "Shopify": "shopify.com",
    "GetResponse": "getresponse.com",
    "ActiveCampaign": "activecampaign.com",
    "beehiiv": "beehiiv.com",
    "Kit": "kit.com",
    "ConvertKit": "kit.com",
    "Mailchimp": "mailchimp.com",
    "Surfer": "surferseo.com",
    "Semrush": "semrush.com",
    "Ahrefs": "ahrefs.com",
    "Jasper": "jasper.ai",
    "Copy.ai": "copy.ai",
    "Descript": "descript.com",
    "Runway": "runwayml.com",
    "Midjourney": "midjourney.com",
    "ChatGPT": "openai.com",
    "Claude": "anthropic.com",
    "Perplexity": "perplexity.ai",
    "Grammarly": "grammarly.com",
    "HubSpot": "hubspot.com",
    "Pipedrive": "pipedrive.com",
    "Airtable": "airtable.com",
    "Linear": "linear.app",
    "Figma": "figma.com",
    "Canva": "canva.com",
    "Loom": "loom.com",
    "ElevenLabs": "elevenlabs.io",
    "Synthesia": "synthesia.io",
    "HeyGen": "heygen.com",
    "Cursor": "cursor.com",
    "GitHub Copilot": "github.com",
    "n8n": "n8n.io",
    "Trello": "trello.com",
    "Slack": "slack.com",
    "Intercom": "intercom.com",
    "Zendesk": "zendesk.com",
    "AgencyAnalytics": "agencyanalytics.com",
}

client = genai.Client()


def esc(text):
    return html_lib.escape(str(text or ""), quote=True)


def get_domain(tool_name, fallback_url=""):
    if tool_name in TOOL_DOMAINS:
        return TOOL_DOMAINS[tool_name]
    for k, v in TOOL_DOMAINS.items():
        if k.lower() == str(tool_name).lower():
            return v
    if fallback_url:
        try:
            netloc = urlparse(fallback_url).netloc
            if netloc:
                return netloc.replace("www.", "")
        except Exception:
            pass
    clean = re.sub(r"[^a-z0-9]", "", str(tool_name).lower())
    return f"{clean}.com" if clean else "google.com"


def logo_img(tool_name, fallback_url="", size=44, cls="brand-logo"):
    domain = get_domain(tool_name, fallback_url)
    favicon = f"https://www.google.com/s2/favicons?domain={esc(domain)}&sz=128"
    initial = esc(str(tool_name)[:1].upper() or "A")
    return (
        f'<img src="{favicon}" alt="{esc(tool_name)} logo" class="{cls}" '
        f'width="{size}" height="{size}" loading="lazy" '
        f'onerror="this.style.display=\'none\';this.nextElementSibling.style.display=\'flex\';">'
        f'<span class="logo-fallback" style="display:none;width:{size}px;height:{size}px;">{initial}</span>'
    )


def ga_snippet():
    if not GA_ID:
        return ""
    return f"""
<script async src="https://www.googletagmanager.com/gtag/js?id={esc(GA_ID)}"></script>
<script>
  window.dataLayer = window.dataLayer || [];
  function gtag(){{dataLayer.push(arguments);}}
  gtag('js', new Date());
  gtag('config', '{esc(GA_ID)}');
</script>
"""


SVG_LOGO = """<svg width="28" height="28" viewBox="0 0 32 32" fill="none" xmlns="http://www.w3.org/2000/svg" aria-hidden="true">
  <rect width="32" height="32" rx="8" fill="url(#atcGrad)"/>
  <path d="M9 11.5H23M9 11.5L12.5 8M9 11.5L12.5 15" stroke="white" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"/>
  <path d="M23 20.5H9M23 20.5L19.5 17M23 20.5L19.5 24" stroke="#A5B4FC" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"/>
  <defs><linearGradient id="atcGrad" x1="0" y1="0" x2="32" y2="32" gradientUnits="userSpaceOnUse"><stop stop-color="#4F46E5"/><stop offset="1" stop-color="#7C3AED"/></linearGradient></defs>
</svg>"""

FAVICON_DATA = "data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 32 32'%3E%3Crect width='32' height='32' rx='8' fill='%234F46E5'/%3E%3Cpath d='M9 11.5H23M23 20.5H9' stroke='white' stroke-width='2.5' stroke-linecap='round'/%3E%3C/svg%3E"


BASE_CSS = """
:root {
  --bg: #f8fafc;
  --surface: #ffffff;
  --surface-2: #f1f5f9;
  --text: #0f172a;
  --muted: #475569;
  --border: #e2e8f0;
  --primary: #4f46e5;
  --primary-dark: #4338ca;
  --accent: #7c3aed;
  --green: #059669;
  --green-bg: #ecfdf5;
  --red: #dc2626;
  --red-bg: #fef2f2;
  --amber: #d97706;
  --amber-bg: #fffbeb;
  --radius: 14px;
  --shadow: 0 4px 20px rgba(15, 23, 42, 0.06);
}
* { box-sizing: border-box; }
html { scroll-behavior: smooth; }
body {
  margin: 0;
  font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Inter, Helvetica, Arial, sans-serif;
  background: var(--bg);
  color: var(--text);
  line-height: 1.65;
  padding-bottom: 84px;
}
a { color: var(--primary); text-decoration: none; }
a:hover { text-decoration: underline; }
.container { max-width: 1080px; margin: 0 auto; padding: 0 20px; }

/* Navbar */
.navbar {
  position: sticky; top: 0; z-index: 100;
  background: rgba(255, 255, 255, 0.88);
  backdrop-filter: blur(12px);
  -webkit-backdrop-filter: blur(12px);
  border-bottom: 1px solid var(--border);
}
.nav-inner {
  display: flex; align-items: center; justify-content: space-between;
  height: 64px; gap: 16px;
}
.brand {
  display: flex; align-items: center; gap: 10px;
  font-weight: 800; font-size: 1.08rem; color: var(--text); text-decoration: none;
}
.brand:hover { text-decoration: none; }
.nav-links { display: flex; align-items: center; gap: 20px; font-size: 0.94rem; font-weight: 600; }
.nav-links a { color: var(--muted); }
.nav-links a:hover { color: var(--primary); text-decoration: none; }

/* Hero */
.hero {
  background: linear-gradient(135deg, #1e1b4b 0%, #312e81 50%, #4c1d95 100%);
  color: #fff;
  padding: 52px 0 48px;
}
.hero-badge {
  display: inline-block;
  background: rgba(255,255,255,0.14);
  border: 1px solid rgba(255,255,255,0.22);
  padding: 4px 12px; border-radius: 999px;
  font-size: 0.8rem; font-weight: 600; margin-bottom: 14px;
}
.hero h1 { margin: 0 0 12px; font-size: clamp(1.85rem, 3.8vw, 2.7rem); line-height: 1.18; letter-spacing: -0.02em; }
.hero p { margin: 0; max-width: 680px; color: #e0e7ff; font-size: 1.05rem; }

/* Logos */
.brand-logo {
  border-radius: 10px; object-fit: contain; background: #fff;
  border: 1px solid var(--border); padding: 4px; flex-shrink: 0;
}
.logo-fallback {
  border-radius: 10px; background: #eef2ff; color: var(--primary);
  font-weight: 800; align-items: center; justify-content: center;
  border: 1px solid #c7d2fe; flex-shrink: 0;
}

/* Cards & Grids */
.card {
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: var(--radius);
  padding: 24px;
  box-shadow: var(--shadow);
}
.grid-2 { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 20px; }
.grid-3 { display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 20px; }
@media (max-width: 820px) {
  .grid-2, .grid-3 { grid-template-columns: 1fr; }
}

/* Buttons */
.btn {
  display: inline-flex; align-items: center; justify-content: center; gap: 8px;
  padding: 11px 18px; border-radius: 10px; font-weight: 700; font-size: 0.94rem;
  border: none; cursor: pointer; transition: transform 0.12s ease, background 0.15s ease;
  text-decoration: none;
}
.btn:hover { transform: translateY(-1px); text-decoration: none; }
.btn-primary { background: var(--primary); color: #fff; }
.btn-primary:hover { background: var(--primary-dark); }
.btn-secondary { background: #eef2ff; color: var(--primary-dark); }
.btn-secondary:hover { background: #e0e7ff; }
.btn-outline { background: transparent; color: var(--text); border: 1px solid var(--border); }
.btn-outline:hover { background: var(--surface-2); }

/* Pills & Tags */
.pill {
  display: inline-flex; align-items: center; gap: 4px;
  padding: 4px 10px; border-radius: 999px; font-size: 0.78rem; font-weight: 700;
  background: var(--surface-2); color: var(--muted);
}
.pill-green { background: var(--green-bg); color: var(--green); }
.pill-indigo { background: #eef2ff; color: var(--primary); }
.pill-amber { background: var(--amber-bg); color: var(--amber); }

/* Quick Jump Nav */
.jump-nav {
  display: flex; gap: 8px; overflow-x: auto; padding: 14px 0;
  border-bottom: 1px solid var(--border); margin-bottom: 24px;
}
.jump-nav a {
  white-space: nowrap; padding: 6px 13px; border-radius: 999px;
  background: var(--surface); border: 1px solid var(--border);
  font-size: 0.85rem; font-weight: 600; color: var(--muted);
}
.jump-nav a:hover { border-color: var(--primary); color: var(--primary); text-decoration: none; }

/* Scorecard */
.score-row { margin-bottom: 16px; }
.score-row:last-child { margin-bottom: 0; }
.score-head { display: flex; justify-content: space-between; font-size: 0.9rem; font-weight: 700; margin-bottom: 6px; }
.bar-pair { display: grid; grid-template-columns: 1fr 1fr; gap: 10px; }
.bar-track { height: 10px; background: var(--surface-2); border-radius: 999px; overflow: hidden; }
.bar-fill-a { height: 100%; background: linear-gradient(90deg, #4f46e5, #6366f1); border-radius: 999px; }
.bar-fill-b { height: 100%; background: linear-gradient(90deg, #7c3aed, #a855f7); border-radius: 999px; }

/* Comparison Table */
.table-wrap { overflow-x: auto; }
table.cmp-table { width: 100%; border-collapse: collapse; font-size: 0.94rem; }
table.cmp-table th, table.cmp-table td {
  padding: 13px 14px; border-bottom: 1px solid var(--border); text-align: left; vertical-align: top;
}
table.cmp-table th { background: var(--surface-2); font-weight: 700; color: var(--text); }

/* Pros & Cons */
.pc-list { list-style: none; padding: 0; margin: 12px 0 0; }
.pc-list li { display: flex; align-items: flex-start; gap: 8px; margin-bottom: 8px; font-size: 0.94rem; }
.check-icon { color: var(--green); font-weight: 900; }
.cross-icon { color: var(--red); font-weight: 900; }

/* Quiz & Calculator */
.quiz-options { display: flex; flex-wrap: wrap; gap: 8px; margin-top: 8px; }
.quiz-btn {
  padding: 8px 14px; border-radius: 8px; border: 1px solid var(--border);
  background: var(--surface); cursor: pointer; font-weight: 600; font-size: 0.88rem;
}
.quiz-btn.active { background: var(--primary); color: #fff; border-color: var(--primary); }
.calc-box { background: linear-gradient(180deg, #eef2ff 0%, #ffffff 100%); border: 1px solid #c7d2fe; }
.calc-grid { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 16px; margin-top: 16px; }
@media (max-width: 640px) { .calc-grid { grid-template-columns: 1fr; } }
.calc-result {
  background: #fff; border: 1px solid var(--border); border-radius: 12px; padding: 16px;
}
.price-big { font-size: 1.7rem; font-weight: 800; color: var(--text); }

/* Newsletter / Subscription Box */
.sub-box {
  background: linear-gradient(135deg, #0f172a 0%, #1e1b4b 100%);
  color: #fff; border-radius: var(--radius); padding: 28px;
}
.sub-form { display: flex; gap: 10px; flex-wrap: wrap; margin-top: 14px; }
.sub-form input[type="email"] {
  flex: 1 1 240px; padding: 12px 14px; border-radius: 10px; border: 1px solid rgba(255,255,255,0.2);
  background: rgba(255,255,255,0.1); color: #fff; font-size: 0.95rem;
}
.sub-form input[type="email"]::placeholder { color: #cbd5e1; }

/* FAQ */
details.faq-item {
  border: 1px solid var(--border); border-radius: 10px; padding: 14px 16px;
  background: var(--surface); margin-bottom: 10px;
}
details.faq-item summary { font-weight: 700; cursor: pointer; }
details.faq-item p { margin: 10px 0 0; color: var(--muted); font-size: 0.94rem; }

/* Sticky CTA Bar */
.sticky-cta {
  position: fixed; bottom: 0; left: 0; right: 0; z-index: 90;
  background: rgba(255, 255, 255, 0.95);
  backdrop-filter: blur(10px);
  border-top: 1px solid var(--border);
  padding: 10px 16px;
  box-shadow: 0 -4px 16px rgba(15, 23, 42, 0.08);
}
.sticky-inner {
  max-width: 1080px; margin: 0 auto;
  display: flex; align-items: center; justify-content: space-between; gap: 12px; flex-wrap: wrap;
}

/* Search & Filter Toolbar (Homepage) */
.toolbar {
  display: flex; flex-wrap: wrap; gap: 12px; align-items: center;
  background: var(--surface); padding: 16px; border-radius: var(--radius);
  border: 1px solid var(--border); margin: -24px auto 24px; position: relative; z-index: 10;
  box-shadow: var(--shadow);
}
.search-wrap { flex: 1 1 260px; display: flex; gap: 8px; }
.search-input {
  width: 100%; padding: 10px 14px; border-radius: 10px;
  border: 1px solid var(--border); font-size: 0.95rem;
}
.select-sort {
  padding: 10px 12px; border-radius: 10px; border: 1px solid var(--border);
  background: #fff; font-size: 0.9rem; font-weight: 600;
}
.cat-pills { display: flex; flex-wrap: wrap; gap: 8px; margin-bottom: 20px; }
.cat-pill {
  padding: 6px 14px; border-radius: 999px; border: 1px solid var(--border);
  background: var(--surface); font-size: 0.85rem; font-weight: 600; cursor: pointer; color: var(--muted);
}
.cat-pill.active { background: var(--primary); color: #fff; border-color: var(--primary); }

.footer {
  margin-top: 48px; padding: 28px 0; border-top: 1px solid var(--border);
  color: var(--muted); font-size: 0.88rem;
}
.disclosure-note {
  background: var(--surface-2); border-left: 3px solid var(--primary);
  padding: 10px 14px; border-radius: 6px; font-size: 0.85rem; color: var(--muted); margin: 16px 0;
}
"""


def parse_json_response(raw_text):
    text = raw_text.strip()
    if text.startswith("```"):
        text = re.sub(r"^```(?:json)?\s*", "", text)
        text = re.sub(r"\s*```$", "", text)
    return json.loads(text)


def generate_comparison_data(topic):
    tool_a = topic["tool_a"]
    tool_b = topic["tool_b"]
    category = topic.get("category", "AI & SaaS")
    topic_type = topic.get("type", "vs")

    prompt = f"""
You are a senior SaaS & AI software analyst writing an objective, high-converting, practical comparison guide in English.
Compare "{tool_a}" vs "{tool_b}" in the category "{category}" (guide type: "{topic_type}").

Return ONLY valid JSON matching this exact schema (no markdown fences, no extra text):
{{
  "meta_description": "140-155 char SEO meta description comparing {tool_a} and {tool_b} pricing, features, and best use cases.",
  "headline": "Clear engaging H1 title comparing {tool_a} vs {tool_b} (2026)",
  "tldr": "2-3 sentence executive summary stating which tool wins for which user type.",
  "winner_overall": "{tool_a} or {tool_b}",
  "winner_reason": "1 concise sentence explaining why.",
  "best_for_a": "Short phrase (e.g. Visual workflows & budget teams)",
  "best_for_b": "Short phrase (e.g. Enterprise integrations & ease of use)",
  "free_plan_a": true,
  "free_plan_b": true,
  "starting_price_a": 12,
  "starting_price_b": 20,
  "annual_discount_pct": 20,
  "scores": [
    {{"metric": "Ease of Use", "a": 88, "b": 84}},
    {{"metric": "AI & Automation", "a": 90, "b": 87}},
    {{"metric": "Value for Money", "a": 92, "b": 78}},
    {{"metric": "Integrations & Scale", "a": 85, "b": 94}}
  ],
  "comparison_rows": [
    {{"feature": "Starting Paid Price", "a": "From $X/mo", "b": "From $Y/mo"}},
    {{"feature": "Free Tier / Trial", "a": "Details", "b": "Details"}},
    {{"feature": "Core AI Capabilities", "a": "Details", "b": "Details"}},
    {{"feature": "Learning Curve", "a": "Details", "b": "Details"}},
    {{"feature": "Best Suited For", "a": "Details", "b": "Details"}}
  ],
  "pros_a": ["Pro 1", "Pro 2", "Pro 3", "Pro 4"],
  "cons_a": ["Con 1", "Con 2"],
  "pros_b": ["Pro 1", "Pro 2", "Pro 3", "Pro 4"],
  "cons_b": ["Con 1", "Con 2"],
  "deep_dive_sections": [
    {{"heading": "Pricing & Value Breakdown", "body": "2 crisp paragraphs comparing pricing tiers and hidden limits."}},
    {{"heading": "Features, AI & Workflow Experience", "body": "2 crisp paragraphs comparing real-world usability and standout features."}},
    {{"heading": "Which One Should You Choose?", "body": "Clear decision framework helping readers pick between {tool_a} and {tool_b}."}}
  ],
  "faqs": [
    {{"q": "Is {tool_a} better than {tool_b} for beginners?", "a": "Clear 2-sentence answer."}},
    {{"q": "Which is cheaper between {tool_a} and {tool_b}?", "a": "Clear 2-sentence answer."}},
    {{"q": "Can I switch from {tool_b} to {tool_a} easily?", "a": "Clear 2-sentence answer."}},
    {{"q": "Do {tool_a} and {tool_b} offer free plans?", "a": "Clear 2-sentence answer."}}
  ]
}}
Ensure starting_price_a and starting_price_b are realistic numeric monthly USD per-user/base estimates (integers or floats, >= 0).
"""
    resp = client.models.generate_content(
        model=MODEL_NAME,
        contents=prompt,
        config=types.GenerateContentConfig(response_mime_type="application/json"),
    )
    return parse_json_response(resp.text)


def refill_topics(topics):
    existing_slugs = {t["slug"] for t in topics}
    prompt = f"""
You manage an English SaaS & AI software comparison website.
Existing slugs (DO NOT duplicate any of these): {json.dumps(sorted(existing_slugs))}

Generate 10 NEW high-intent SaaS/AI comparison topics:
- 8 head-to-head "vs" comparisons
- 2 "alternatives" comparison pairs (still formatted with tool_a as primary tool and tool_b as top alternative, with type="alternatives")

Return ONLY a valid JSON array of 10 objects with this schema:
[
  {{
    "slug": "tool-a-vs-tool-b",
    "tool_a": "Tool A",
    "tool_b": "Tool B",
    "category": "One of: Automation, Productivity, Marketing, Design & Web, SEO & Content, Video & Audio, AI Assistants, Developer Tools",
    "url_a": "[https://toola.com](https://toola.com)",
    "url_b": "[https://toolb.com](https://toolb.com)",
    "type": "vs",
    "done": false
  }}
]
"""
    resp = client.models.generate_content(
        model=MODEL_NAME,
        contents=prompt,
        config=types.GenerateContentConfig(response_mime_type="application/json"),
    )
    new_items = parse_json_response(resp.text)
    added = 0
    for item in new_items:
        slug = re.sub(r"[^a-z0-9-]", "", str(item.get("slug", "")).lower())
        if slug and slug not in existing_slugs:
            item["slug"] = slug
            item["done"] = False
            topics.append(item)
            existing_slugs.add(slug)
            added += 1
    print(f"Refilled {added} new topics into {TOPICS_FILE}.")
    return topics


def render_navbar(active="home"):
    return f"""
<header class="navbar">
  <div class="container nav-inner">
    <a href="index.html" class="brand">
      {SVG_LOGO}
      <span>{SITE_NAME}</span>
    </a>
    <nav class="nav-links">
      <a href="index.html">All Guides</a>
      <a href="index.html#featured">Top Picks</a>
      <a href="about.html">Methodology</a>
    </nav>
  </div>
</header>
"""


def render_footer():
    year = datetime.now(timezone.utc).year
    return f"""
<footer class="footer">
  <div class="container" style="display:flex;justify-content:space-between;flex-wrap:wrap;gap:12px;">
    <div>&copy; {year} {SITE_NAME}. Independent SaaS &amp; AI software comparisons.</div>
    <div><a href="about.html">Methodology &amp; Affiliate Disclosure</a> &middot; <a href="sitemap.xml">Sitemap</a></div>
  </div>
</footer>
"""


def build_comparison_page(topic, data, all_done_topics):
    slug = topic["slug"]
    tool_a = topic["tool_a"]
    tool_b = topic["tool_b"]
    url_a = topic.get("url_a", "#")
    url_b = topic.get("url_b", "#")
    category = topic.get("category", "AI & SaaS")
    page_url = f"{SITE_URL}/{slug}.html"
    today_str = datetime.now(timezone.utc).strftime("%B %d, %Y")

    price_a = float(data.get("starting_price_a", 15) or 0)
    price_b = float(data.get("starting_price_b", 20) or 0)
    disc_pct = float(data.get("annual_discount_pct", 20) or 20)

    # FAQ JSON-LD
    faq_entities = []
    for f in data.get("faqs", []):
        faq_entities.append({
            "@type": "Question",
            "name": f.get("q", ""),
            "acceptedAnswer": {"@type": "Answer", "text": f.get("a", "")},
        })
    faq_schema = json.dumps({
        "@context": "[https://schema.org](https://schema.org)",
        "@type": "FAQPage",
        "mainEntity": faq_entities,
    }, ensure_ascii=False)

    # Scorecard HTML
    score_rows_html = ""
    for s in data.get("scores", []):
        sa = max(0, min(100, int(s.get("a", 80))))
        sb = max(0, min(100, int(s.get("b", 80))))
        score_rows_html += f"""
        <div class="score-row">
          <div class="score-head">
            <span>{esc(s.get("metric"))}</span>
            <span style="color:var(--muted);font-weight:600;">{esc(tool_a)}: {sa}/100 &middot; {esc(tool_b)}: {sb}/100</span>
          </div>
          <div class="bar-pair">
            <div class="bar-track" title="{esc(tool_a)} {sa}/100"><div class="bar-fill-a" style="width:{sa}%"></div></div>
            <div class="bar-track" title="{esc(tool_b)} {sb}/100"><div class="bar-fill-b" style="width:{sb}%"></div></div>
          </div>
        </div>
        """

    # Table rows HTML
    table_rows_html = ""
    for row in data.get("comparison_rows", []):
        table_rows_html += f"""
        <tr>
          <td><strong>{esc(row.get("feature"))}</strong></td>
          <td>{esc(row.get("a"))}</td>
          <td>{esc(row.get("b"))}</td>
        </tr>
        """

    # Pros & Cons
    def render_pc(items, is_pro=True):
        icon = '<span class="check-icon">&#10003;</span>' if is_pro else '<span class="cross-icon">&#10007;</span>'
        return "".join(f"<li>{icon}<span>{esc(x)}</span></li>" for x in items)

    free_pill_a = '<span class="pill pill-green">Free Plan / Trial</span>' if data.get("free_plan_a") else '<span class="pill">Paid Only</span>'
    free_pill_b = '<span class="pill pill-green">Free Plan / Trial</span>' if data.get("free_plan_b") else '<span class="pill">Paid Only</span>'

    # Deep Dive
    deep_html = ""
    for sec in data.get("deep_dive_sections", []):
        paras = "".join(f"<p>{esc(p.strip())}</p>" for p in str(sec.get("body", "")).split("\n") if p.strip())
        deep_html += f"<h3>{esc(sec.get('heading'))}</h3>{paras}"

    # FAQs
    faq_html = ""
    for f in data.get("faqs", []):
        faq_html += f"""
        <details class="faq-item">
          <summary>{esc(f.get("q"))}</summary>
          <p>{esc(f.get("a"))}</p>
        </details>
        """

    # Related Comparisons (up to 4)
    related = [t for t in all_done_topics if t["slug"] != slug][:4]
    related_html = ""
    for r in related:
        related_html += f"""
        <a href="{esc(r['slug'])}.html" class="card" style="display:flex;align-items:center;gap:12px;padding:16px;text-decoration:none;">
          {logo_img(r["tool_a"], r.get("url_a", ""), 34)}
          <div>
            <div style="font-weight:700;color:var(--text);font-size:0.95rem;">{esc(r["tool_a"])} vs {esc(r["tool_b"])}</div>
            <div style="font-size:0.8rem;color:var(--muted);">{esc(r.get("category", "AI & SaaS"))}</div>
          </div>
        </a>
        """

    js_script = """
<script>
// Share button
function shareGuide() {
  if (navigator.clipboard) {
    navigator.clipboard.writeText(window.location.href).then(function() {
      var el = document.getElementById('share-status');
      if (el) { el.textContent = 'Link copied!'; setTimeout(function(){ el.textContent = 'Share Guide'; }, 2000); }
    });
  }
}

// Track affiliate clicks in GA4 if enabled
document.querySelectorAll('.aff-btn').forEach(function(btn) {
  btn.addEventListener('click', function() {
    if (typeof gtag === 'function') {
      gtag('event', 'affiliate_click', {
        'tool_name': btn.getAttribute('data-tool') || 'unknown',
        'page_slug': '__SLUG__'
      });
    }
  });
});

// Quick Finder 3-second quiz
var quizPriority = 'value';
function setPriority(val, el) {
  quizPriority = val;
  document.querySelectorAll('.quiz-btn').forEach(function(b) { b.classList.remove('active'); });
  if (el) el.classList.add('active');
  updateQuiz();
}
function updateQuiz() {
  var recEl = document.getElementById('quiz-result');
  if (!recEl) return;
  var pick = quizPriority === 'scale' ? '__TOOL_B__' : '__TOOL_A__';
  var url = quizPriority === 'scale' ? '__URL_B__' : '__URL_A__';
  var reason = quizPriority === 'value'
    ? 'Best balance of pricing, free tier flexibility, and fast setup.'
    : (quizPriority === 'ease'
      ? 'Fastest onboarding and cleanest everyday workflow.'
      : 'Stronger enterprise integrations, scaling controls, and ecosystem.');
  recEl.innerHTML = '<strong>Recommended for you: ' + pick + '</strong> &mdash; ' + reason +
    ' <a href="' + url + '" target="_blank" rel="noopener sponsored" class="btn btn-primary aff-btn" data-tool="' + pick + '" style="margin-left:10px;padding:7px 14px;font-size:0.85rem;">Try ' + pick + ' &rarr;</a>';
}

// Team Cost Estimator
function updateCalc() {
  var seats = parseInt(document.getElementById('seats-range').value || '5', 10);
  var annual = document.getElementById('billing-annual').checked;
  document.getElementById('seats-val').textContent = seats + (seats === 1 ? ' user' : ' users');
  var mult = annual ? (1 - __DISC__ / 100) : 1;
  var costA = Math.round(__PRICE_A__ * seats * mult);
  var costB = Math.round(__PRICE_B__ * seats * mult);
  document.getElementById('cost-a').textContent = '$' + costA + '/mo';
  document.getElementById('cost-b').textContent = '$' + costB + '/mo';
  var diff = Math.abs(costA - costB);
  var cheaper = costA <= costB ? '__TOOL_A__' : '__TOOL_B__';
  document.getElementById('calc-summary').textContent = diff > 0
    ? cheaper + ' saves roughly $' + (diff * 12) + '/year for a ' + seats + '-person team.'
    : 'Both tools cost roughly the same at this team size.';
}
updateCalc();
updateQuiz();

// Newsletter Subscription UI
function handleSubscribe(e) {
  e.preventDefault();
  var email = document.getElementById('sub-email').value.trim();
  if (!email) return;
  document.getElementById('sub-msg').textContent = 'Thanks! You are subscribed for weekly AI & SaaS deal alerts and new comparisons.';
  document.getElementById('sub-email').value = '';
}
</script>
"""
    js_script = (
        js_script.replace("__SLUG__", esc(slug))
        .replace("__TOOL_A__", esc(tool_a))
        .replace("__TOOL_B__", esc(tool_b))
        .replace("__URL_A__", esc(url_a))
        .replace("__URL_B__", esc(url_b))
        .replace("__PRICE_A__", str(price_a))
        .replace("__PRICE_B__", str(price_b))
        .replace("__DISC__", str(disc_pct))
    )

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>{esc(data.get("headline", f"{tool_a} vs {tool_b}"))} | {SITE_NAME}</title>
  <meta name="description" content="{esc(data.get("meta_description", ""))}">
  <link rel="canonical" href="{esc(page_url)}">
  <link rel="icon" href="{FAVICON_DATA}">
  <meta property="og:title" content="{esc(data.get("headline", f"{tool_a} vs {tool_b}"))}">
  <meta property="og:description" content="{esc(data.get("meta_description", ""))}">
  <meta property="og:type" content="article">
  <meta property="og:url" content="{esc(page_url)}">
  <script type="application/ld+json">{faq_schema}</script>
  {ga_snippet()}
  <style>{BASE_CSS}</style>
</head>
<body>
{render_navbar("guide")}

<section class="hero">
  <div class="container">
    <div style="display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:12px;margin-bottom:14px;">
      <span class="hero-badge">{esc(category)} &middot; Updated {today_str}</span>
      <button onclick="shareGuide()" class="btn btn-outline" style="color:#fff;border-color:rgba(255,255,255,0.3);padding:6px 12px;font-size:0.82rem;">
        <span id="share-status">Share Guide</span>
      </button>
    </div>
    <div style="display:flex;align-items:center;gap:14px;flex-wrap:wrap;margin-bottom:12px;">
      {logo_img(tool_a, url_a, 48)}
      <span style="font-weight:800;font-size:1.1rem;color:#c7d2fe;">VS</span>
      {logo_img(tool_b, url_b, 48)}
    </div>
    <h1>{esc(data.get("headline", f"{tool_a} vs {tool_b}"))}</h1>
    <p>{esc(data.get("tldr", ""))}</p>
  </div>
</section>

<main class="container" style="margin-top:20px;">
  <div class="disclosure-note">
    <strong>Editorial Transparency:</strong> We may earn a commission when you click links to software partners at no extra cost to you. <a href="about.html">Read our methodology</a>.
  </div>

  <nav class="jump-nav" aria-label="Page sections">
    <a href="#verdict">Quick Verdict</a>
    <a href="#finder">3-Sec Finder</a>
    <a href="#scorecard">Scorecard</a>
    <a href="#pricing">Team Cost Calculator</a>
    <a href="#pros-cons">Pros &amp; Cons</a>
    <a href="#deep-dive">Deep Dive</a>
    <a href="#faq">FAQ</a>
  </nav>

  <!-- Quick Verdict Cards -->
  <section id="verdict" class="grid-2" style="margin-bottom:24px;">
    <div class="card">
      <div style="display:flex;align-items:center;justify-content:space-between;gap:10px;">
        <div style="display:flex;align-items:center;gap:12px;">
          {logo_img(tool_a, url_a, 42)}
          <div>
            <h2 style="margin:0;font-size:1.25rem;">{esc(tool_a)}</h2>
            <div style="font-size:0.84rem;color:var(--muted);">From ${int(price_a)}/mo est.</div>
          </div>
        </div>
        {free_pill_a}
      </div>
      <p style="margin:14px 0;color:var(--muted);font-size:0.95rem;"><strong>Best for:</strong> {esc(data.get("best_for_a", ""))}</p>
      <a href="{esc(url_a)}" target="_blank" rel="noopener sponsored" class="btn btn-primary aff-btn" data-tool="{esc(tool_a)}" style="width:100%;">Visit {esc(tool_a)} &rarr;</a>
    </div>

    <div class="card">
      <div style="display:flex;align-items:center;justify-content:space-between;gap:10px;">
        <div style="display:flex;align-items:center;gap:12px;">
          {logo_img(tool_b, url_b, 42)}
          <div>
            <h2 style="margin:0;font-size:1.25rem;">{esc(tool_b)}</h2>
            <div style="font-size:0.84rem;color:var(--muted);">From ${int(price_b)}/mo est.</div>
          </div>
        </div>
        {free_pill_b}
      </div>
      <p style="margin:14px 0;color:var(--muted);font-size:0.95rem;"><strong>Best for:</strong> {esc(data.get("best_for_b", ""))}</p>
      <a href="{esc(url_b)}" target="_blank" rel="noopener sponsored" class="btn btn-secondary aff-btn" data-tool="{esc(tool_b)}" style="width:100%;">Visit {esc(tool_b)} &rarr;</a>
    </div>
  </section>

  <!-- 3-Second Interactive Finder -->
  <section id="finder" class="card" style="margin-bottom:24px;border-left:4px solid var(--primary);">
    <h2 style="margin:0 0 6px;font-size:1.15rem;">3-Second Quick Finder: Which Fits You Best?</h2>
    <p style="margin:0 0 10px;font-size:0.92rem;color:var(--muted);">Select your top priority to get an instant recommendation:</p>
    <div class="quiz-options">
      <button type="button" class="quiz-btn active" onclick="setPriority('value', this)">Best Value &amp; Free Tier</button>
      <button type="button" class="quiz-btn" onclick="setPriority('ease', this)">Easiest Setup</button>
      <button type="button" class="quiz-btn" onclick="setPriority('scale', this)">Enterprise Scale &amp; Integrations</button>
    </div>
    <div id="quiz-result" style="margin-top:14px;padding:12px 14px;background:var(--surface-2);border-radius:10px;font-size:0.94rem;"></div>
  </section>

  <!-- Scorecard -->
  <section id="scorecard" class="card" style="margin-bottom:24px;">
    <div style="display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:8px;margin-bottom:16px;">
      <h2 style="margin:0;font-size:1.25rem;">Head-to-Head Scorecard</h2>
      <div style="display:flex;gap:12px;font-size:0.84rem;font-weight:700;">
        <span style="color:var(--primary);">&#9632; {esc(tool_a)}</span>
        <span style="color:var(--accent);">&#9632; {esc(tool_b)}</span>
      </div>
    </div>
    {score_rows_html}
    <p style="margin:16px 0 0;font-size:0.92rem;color:var(--muted);">
      <strong>Overall Pick:</strong> {esc(data.get("winner_overall", tool_a))} &mdash; {esc(data.get("winner_reason", ""))}
    </p>
  </section>

  <!-- Feature Comparison Table -->
  <section class="card" style="margin-bottom:24px;">
    <h2 style="margin:0 0 14px;font-size:1.25rem;">Side-by-Side Feature Comparison</h2>
    <div class="table-wrap">
      <table class="cmp-table">
        <thead>
          <tr>
            <th>Feature</th>
            <th>{esc(tool_a)}</th>
            <th>{esc(tool_b)}</th>
          </tr>
        </thead>
        <tbody>
          {table_rows_html}
        </tbody>
      </table>
    </div>
  </section>

  <!-- Team Cost Estimator -->
  <section id="pricing" class="card calc-box" style="margin-bottom:24px;">
    <h2 style="margin:0 0 6px;font-size:1.25rem;">Interactive Team Cost Estimator</h2>
    <p style="margin:0 0 14px;font-size:0.92rem;color:var(--muted);">Slide to match your team size and toggle annual billing ({int(disc_pct)}% est. savings).</p>
    <div style="display:flex;flex-wrap:wrap;align-items:center;justify-content:space-between;gap:16px;">
      <div style="flex:1 1 260px;">
        <label for="seats-range" style="font-weight:700;font-size:0.92rem;">Team Size: <span id="seats-val" style="color:var(--primary);">5 users</span></label>
        <input id="seats-range" type="range" min="1" max="50" value="5" oninput="updateCalc()" style="width:100%;margin-top:8px;">
      </div>
      <label style="display:flex;align-items:center;gap:8px;font-weight:600;font-size:0.92rem;cursor:pointer;">
        <input id="billing-annual" type="checkbox" checked onchange="updateCalc()"> Annual Billing (Save ~{int(disc_pct)}%)
      </label>
    </div>
    <div class="calc-grid">
      <div class="calc-result">
        <div style="font-weight:700;color:var(--muted);font-size:0.88rem;">{esc(tool_a)} Estimated Total</div>
        <div id="cost-a" class="price-big">$0/mo</div>
      </div>
      <div class="calc-result">
        <div style="font-weight:700;color:var(--muted);font-size:0.88rem;">{esc(tool_b)} Estimated Total</div>
        <div id="cost-b" class="price-big">$0/mo</div>
      </div>
    </div>
    <p id="calc-summary" style="margin:12px 0 0;font-weight:600;font-size:0.92rem;color:var(--primary-dark);"></p>
  </section>

  <!-- Pros & Cons -->
  <section id="pros-cons" class="grid-2" style="margin-bottom:24px;">
    <div class="card">
      <h2 style="margin:0;font-size:1.18rem;">{esc(tool_a)} Pros &amp; Cons</h2>
      <ul class="pc-list">{render_pc(data.get("pros_a", []), True)}{render_pc(data.get("cons_a", []), False)}</ul>
    </div>
    <div class="card">
      <h2 style="margin:0;font-size:1.18rem;">{esc(tool_b)} Pros &amp; Cons</h2>
      <ul class="pc-list">{render_pc(data.get("pros_b", []), True)}{render_pc(data.get("cons_b", []), False)}</ul>
    </div>
  </section>

  <!-- Deep Dive -->
  <section id="deep-dive" class="card" style="margin-bottom:24px;">
    <h2 style="margin:0 0 14px;font-size:1.25rem;">In-Depth Analysis</h2>
    {deep_html}
  </section>

  <!-- Newsletter / Deal Alerts -->
  <section class="sub-box" style="margin-bottom:24px;">
    <span class="pill pill-amber" style="margin-bottom:10px;">Free Weekly SaaS Deals</span>
    <h2 style="margin:0 0 6px;font-size:1.3rem;">Get Exclusive AI Tool Discounts &amp; New Comparisons</h2>
    <p style="margin:0;color:#cbd5e1;font-size:0.94rem;">Join founders and operators getting one concise weekly digest when top AI tools drop prices or launch free tiers.</p>
    <form class="sub-form" onsubmit="handleSubscribe(event)">
      <input id="sub-email" type="email" placeholder="Enter your work email..." required>
      <button type="submit" class="btn btn-primary">Subscribe Free &rarr;</button>
    </form>
    <div id="sub-msg" style="margin-top:10px;font-size:0.88rem;color:#a7f3d0;font-weight:600;"></div>
  </section>

  <!-- FAQ -->
  <section id="faq" style="margin-bottom:28px;">
    <h2 style="margin:0 0 14px;font-size:1.25rem;">Frequently Asked Questions</h2>
    {faq_html}
  </section>

  <!-- Related Comparisons -->
  {f'<section><h2 style="margin:0 0 14px;font-size:1.2rem;">Related Comparisons</h2><div class="grid-2">{related_html}</div></section>' if related_html else ''}
</main>

{render_footer()}

<!-- Sticky CTA Bar -->
<div class="sticky-cta">
  <div class="sticky-inner">
    <div style="font-weight:700;font-size:0.94rem;">Ready to choose between {esc(tool_a)} &amp; {esc(tool_b)}?</div>
    <div style="display:flex;gap:10px;">
      <a href="{esc(url_a)}" target="_blank" rel="noopener sponsored" class="btn btn-primary aff-btn" data-tool="{esc(tool_a)}" style="padding:8px 14px;font-size:0.88rem;">Try {esc(tool_a)}</a>
      <a href="{esc(url_b)}" target="_blank" rel="noopener sponsored" class="btn btn-secondary aff-btn" data-tool="{esc(tool_b)}" style="padding:8px 14px;font-size:0.88rem;">Try {esc(tool_b)}</a>
    </div>
  </div>
</div>

{js_script}
</body>
</html>
"""


def build_index_page(done_topics):
    categories = sorted({t.get("category", "AI & SaaS") for t in done_topics})
    cat_buttons = '<button class="cat-pill active" onclick="filterCat(\'all\', this)">All Categories</button>'
    for c in categories:
        cat_buttons += f'<button class="cat-pill" onclick="filterCat(\'{esc(c)}\', this)">{esc(c)}</button>'

    featured = [
        t for t in done_topics
        if t.get("featured") or t["tool_a"] in FEATURED_TOOLS or t["tool_b"] in FEATURED_TOOLS
    ][:6]

    def render_card(t):
        cat = t.get("category", "AI & SaaS")
        is_feat = "true" if (t.get("featured") or t["tool_a"] in FEATURED_TOOLS or t["tool_b"] in FEATURED_TOOLS) else "false"
        return f"""
        <a href="{esc(t['slug'])}.html" class="card guide-card" data-title="{esc(t['tool_a'].lower())} {esc(t['tool_b'].lower())} {esc(cat.lower())}" data-cat="{esc(cat)}" data-featured="{is_feat}" style="display:flex;flex-direction:column;justify-content:space-between;text-decoration:none;color:inherit;">
          <div>
            <div style="display:flex;align-items:center;justify-content:space-between;margin-bottom:14px;">
              <div style="display:flex;align-items:center;gap:8px;">
                {logo_img(t["tool_a"], t.get("url_a", ""), 36)}
                <span style="font-size:0.8rem;font-weight:800;color:var(--muted);">VS</span>
                {logo_img(t["tool_b"], t.get("url_b", ""), 36)}
              </div>
              <span class="pill pill-indigo">{esc(cat)}</span>
            </div>
            <h3 style="margin:0 0 6px;font-size:1.1rem;color:var(--text);">{esc(t["tool_a"])} vs {esc(t["tool_b"])}</h3>
            <p style="margin:0;font-size:0.88rem;color:var(--muted);">Pricing calculator, scorecard &amp; pros/cons breakdown.</p>
          </div>
          <div style="margin-top:16px;font-weight:700;font-size:0.88rem;color:var(--primary);">Read Comparison &rarr;</div>
        </a>
        """

    featured_html = "".join(render_card(t) for t in featured)
    all_cards_html = "".join(render_card(t) for t in done_topics)

    index_js = """
<script>
var currentCat = 'all';
function filterCat(cat, el) {
  currentCat = cat;
  document.querySelectorAll('.cat-pill').forEach(function(b) { b.classList.remove('active'); });
  if (el) el.classList.add('active');
  applyFilters();
}
function clearSearch() {
  document.getElementById('search-input').value = '';
  applyFilters();
}
function applyFilters() {
  var q = (document.getElementById('search-input').value || '').toLowerCase().trim();
  var sortMode = document.getElementById('sort-select').value;
  var grid = document.getElementById('all-guides-grid');
  var cards = Array.from(grid.querySelectorAll('.guide-card'));

  if (sortMode === 'az') {
    cards.sort(function(a, b) {
      return a.getAttribute('data-title').localeCompare(b.getAttribute('data-title'));
    });
  } else if (sortMode === 'featured') {
    cards.sort(function(a, b) {
      return (b.getAttribute('data-featured') === 'true' ? 1 : 0) - (a.getAttribute('data-featured') === 'true' ? 1 : 0);
    });
  }
  cards.forEach(function(c) { grid.appendChild(c); });

  var visible = 0;
  cards.forEach(function(card) {
    var title = card.getAttribute('data-title') || '';
    var cat = card.getAttribute('data-cat') || '';
    var matchQ = !q || title.indexOf(q) !== -1;
    var matchCat = currentCat === 'all' || cat === currentCat;
    if (matchQ && matchCat) {
      card.style.display = 'flex';
      visible++;
    } else {
      card.style.display = 'none';
    }
  });
  document.getElementById('result-count').textContent = 'Showing ' + visible + (visible === 1 ? ' guide' : ' guides');
}
applyFilters();
</script>
"""

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>{SITE_NAME} | Unbiased AI &amp; SaaS Software Comparisons (2026)</title>
  <meta name="description" content="Compare the best AI and SaaS tools side-by-side with interactive pricing calculators, feature scorecards, and honest pros &amp; cons.">
  <link rel="canonical" href="{SITE_URL}/">
  <link rel="icon" href="{FAVICON_DATA}">
  {ga_snippet()}
  <style>{BASE_CSS}</style>
</head>
<body>
{render_navbar("home")}

<section class="hero" style="padding-bottom:64px;">
  <div class="container">
    <span class="hero-badge">Updated Daily &middot; 2026 SaaS &amp; AI Directory</span>
    <h1>Find the Right AI &amp; SaaS Stack in Minutes</h1>
    <p>Side-by-side feature breakdowns, real team cost calculators, and transparent scorecards so you never overpay for software.</p>
  </div>
</section>

<main class="container">
  <div class="toolbar">
    <div class="search-wrap">
      <input id="search-input" type="text" class="search-input" placeholder="Search tools or categories (e.g. Notion, Webflow, Automation)..." oninput="applyFilters()">
      <button type="button" class="btn btn-outline" onclick="clearSearch()">Clear</button>
    </div>
    <select id="sort-select" class="select-sort" onchange="applyFilters()">
      <option value="featured">Sort: Featured First</option>
      <option value="az">Sort: A &rarr; Z</option>
    </select>
    <span id="result-count" style="font-size:0.88rem;font-weight:700;color:var(--muted);">Showing {len(done_topics)} guides</span>
  </div>

  <div class="cat-pills">{cat_buttons}</div>

  {f'<section id="featured" style="margin-bottom:36px;"><h2 style="margin:0 0 14px;font-size:1.3rem;">Top Featured Picks</h2><div class="grid-3">{featured_html}</div></section>' if featured_html else ''}

  <section>
    <h2 style="margin:0 0 14px;font-size:1.3rem;">All Software Comparisons</h2>
    <div id="all-guides-grid" class="grid-3">
      {all_cards_html}
    </div>
  </section>
</main>

{render_footer()}
{index_js}
</body>
</html>
"""


def build_about_page():
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>Methodology &amp; Affiliate Disclosure | {SITE_NAME}</title>
  <meta name="description" content="How {SITE_NAME} evaluates AI and SaaS tools, calculates team pricing, and handles affiliate partnerships.">
  <link rel="canonical" href="{SITE_URL}/about.html">
  <link rel="icon" href="{FAVICON_DATA}">
  {ga_snippet()}
  <style>{BASE_CSS}</style>
</head>
<body>
{render_navbar("about")}
<section class="hero">
  <div class="container">
    <h1>Methodology &amp; Affiliate Disclosure</h1>
    <p>How we compare software tools and keep this directory free to use.</p>
  </div>
</section>
<main class="container" style="margin-top:28px;">
  <div class="card">
    <h2>How We Evaluate Tools</h2>
    <p>Every comparison on {SITE_NAME} evaluates software across four core dimensions: <strong>Ease of Use</strong>, <strong>AI &amp; Automation Capabilities</strong>, <strong>Value for Money</strong>, and <strong>Integrations &amp; Scale</strong>. Our interactive team cost calculators use public starting tier rates to help you estimate annual budgets before committing.</p>
    <h2>Affiliate Disclosure (FTC Compliance)</h2>
    <p>{SITE_NAME} participates in affiliate marketing programs with SaaS vendors and networks (including PartnerStack and others). When you click a referral link on our site and sign up or purchase a subscription, we may earn a commission at <strong>zero additional cost to you</strong>.</p>
    <p>Affiliate relationships never dictate our scorecard ratings or pros/cons—every guide highlights clear trade-offs so you can choose the tool that actually fits your workflow.</p>
  </div>
</main>
{render_footer()}
</body>
</html>
"""


def build_sitemap_and_robots(done_topics):
    today = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    urls = [
        f"  <url><loc>{SITE_URL}/</loc><lastmod>{today}</lastmod><priority>1.0</priority></url>",
        f"  <url><loc>{SITE_URL}/about.html</loc><lastmod>{today}</lastmod><priority>0.5</priority></url>",
    ]
    for t in done_topics:
        urls.append(f"  <url><loc>{SITE_URL}/{esc(t['slug'])}.html</loc><lastmod>{today}</lastmod><priority>0.8</priority></url>")

    sitemap = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="[http://www.sitemaps.org/schemas/sitemap/0.9](http://www.sitemaps.org/schemas/sitemap/0.9)">\n' + "\n".join(urls) + "\n</urlset>\n"
    with open("sitemap.xml", "w", encoding="utf-8") as f:
        f.write(sitemap)

    robots = f"User-agent: *\nAllow: /\nSitemap: {SITE_URL}/sitemap.xml\n"
    with open("robots.txt", "w", encoding="utf-8") as f:
        f.write(robots)


def main():
    os.makedirs(DATA_DIR, exist_ok=True)
    with open(TOPICS_FILE, "r", encoding="utf-8") as f:
        topics = json.load(f)

    if REBUILD_ALL:
        print("REBUILD_ALL=true: Rebuilding all published pages...")
        done_topics = [t for t in topics if t.get("done")]
        for i, topic in enumerate(done_topics):
            cache_path = os.path.join(DATA_DIR, f"{topic['slug']}.json")
            if os.path.exists(cache_path):
                with open(cache_path, "r", encoding="utf-8") as cf:
                    data = json.load(cf)
                print(f"[{i+1}/{len(done_topics)}] Loaded cache for {topic['slug']}")
            else:
                print(f"[{i+1}/{len(done_topics)}] Generating via Gemini for {topic['slug']}...")
                data = generate_comparison_data(topic)
                with open(cache_path, "w", encoding="utf-8") as cf:
                    json.dump(data, cf, indent=2, ensure_ascii=False)
                if i < len(done_topics) - 1:
                    time.sleep(5)  # Respect Gemini Free Tier RPM limits

            page_html = build_comparison_page(topic, data, done_topics)
            with open(f"{topic['slug']}.html", "w", encoding="utf-8") as pf:
                pf.write(page_html)
    else:
        pending = [t for t in topics if not t.get("done")]
        if not pending:
            topics = refill_topics(topics)
            pending = [t for t in topics if not t.get("done")]

        if pending:
            topic = pending[0]
            print(f"Generating new page: {topic['slug']}...")
            data = generate_comparison_data(topic)
            cache_path = os.path.join(DATA_DIR, f"{topic['slug']}.json")
            with open(cache_path, "w", encoding="utf-8") as cf:
                json.dump(data, cf, indent=2, ensure_ascii=False)
            topic["done"] = True
            done_topics = [t for t in topics if t.get("done")]
            page_html = build_comparison_page(topic, data, done_topics)
            with open(f"{topic['slug']}.html", "w", encoding="utf-8") as pf:
                pf.write(page_html)
        else:
            done_topics = [t for t in topics if t.get("done")]

    with open(TOPICS_FILE, "w", encoding="utf-8") as f:
        json.dump(topics, f, indent=2, ensure_ascii=False)

    done_topics = [t for t in topics if t.get("done")]
    with open("index.html", "w", encoding="utf-8") as f:
        f.write(build_index_page(done_topics))
    with open("about.html", "w", encoding="utf-8") as f:
        f.write(build_about_page())
    build_sitemap_and_robots(done_topics)
    print(f"Build complete! Total published comparisons: {len(done_topics)}")


if __name__ == "__main__":
    main()
