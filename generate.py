import html
import json
import os
import time
from datetime import datetime, timezone
from urllib.parse import urlparse
from google import genai
from google.genai import types

TOPICS_FILE = "topics.json"
POSTS_DIR = "posts"
DEFAULT_GA_ID = ""  # Optional: paste your "G-XXXXXXXXXX" here or set GA_MEASUREMENT_ID in GitHub Variables

HIGH_VALUE_TOOLS = {"notion", "notion ai", "webflow", "getresponse", "surfer", "surfer seo", "activecampaign", "monday.com", "clickup", "clickup brain", "descript"}

TOOL_DOMAINS = {
    "make": "make.com",
    "zapier": "zapier.com",
    "cursor": "cursor.com",
    "windsurf": "codeium.com",
    "notion ai": "notion.so",
    "notion": "notion.so",
    "clickup brain": "clickup.com",
    "clickup": "clickup.com",
    "synthesia": "synthesia.io",
    "heygen": "heygen.com",
    "perplexity": "perplexity.ai",
    "chatgpt": "chatgpt.com",
    "n8n": "n8n.io",
    "elevenlabs": "elevenlabs.io",
    "murf ai": "murf.ai",
    "descript": "descript.com",
    "capcut": "capcut.com",
    "runway": "runwayml.com",
    "kling ai": "klingai.com",
    "midjourney": "midjourney.com",
    "ideogram": "ideogram.ai",
    "jasper": "jasper.ai",
    "copy.ai": "copy.ai",
    "grammarly": "grammarly.com",
    "quillbot": "quillbot.com",
    "otter.ai": "otter.ai",
    "fireflies.ai": "fireflies.ai",
    "beehiiv": "beehiiv.com",
    "kit (convertkit)": "kit.com",
    "getresponse": "getresponse.com",
    "activecampaign": "activecampaign.com",
    "hubspot": "hubspot.com",
    "pipedrive": "pipedrive.com",
    "monday.com": "monday.com",
    "asana": "asana.com",
    "webflow": "webflow.com",
    "framer": "framer.com",
    "shopify": "shopify.com",
    "woocommerce": "woocommerce.com",
    "supabase": "supabase.com",
    "firebase": "firebase.google.com",
    "vercel": "vercel.com",
    "netlify": "netlify.com",
    "semrush": "semrush.com",
    "ahrefs": "ahrefs.com",
    "surfer seo": "surferseo.com",
    "surfer": "surferseo.com",
    "frase": "frase.io",
    "canva": "canva.com",
    "adobe express": "adobe.com",
    "loom": "loom.com",
    "tella": "tella.tv",
    "airtable": "airtable.com",
    "1password": "1password.com",
    "bitwarden": "bitwarden.com",
    "nordvpn": "nordvpn.com",
    "surfshark": "surfshark.com",
}

FAVICON_SVG = (
    "data:image/svg+xml,"
    "%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 64 64'%3E"
    "%3Crect x='4' y='10' width='25' height='44' rx='6' fill='%232563eb'/%3E"
    "%3Crect x='35' y='10' width='25' height='44' rx='6' fill='%234338ca'/%3E"
    "%3Cpath d='M32 22l3 7 7 3-7 3-3 7-3-7-7-3 7-3z' fill='%23ffffff'/%3E"
    "%3C/svg%3E"
)

LOGO_INLINE = (
    '<svg width="26" height="26" viewBox="0 0 64 64" fill="none" xmlns="http://www.w3.org/2000/svg">'
    '<rect x="4" y="10" width="25" height="44" rx="6" fill="#2563eb"/>'
    '<rect x="35" y="10" width="25" height="44" rx="6" fill="#4f46e5"/>'
    '<path d="M32 22l3 7 7 3-7 3-3 7-3-7-7-3 7-3z" fill="#ffffff"/>'
    '</svg>'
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
  <link rel="preconnect" href="https://fonts.googleapis.com" />
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
  <link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap" rel="stylesheet" />
  <script type="application/ld+json">__FAQ_SCHEMA__</script>
  __GA_SNIPPET__
  <style>
    :root { --bg: #f8fafc; --card: #ffffff; --text: #0f172a; --muted: #64748b; --border: #e2e8f0; --primary: #2563eb; --indigo: #4f46e5; }
    * { box-sizing: border-box; }
    html { scroll-behavior: smooth; }
    body { font-family: 'Inter', system-ui, -apple-system, sans-serif; background: var(--bg); color: var(--text); margin: 0; line-height: 1.65; -webkit-font-smoothing: antialiased; padding-bottom: 82px; }
    header { position: sticky; top: 0; z-index: 20; background: rgba(255,255,255,0.88); backdrop-filter: blur(12px); border-bottom: 1px solid var(--border); padding: 14px 20px; }
    .nav { max-width: 920px; margin: 0 auto; display: flex; justify-content: space-between; align-items: center; gap: 12px; }
    .brand { display: inline-flex; align-items: center; gap: 10px; font-weight: 700; color: var(--text); text-decoration: none; font-size: 1rem; letter-spacing: -0.01em; }
    .nav-actions { display: flex; align-items: center; gap: 8px; }
    .back-btn, .copy-btn { color: var(--primary); text-decoration: none; font-size: 0.85rem; font-weight: 600; padding: 6px 12px; border-radius: 8px; background: #eff6ff; border: none; cursor: pointer; transition: background 0.15s; }
    .back-btn:hover, .copy-btn:hover { background: #dbeafe; }
    main { max-width: 920px; margin: 32px auto; padding: 0 20px; }
    .article-card { background: var(--card); border: 1px solid var(--border); border-radius: 16px; padding: 36px; box-shadow: 0 4px 20px rgba(15,23,42,0.04); }
    .badge { display: inline-block; background: #eef2ff; color: var(--indigo); font-size: 0.78rem; font-weight: 700; padding: 5px 12px; border-radius: 999px; letter-spacing: 0.02em; text-transform: uppercase; }
    h1 { margin: 14px 0 8px; font-size: 2.1rem; line-height: 1.22; letter-spacing: -0.025em; font-weight: 800; }
    .meta { color: var(--muted); font-size: 0.9rem; margin-bottom: 18px; }
    .jump-nav { display: flex; flex-wrap: wrap; gap: 8px; margin-bottom: 24px; }
    .jump-nav a { font-size: 0.82rem; font-weight: 600; color: #334155; background: #f1f5f9; padding: 5px 12px; border-radius: 999px; text-decoration: none; transition: all 0.15s; }
    .jump-nav a:hover { background: #e2e8f0; color: var(--primary); }
    .verdict { background: linear-gradient(135deg, #eff6ff 0%, #eef2ff 100%); padding: 18px 22px; border-left: 4px solid var(--primary); border-radius: 10px; margin-bottom: 28px; font-size: 1rem; }
    h2 { font-size: 1.35rem; letter-spacing: -0.015em; margin: 32px 0 14px; scroll-margin-top: 76px; }
    .quiz-box { background: linear-gradient(135deg, #f8fafc 0%, #eff6ff 100%); border: 1px solid #bfdbfe; border-radius: 14px; padding: 22px 24px; margin-bottom: 28px; }
    .quiz-box h3 { margin: 0 0 10px; font-size: 1.08rem; }
    .quiz-opts { display: flex; flex-wrap: wrap; gap: 10px; margin-bottom: 14px; }
    .quiz-btn { background: #fff; border: 1px solid var(--border); padding: 8px 14px; border-radius: 9px; font-size: 0.88rem; font-weight: 600; cursor: pointer; color: var(--text); transition: all 0.15s; }
    .quiz-btn:hover, .quiz-btn.active { background: var(--primary); color: #fff; border-color: var(--primary); }
    .quiz-result { background: #fff; border: 1px solid var(--border); border-radius: 10px; padding: 14px 16px; display: none; align-items: center; justify-content: space-between; flex-wrap: wrap; gap: 12px; }
    .quiz-result.show { display: flex; }
    .scorecard { background: #f8fafc; border: 1px solid var(--border); border-radius: 14px; padding: 20px 24px; margin-bottom: 28px; }
    .score-row { margin-bottom: 14px; }
    .score-row:last-child { margin-bottom: 0; }
    .score-label { display: flex; justify-content: space-between; font-size: 0.88rem; font-weight: 600; margin-bottom: 6px; }
    .bars { display: grid; grid-template-columns: 1fr 1fr; gap: 10px; }
    .bar-track { background: #e2e8f0; height: 8px; border-radius: 999px; overflow: hidden; }
    .bar-a { background: var(--primary); height: 100%; border-radius: 999px; }
    .bar-b { background: var(--indigo); height: 100%; border-radius: 999px; }
    .table-wrap { overflow-x: auto; border: 1px solid var(--border); border-radius: 12px; margin-bottom: 32px; }
    table { width: 100%; border-collapse: collapse; min-width: 520px; }
    th, td { padding: 14px 16px; text-align: left; border-bottom: 1px solid var(--border); font-size: 0.95rem; }
    tr:last-child td { border-bottom: none; }
    th { background: #f8fafc; font-weight: 700; color: #334155; font-size: 0.9rem; text-transform: uppercase; letter-spacing: 0.03em; }
    tbody tr:nth-child(even) { background: #fcfcfd; }
    .grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(270px, 1fr)); gap: 20px; margin: 24px 0 36px; }
    .card { border: 1px solid var(--border); border-radius: 14px; padding: 24px; background: #ffffff; display: flex; flex-direction: column; justify-content: space-between; box-shadow: 0 2px 10px rgba(15,23,42,0.03); }
    .card.a { border-top: 4px solid var(--primary); }
    .card.b { border-top: 4px solid var(--indigo); }
    .card-head { display: flex; align-items: center; justify-content: space-between; gap: 8px; margin-bottom: 14px; }
    .card-title { display: flex; align-items: center; gap: 10px; }
    .card-title img { width: 28px; height: 28px; border-radius: 7px; border: 1px solid var(--border); background: #fff; padding: 2px; object-fit: contain; }
    .tier-pill { font-size: 0.72rem; font-weight: 700; background: #ecfdf5; color: #059669; padding: 3px 9px; border-radius: 999px; white-space: nowrap; }
    .card h3 { margin: 0; font-size: 1.15rem; }
    .card ul { list-style: none; padding: 0; margin: 0 0 22px; }
    .card li { position: relative; padding-left: 24px; margin-bottom: 10px; color: #334155; font-size: 0.95rem; }
    .card li::before { content: "✓"; position: absolute; left: 0; color: #10b981; font-weight: 800; }
    .btn { display: inline-block; background: linear-gradient(135deg, #2563eb 0%, #4f46e5 100%); color: #fff; padding: 12px 18px; border-radius: 10px; text-decoration: none; font-weight: 600; text-align: center; box-shadow: 0 4px 12px rgba(37,99,235,0.22); transition: transform 0.12s, box-shadow 0.12s; }
    .btn:hover { transform: translateY(-1px); box-shadow: 0 6px 16px rgba(37,99,235,0.3); }
    .btn-block { display: block; width: 100%; }
    .calc-box { background: #f8fafc; border: 1px solid var(--border); border-radius: 14px; padding: 24px; margin: 28px 0 34px; }
    .calc-controls { display: flex; flex-wrap: wrap; gap: 20px; align-items: center; justify-content: space-between; margin-bottom: 18px; }
    .calc-slider { flex: 1; min-width: 220px; }
    .calc-slider label { display: flex; justify-content: space-between; font-weight: 600; font-size: 0.92rem; margin-bottom: 8px; }
    .calc-slider input[type="range"] { width: 100%; accent-color: var(--primary); cursor: pointer; }
    .billing-toggle { display: inline-flex; background: #e2e8f0; padding: 4px; border-radius: 10px; }
    .billing-toggle button { border: none; background: transparent; padding: 7px 14px; border-radius: 7px; font-size: 0.85rem; font-weight: 600; color: #475569; cursor: pointer; }
    .billing-toggle button.active { background: #fff; color: var(--text); box-shadow: 0 1px 4px rgba(0,0,0,0.08); }
    .calc-results { display: grid; grid-template-columns: repeat(auto-fit, minmax(220px, 1fr)); gap: 14px; }
    .calc-res { background: #fff; border: 1px solid var(--border); border-radius: 10px; padding: 16px; }
    .calc-res .name { font-size: 0.85rem; color: var(--muted); font-weight: 600; }
    .calc-res .amt { font-size: 1.6rem; font-weight: 800; color: var(--text); margin: 4px 0; }
    .calc-res .sub { font-size: 0.8rem; color: var(--muted); }
    .calc-note { font-size: 0.8rem; color: var(--muted); margin: 12px 0 0; }
    details.faq { border: 1px solid var(--border); border-radius: 10px; padding: 14px 18px; margin-bottom: 12px; background: #fcfcfd; }
    details.faq summary { font-weight: 600; cursor: pointer; list-style: none; display: flex; justify-content: space-between; align-items: center; }
    details.faq summary::after { content: "+"; font-size: 1.2rem; color: var(--muted); font-weight: 500; }
    details.faq[open] summary::after { content: "−"; }
    details.faq p { margin: 10px 0 0; color: #475569; font-size: 0.95rem; }
    .related { margin-top: 28px; background: var(--card); border: 1px solid var(--border); border-radius: 16px; padding: 24px 32px; }
    .related h2 { margin: 0 0 14px; font-size: 1.15rem; }
    .related-grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(220px, 1fr)); gap: 12px; }
    .related-item { display: block; padding: 12px 14px; border: 1px solid var(--border); border-radius: 10px; text-decoration: none; color: var(--text); font-weight: 600; font-size: 0.92rem; transition: border-color 0.15s; }
    .related-item:hover { border-color: var(--primary); color: var(--primary); }
    .related-item span { display: block; font-size: 0.78rem; color: var(--muted); font-weight: 500; margin-top: 2px; }
    .sticky-cta { position: fixed; bottom: 0; left: 0; right: 0; z-index: 30; background: rgba(15,23,42,0.94); backdrop-filter: blur(10px); border-top: 1px solid rgba(255,255,255,0.1); padding: 10px 20px; }
    .sticky-inner { max-width: 920px; margin: 0 auto; display: flex; align-items: center; justify-content: space-between; gap: 12px; flex-wrap: wrap; }
    .sticky-label { color: #e2e8f0; font-size: 0.88rem; font-weight: 600; }
    .sticky-btns { display: flex; gap: 10px; }
    .sticky-btns a { padding: 8px 16px; font-size: 0.85rem; border-radius: 8px; }
    footer { max-width: 920px; margin: 32px auto 24px; padding: 0 20px; color: var(--muted); font-size: 0.85rem; text-align: center; }
    footer a { color: var(--muted); }
    @media (max-width: 640px) { .article-card { padding: 22px; } h1 { font-size: 1.6rem; } .sticky-label { display: none; } .sticky-inner { justify-content: center; } }
  </style>
</head>
<body>
  <header>
    <div class="nav">
      <a class="brand" href="../index.html">__LOGO__ <span>AI &amp; SaaS Comparisons</span></a>
      <div class="nav-actions">
        <button type="button" class="copy-btn" id="copyLinkBtn">Share Link</button>
        <a class="back-btn" href="../index.html">&larr; All</a>
      </div>
    </div>
  </header>
  <main>
    <article class="article-card">
      <span class="badge">__CATEGORY__</span>
      <h1>__TITLE__</h1>
      <p class="meta">Updated __TODAY__ &middot; Independent Software Review</p>
      <div class="jump-nav">
        <a href="#sec-quiz">Quick Finder</a>
        <a href="#sec-scores">Scorecard</a>
        <a href="#sec-table">Comparison Table</a>
        <a href="#sec-calc">Cost Estimator</a>
        <a href="#sec-faq">FAQ</a>
      </div>
      <div class="verdict"><strong>Quick Verdict:</strong> __VERDICT__</div>

      <section id="sec-quiz" class="quiz-box">
        <h3>Which one fits you best? Pick your top priority:</h3>
        <div class="quiz-opts">
          <button type="button" class="quiz-btn" data-pick="free">Best Free / Budget Option</button>
          <button type="button" class="quiz-btn" data-pick="ai">Strongest AI &amp; Automation</button>
          <button type="button" class="quiz-btn" data-pick="easy">Easiest for Beginners</button>
        </div>
        <div class="quiz-result" id="quizResult">
          <div id="quizText" style="font-size:0.94rem;font-weight:600;"></div>
          <a id="quizLink" class="btn aff-btn" data-tool="" href="#" target="_blank" rel="nofollow sponsored noopener">Start Free &rarr;</a>
        </div>
      </section>

      <h2 id="sec-scores">Quick Scorecard</h2>
      <div class="scorecard">__SCORES_HTML__</div>

      <h2 id="sec-table">Side-by-Side Comparison</h2>
      <div class="table-wrap">
        <table>
          <thead><tr><th>Feature</th><th>__TOOL_A__</th><th>__TOOL_B__</th></tr></thead>
          <tbody>__ROWS_HTML__</tbody>
        </table>
      </div>
      <div class="grid">
        <div class="card a">
          <div>
            <div class="card-head">
              <div class="card-title">__LOGO_A__<h3>__TOOL_A__</h3></div>
              __BADGE_A__
            </div>
            <ul>__PROS_A__</ul>
          </div>
          <a class="btn btn-block aff-btn" data-tool="__TOOL_A__" href="__URL_A__" target="_blank" rel="nofollow sponsored noopener">Try __TOOL_A__ Free &rarr;</a>
        </div>
        <div class="card b">
          <div>
            <div class="card-head">
              <div class="card-title">__LOGO_B__<h3>__TOOL_B__</h3></div>
              __BADGE_B__
            </div>
            <ul>__PROS_B__</ul>
          </div>
          <a class="btn btn-block aff-btn" data-tool="__TOOL_B__" href="__URL_B__" target="_blank" rel="nofollow sponsored noopener">Try __TOOL_B__ Free &rarr;</a>
        </div>
      </div>

      <h2 id="sec-calc">Team Cost Estimator</h2>
      <div class="calc-box">
        <div class="calc-controls">
          <div class="calc-slider">
            <label for="seatsRange"><span>Team Size / Seats</span><span id="seatsLabel">5 users</span></label>
            <input type="range" id="seatsRange" min="1" max="50" value="5" />
          </div>
          <div class="billing-toggle">
            <button type="button" class="active" data-bill="monthly">Monthly</button>
            <button type="button" data-bill="annual">Annual (~20% off)</button>
          </div>
        </div>
        <div class="calc-results">
          <div class="calc-res">
            <div class="name">__TOOL_A__ (Est. Paid Tier)</div>
            <div class="amt" id="costA">$0/mo</div>
            <div class="sub" id="subA">Estimated starter plan</div>
          </div>
          <div class="calc-res">
            <div class="name">__TOOL_B__ (Est. Paid Tier)</div>
            <div class="amt" id="costB">$0/mo</div>
            <div class="sub" id="subB">Estimated starter plan</div>
          </div>
        </div>
        <p class="calc-note">Estimates are based on typical entry paid tiers; always verify current pricing on each vendor's official site.</p>
      </div>

      <h2 id="sec-faq">Frequently Asked Questions</h2>
      __FAQS_HTML__
    </article>
    __RELATED_HTML__
  </main>
  <footer>
    <p><strong>Affiliate Disclosure:</strong> Some links on this page are affiliate links. If you sign up or purchase through them, we may earn a commission at no extra cost to you.</p>
    <p>&copy; __YEAR__ AI &amp; SaaS Tool Comparisons &middot; <a href="../about.html">About &amp; Methodology</a></p>
  </footer>
  <div class="sticky-cta">
    <div class="sticky-inner">
      <span class="sticky-label">Ready to test? Compare live plans:</span>
      <div class="sticky-btns">
        <a class="btn aff-btn" data-tool="__TOOL_A__" href="__URL_A__" target="_blank" rel="nofollow sponsored noopener">Try __TOOL_A__ &rarr;</a>
        <a class="btn aff-btn" data-tool="__TOOL_B__" href="__URL_B__" target="_blank" rel="nofollow sponsored noopener">Try __TOOL_B__ &rarr;</a>
      </div>
    </div>
  </div>
  <script>
    (function() {
      const baseA = __PRICE_A__;
      const baseB = __PRICE_B__;
      const range = document.getElementById('seatsRange');
      const label = document.getElementById('seatsLabel');
      const costA = document.getElementById('costA');
      const costB = document.getElementById('costB');
      const subA = document.getElementById('subA');
      const subB = document.getElementById('subB');
      const btns = document.querySelectorAll('.billing-toggle button');
      let mult = 1.0;

      function update() {
        const seats = parseInt(range.value, 10);
        label.textContent = seats + (seats === 1 ? ' user' : ' users');
        const totA = Math.round(baseA * seats * mult);
        const totB = Math.round(baseB * seats * mult);
        costA.textContent = baseA > 0 ? '$' + totA + '/mo' : 'Free / Custom';
        costB.textContent = baseB > 0 ? '$' + totB + '/mo' : 'Free / Custom';
        subA.textContent = baseA > 0 ? '~$' + (totA * 12) + '/year billed ' + (mult < 1 ? 'annually' : 'monthly') : 'Check official site for tiers';
        subB.textContent = baseB > 0 ? '~$' + (totB * 12) + '/year billed ' + (mult < 1 ? 'annually' : 'monthly') : 'Check official site for tiers';
      }

      range.addEventListener('input', update);
      btns.forEach(b => b.addEventListener('click', () => {
        btns.forEach(x => x.classList.remove('active'));
        b.classList.add('active');
        mult = b.dataset.bill === 'annual' ? 0.8 : 1.0;
        update();
      }));
      update();

      const quizMap = __QUIZ_JSON__;
      const qBtns = document.querySelectorAll('.quiz-btn');
      const qRes = document.getElementById('quizResult');
      const qText = document.getElementById('quizText');
      const qLink = document.getElementById('quizLink');
      qBtns.forEach(b => b.addEventListener('click', () => {
        qBtns.forEach(x => x.classList.remove('active'));
        b.classList.add('active');
        const pick = quizMap[b.dataset.pick];
        qText.textContent = 'Recommended pick: ' + pick.name + ' — ' + pick.reason;
        qLink.href = pick.url;
        qLink.dataset.tool = pick.name;
        qLink.textContent = 'Try ' + pick.name + ' →';
        qRes.classList.add('show');
      }));

      const copyBtn = document.getElementById('copyLinkBtn');
      copyBtn.addEventListener('click', () => {
        navigator.clipboard.writeText(window.location.href).then(() => {
          copyBtn.textContent = 'Copied!';
          setTimeout(() => { copyBtn.textContent = 'Share Link'; }, 1800);
        });
      });

      document.querySelectorAll('.aff-btn').forEach(el => {
        el.addEventListener('click', () => {
          if (typeof gtag === 'function') {
            gtag('event', 'affiliate_click', { tool_name: el.dataset.tool });
          }
        });
      });
    })();
  </script>
</body>
</html>"""

ALT_TEMPLATE = """<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>__TITLE__</title>
  <meta name="description" content="__META_DESC__" />
  __CANONICAL_TAG__
  <link rel="icon" type="image/svg+xml" href="__FAVICON__" />
  <link rel="preconnect" href="https://fonts.googleapis.com" />
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
  <link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap" rel="stylesheet" />
  <script type="application/ld+json">__FAQ_SCHEMA__</script>
  __GA_SNIPPET__
  <style>
    :root { --bg: #f8fafc; --card: #ffffff; --text: #0f172a; --muted: #64748b; --border: #e2e8f0; --primary: #2563eb; --indigo: #4f46e5; }
    * { box-sizing: border-box; }
    body { font-family: 'Inter', system-ui, -apple-system, sans-serif; background: var(--bg); color: var(--text); margin: 0; line-height: 1.65; }
    header { position: sticky; top: 0; z-index: 20; background: rgba(255,255,255,0.88); backdrop-filter: blur(12px); border-bottom: 1px solid var(--border); padding: 14px 20px; }
    .nav { max-width: 920px; margin: 0 auto; display: flex; justify-content: space-between; align-items: center; }
    .brand { display: inline-flex; align-items: center; gap: 10px; font-weight: 700; color: var(--text); text-decoration: none; }
    .back-btn { color: var(--primary); text-decoration: none; font-size: 0.88rem; font-weight: 600; padding: 6px 12px; border-radius: 8px; background: #eff6ff; }
    main { max-width: 920px; margin: 32px auto; padding: 0 20px; }
    .article-card { background: var(--card); border: 1px solid var(--border); border-radius: 16px; padding: 36px; box-shadow: 0 4px 20px rgba(15,23,42,0.04); }
    .badge { display: inline-block; background: #eef2ff; color: var(--indigo); font-size: 0.78rem; font-weight: 700; padding: 5px 12px; border-radius: 999px; text-transform: uppercase; }
    h1 { margin: 14px 0 8px; font-size: 2.05rem; font-weight: 800; letter-spacing: -0.025em; }
    .meta { color: var(--muted); font-size: 0.9rem; margin-bottom: 24px; }
    .verdict { background: linear-gradient(135deg, #eff6ff 0%, #eef2ff 100%); padding: 18px 22px; border-left: 4px solid var(--primary); border-radius: 10px; margin-bottom: 28px; }
    .alt-card { border: 1px solid var(--border); border-radius: 14px; padding: 24px; margin-bottom: 20px; background: #fff; }
    .alt-head { display: flex; align-items: center; justify-content: space-between; flex-wrap: wrap; gap: 12px; margin-bottom: 12px; }
    .alt-title { display: flex; align-items: center; gap: 10px; font-size: 1.25rem; font-weight: 700; }
    .alt-title img { width: 30px; height: 30px; border-radius: 8px; border: 1px solid var(--border); padding: 2px; object-fit: contain; }
    .btn { display: inline-block; background: linear-gradient(135deg, #2563eb 0%, #4f46e5 100%); color: #fff; padding: 10px 18px; border-radius: 9px; text-decoration: none; font-weight: 600; font-size: 0.92rem; }
    details.faq { border: 1px solid var(--border); border-radius: 10px; padding: 14px 18px; margin-bottom: 12px; background: #fcfcfd; }
    details.faq summary { font-weight: 600; cursor: pointer; }
    footer { max-width: 920px; margin: 32px auto 48px; padding: 0 20px; color: var(--muted); font-size: 0.85rem; text-align: center; }
    footer a { color: var(--muted); }
  </style>
</head>
<body>
  <header>
    <div class="nav">
      <a class="brand" href="../index.html">__LOGO__ <span>AI &amp; SaaS Comparisons</span></a>
      <a class="back-btn" href="../index.html">&larr; All Comparisons</a>
    </div>
  </header>
  <main>
    <article class="article-card">
      <span class="badge">__CATEGORY__</span>
      <h1>__TITLE__</h1>
      <p class="meta">Updated __TODAY__ &middot; Alternatives Roundup</p>
      <div class="verdict"><strong>Overview:</strong> __VERDICT__</div>
      __ALTS_HTML__
      <h2>Frequently Asked Questions</h2>
      __FAQS_HTML__
    </article>
  </main>
  <footer>
    <p><strong>Affiliate Disclosure:</strong> Some links on this page are affiliate links. If you sign up or purchase through them, we may earn a commission at no extra cost to you.</p>
    <p>&copy; __YEAR__ AI &amp; SaaS Tool Comparisons &middot; <a href="../about.html">About &amp; Methodology</a></p>
  </footer>
  <script>
    document.querySelectorAll('.aff-btn').forEach(el => {
      el.addEventListener('click', () => {
        if (typeof gtag === 'function') gtag('event', 'affiliate_click', { tool_name: el.dataset.tool });
      });
    });
  </script>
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
  <link rel="preconnect" href="https://fonts.googleapis.com" />
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
  <link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap" rel="stylesheet" />
  __GA_SNIPPET__
  <style>
    :root { --bg: #f8fafc; --card: #ffffff; --text: #0f172a; --muted: #64748b; --border: #e2e8f0; --primary: #2563eb; --indigo: #4f46e5; }
    * { box-sizing: border-box; }
    body { font-family: 'Inter', system-ui, -apple-system, sans-serif; background: var(--bg); color: var(--text); margin: 0; line-height: 1.6; -webkit-font-smoothing: antialiased; }
    header { position: sticky; top: 0; z-index: 20; background: rgba(15,23,42,0.85); backdrop-filter: blur(12px); border-bottom: 1px solid rgba(255,255,255,0.08); padding: 14px 20px; }
    .nav { max-width: 1020px; margin: 0 auto; display: flex; justify-content: space-between; align-items: center; }
    .brand { display: inline-flex; align-items: center; gap: 10px; font-weight: 700; color: #fff; text-decoration: none; font-size: 1rem; }
    .count-pill { background: rgba(255,255,255,0.12); color: #e2e8f0; font-size: 0.78rem; font-weight: 600; padding: 4px 10px; border-radius: 999px; }
    .hero { background: radial-gradient(circle at top center, #1e3a8a 0%, #0f172a 75%); color: #fff; padding: 60px 20px 52px; text-align: center; }
    .hero-pill { display: inline-block; background: rgba(59,130,246,0.2); border: 1px solid rgba(96,165,250,0.35); color: #93c5fd; font-size: 0.8rem; font-weight: 600; padding: 5px 14px; border-radius: 999px; margin-bottom: 16px; }
    .hero h1 { margin: 0 0 12px; font-size: 2.5rem; letter-spacing: -0.03em; font-weight: 800; }
    .hero p { margin: 0 auto 26px; max-width: 580px; color: #cbd5e1; font-size: 1.05rem; }
    .search-box { max-width: 540px; margin: 0 auto 28px; position: relative; display: flex; align-items: center; }
    .search-box svg { position: absolute; left: 16px; color: #94a3b8; pointer-events: none; }
    .search-box input { width: 100%; padding: 14px 72px 14px 44px; border-radius: 12px; border: 1px solid rgba(255,255,255,0.15); background: rgba(255,255,255,0.96); font-size: 0.98rem; outline: none; box-shadow: 0 12px 30px rgba(0,0,0,0.25); }
    .clear-btn { position: absolute; right: 10px; background: #e2e8f0; border: none; color: #334155; font-size: 0.78rem; font-weight: 600; padding: 6px 10px; border-radius: 7px; cursor: pointer; display: none; }
    .logo-strip { display: flex; justify-content: center; align-items: center; gap: 12px; flex-wrap: wrap; max-width: 680px; margin: 0 auto; }
    .logo-strip img { width: 34px; height: 34px; border-radius: 9px; background: #fff; padding: 4px; box-shadow: 0 4px 10px rgba(0,0,0,0.25); object-fit: contain; }
    main { max-width: 1020px; margin: 36px auto; padding: 0 20px; }
    .section-title { font-size: 1.15rem; font-weight: 700; margin: 0 0 14px; display: flex; align-items: center; gap: 8px; }
    .featured-wrap { margin-bottom: 36px; }
    .toolbar { display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap; gap: 12px; margin-bottom: 14px; }
    .result-meta { font-size: 0.88rem; color: var(--muted); font-weight: 600; }
    .sort-select { padding: 6px 12px; border-radius: 8px; border: 1px solid var(--border); background: #fff; font-size: 0.85rem; font-weight: 600; color: var(--text); cursor: pointer; }
    .filters { display: flex; flex-wrap: wrap; gap: 8px; margin-bottom: 22px; }
    .filter-btn { background: var(--card); border: 1px solid var(--border); padding: 7px 15px; border-radius: 999px; cursor: pointer; font-size: 0.84rem; font-weight: 500; color: #334155; transition: all 0.15s; }
    .filter-btn:hover { border-color: #93c5fd; color: var(--primary); }
    .filter-btn.active { background: var(--primary); color: #fff; border-color: var(--primary); box-shadow: 0 2px 8px rgba(37,99,235,0.25); }
    .cards { display: grid; grid-template-columns: repeat(auto-fill, minmax(300px, 1fr)); gap: 20px; }
    .card { background: var(--card); border: 1px solid var(--border); border-radius: 14px; padding: 22px; text-decoration: none; color: inherit; display: flex; flex-direction: column; justify-content: space-between; transition: transform 0.15s, box-shadow 0.15s, border-color 0.15s; box-shadow: 0 2px 8px rgba(15,23,42,0.03); }
    .card.featured { border-color: #bfdbfe; background: linear-gradient(180deg, #ffffff 0%, #f8faff 100%); }
    .card:hover { transform: translateY(-3px); box-shadow: 0 12px 24px rgba(15,23,42,0.08); border-color: #93c5fd; }
    .cat { display: inline-block; font-size: 0.74rem; font-weight: 700; color: var(--indigo); background: #eef2ff; padding: 3px 10px; border-radius: 999px; text-transform: uppercase; letter-spacing: 0.03em; margin-bottom: 14px; align-self: flex-start; }
    .vs-row { display: flex; align-items: center; gap: 10px; flex-wrap: wrap; margin-bottom: 12px; }
    .tool-chip { display: inline-flex; align-items: center; gap: 7px; }
    .tool-chip img { width: 28px; height: 28px; border-radius: 7px; border: 1px solid var(--border); background: #fff; padding: 2px; object-fit: contain; }
    .tool-name { font-size: 1.08rem; font-weight: 700; letter-spacing: -0.015em; }
    .vs-badge { font-size: 0.72rem; font-weight: 800; color: var(--muted); background: #f1f5f9; padding: 2px 8px; border-radius: 6px; text-transform: uppercase; }
    .card-tags { font-size: 0.78rem; color: var(--muted); margin-bottom: 14px; }
    .read-more { font-size: 0.88rem; font-weight: 600; color: var(--primary); display: flex; align-items: center; justify-content: space-between; padding-top: 14px; border-top: 1px solid #f1f5f9; }
    footer { max-width: 1020px; margin: 48px auto; padding: 24px 20px 0; border-top: 1px solid var(--border); color: var(--muted); font-size: 0.85rem; text-align: center; }
    footer a { color: var(--muted); }
    @media (max-width: 640px) { .hero h1 { font-size: 1.85rem; } }
  </style>
</head>
<body>
  <header>
    <div class="nav">
      <a class="brand" href="index.html">__LOGO__ <span>AI &amp; SaaS Comparisons</span></a>
      <span class="count-pill">__COUNT__ Guides</span>
    </div>
  </header>
  <section class="hero">
    <span class="hero-pill">Updated Daily &middot; 2026 Software Directory</span>
    <h1>Compare AI &amp; SaaS Tools Faster</h1>
    <p>Side-by-side features, interactive cost estimators, and clear recommendations so you pick the right tool in minutes.</p>
    <div class="search-box">
      <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="11" cy="11" r="8"/><path d="m21 21-4.3-4.3"/></svg>
      <input type="text" id="searchInput" placeholder="Search tools, categories, or keywords (e.g. Notion, SEO, Video)..." />
      <button type="button" class="clear-btn" id="clearBtn">Clear</button>
    </div>
    <div class="logo-strip">__HERO_LOGOS__</div>
  </section>
  <main>
    __FEATURED_HTML__
    <div class="toolbar">
      <h2 class="section-title" style="margin:0;">All Comparisons &amp; Guides</h2>
      <div style="display:flex;align-items:center;gap:12px;">
        <span class="result-meta" id="resultCount"></span>
        <select class="sort-select" id="sortSelect">
          <option value="default">Sort: Featured Order</option>
          <option value="az">Sort: A &rarr; Z</option>
        </select>
      </div>
    </div>
    <div class="filters" id="filters">__FILTER_BTNS__</div>
    <div class="cards" id="cardsGrid">__CARDS_HTML__</div>
  </main>
  <footer>
    <p><strong>Affiliate Disclosure:</strong> Some outbound links on this website are affiliate links, meaning we may earn a commission if you sign up or purchase at no extra cost to you.</p>
    <p>&copy; __YEAR__ AI &amp; SaaS Tool Comparisons &middot; <a href="about.html">About &amp; Methodology</a></p>
  </footer>
  <script>
    const searchInput = document.getElementById('searchInput');
    const clearBtn = document.getElementById('clearBtn');
    const grid = document.getElementById('cardsGrid');
    const cards = Array.from(document.querySelectorAll('#cardsGrid .card'));
    const filterBtns = Array.from(document.querySelectorAll('.filter-btn'));
    const sortSelect = document.getElementById('sortSelect');
    const resultCount = document.getElementById('resultCount');
    let activeCat = 'all';

    function applyFilter() {
      const q = searchInput.value.toLowerCase().trim();
      clearBtn.style.display = q ? 'block' : 'none';
      let visible = 0;
      cards.forEach(c => {
        const matchCat = activeCat === 'all' || c.dataset.cat === activeCat;
        const matchText = c.textContent.toLowerCase().includes(q) || (c.dataset.cat || '').toLowerCase().includes(q);
        const show = matchCat && matchText;
        c.style.display = show ? 'flex' : 'none';
        if (show) visible++;
      });
      resultCount.textContent = 'Showing ' + visible + (visible === 1 ? ' guide' : ' guides');
    }

    sortSelect.addEventListener('change', () => {
      const sorted = [...cards].sort((a, b) => {
        if (sortSelect.value === 'az') {
          return (a.dataset.title || '').localeCompare(b.dataset.title || '');
        }
        return parseInt(a.dataset.idx, 10) - parseInt(b.dataset.idx, 10);
      });
      sorted.forEach(c => grid.appendChild(c));
    });

    clearBtn.addEventListener('click', () => { searchInput.value = ''; applyFilter(); });
    searchInput.addEventListener('input', applyFilter);
    filterBtns.forEach(btn => {
      btn.addEventListener('click', () => {
        filterBtns.forEach(b => b.classList.remove('active'));
        btn.classList.add('active');
        activeCat = btn.dataset.cat;
        applyFilter();
      });
    });
    applyFilter();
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
  <link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;600;700&display=swap" rel="stylesheet" />
  __GA_SNIPPET__
  <style>
    body { font-family: 'Inter', system-ui, -apple-system, sans-serif; background: #f8fafc; color: #0f172a; margin: 0; line-height: 1.7; }
    main { max-width: 760px; margin: 48px auto; background: #fff; border: 1px solid #e2e8f0; border-radius: 16px; padding: 36px; box-shadow: 0 4px 20px rgba(15,23,42,0.04); }
    a { color: #2563eb; text-decoration: none; font-weight: 600; }
    h1 { margin-top: 12px; }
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
    <p>Some outbound links on this site are affiliate links. If you sign up or subscribe through them, we may earn a commission at no additional cost to you.</p>
  </main>
</body>
</html>"""


def get_ga_snippet():
    ga_id = (os.environ.get("GA_MEASUREMENT_ID") or DEFAULT_GA_ID).strip()
    if not ga_id:
        return ""
    e = html.escape(ga_id)
    return (
        f'<script async src="https://www.googletagmanager.com/gtag/js?id={e}"></script>'
        f"<script>window.dataLayer=window.dataLayer||[];function gtag(){{dataLayer.push(arguments);}}"
        f"gtag('js',new Date());gtag('config','{e}');</script>"
    )


def get_base_url():
    repo = os.environ.get("GITHUB_REPOSITORY", "")
    if "/" in repo:
        owner, name = repo.split("/", 1)
        if name.lower() == f"{owner.lower()}.github.io":
            return f"https://{owner}.github.io/"
        return f"https://{owner}.github.io/{name}/"
    return ""


def get_domain(tool_name, url):
    key = tool_name.strip().lower()
    if key in TOOL_DOMAINS:
        return TOOL_DOMAINS[key]
    parsed = urlparse(url or "")
    return parsed.netloc.replace("www.", "")


def logo_img(tool_name, url):
    domain = get_domain(tool_name, url)
    if not domain:
        return ""
    e = html.escape
    src = f"https://www.google.com/s2/favicons?domain={e(domain)}&sz=128"
    return f'<img src="{src}" alt="{e(tool_name)} logo" loading="lazy" onerror="this.style.display=\'none\'" />'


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
Suggest 8 new high-demand AI/SaaS "vs" comparison pairs AND 2 "Best Alternatives to X" topics NOT in: {sorted(existing_slugs)}.
Return ONLY a JSON list of 10 objects:
- For "vs" items: {{"type": "vs", "slug": "a-vs-b", "tool_a": "...", "tool_b": "...", "category": "...", "url_a": "https://...", "url_b": "https://..."}}
- For "alternatives" items: {{"type": "alternatives", "slug": "best-x-alternatives", "target": "X", "category": "...", "alts": [{{"name": "Alt1", "url": "https://..."}}, {{"name": "Alt2", "url": "https://..."}}, {{"name": "Alt3", "url": "https://..."}}]}}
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
Compare {item['tool_a']} vs {item['tool_b']} in "{item['category']}" (late 2026).
Return ONLY valid JSON with:
- "title": SEO title
- "verdict": 2-sentence summary
- "est_price_a": starting paid monthly USD price per user as number (or 0)
- "est_price_b": starting paid monthly USD price per user as number (or 0)
- "free_badge_a": short badge like "Free Plan" or "Free Trial" (or "")
- "free_badge_b": short badge like "Free Plan" or "Free Trial" (or "")
- "quiz": {{"free": {{"pick": "a" or "b", "reason": "short reason"}}, "ai": {{"pick": "a" or "b", "reason": "short reason"}}, "easy": {{"pick": "a" or "b", "reason": "short reason"}}}}
- "scores": list of 4 objects [{{"metric": "Ease of Use", "a": 8, "b": 9}}, ...] with integers 1-10 for Ease of Use, Value for Money, AI Features, Integrations
- "rows": list of 5 objects with "feature", "a", "b"
- "pros_a": 3 short bullet strings
- "pros_b": 3 short bullet strings
- "faq": 3 objects with "q" and "a"
"""
    response = client.models.generate_content(
        model="gemini-4-hydrogen",
        contents=prompt,
        config=types.GenerateContentConfig(response_mime_type="application/json"),
    )
    return json.loads(response.text)


def generate_alternatives(item):
    client = genai.Client()
    alt_names = [a["name"] for a in item["alts"]]
    prompt = f"""
Write a roundup of the best alternatives to {item['target']} in "{item['category']}" covering these tools: {alt_names}.
Return ONLY valid JSON with:
- "title": "Best {item['target']} Alternatives (2026)"
- "verdict": 2-sentence overview
- "items": list matching each tool in {alt_names} with {{"name": "...", "best_for": "short phrase", "summary": "2 sentences", "pricing": "short tier info"}}
- "faq": 3 objects with "q" and "a"
"""
    response = client.models.generate_content(
        model="gemini-4-hydrogen",
        contents=prompt,
        config=types.GenerateContentConfig(response_mime_type="application/json"),
    )
    return json.loads(response.text)


def safe_price(val):
    try:
        return max(0, round(float(val), 2))
    except (TypeError, ValueError):
        return 0


def safe_score(val):
    try:
        return max(1, min(10, int(val)))
    except (TypeError, ValueError):
        return 8


def render_post(item, data, all_topics):
    e = html.escape
    now = datetime.now(timezone.utc)
    today = now.strftime("%Y-%m-%d")
    year = str(now.year)
    base = get_base_url()
    canonical_tag = f'<link rel="canonical" href="{e(base)}posts/{e(item["slug"])}.html" />' if base else ""

    scores = data.get("scores") or [
        {"metric": "Ease of Use", "a": 8, "b": 8},
        {"metric": "Value for Money", "a": 8, "b": 8},
        {"metric": "AI Features", "a": 8, "b": 8},
        {"metric": "Integrations", "a": 8, "b": 8},
    ]
    scores_html = "\n".join(
        f"<div class='score-row'>"
        f"<div class='score-label'><span>{e(s.get('metric', 'Score'))}</span>"
        f"<span>{e(item['tool_a'])}: {safe_score(s.get('a'))}/10 &middot; {e(item['tool_b'])}: {safe_score(s.get('b'))}/10</span></div>"
        f"<div class='bars'>"
        f"<div class='bar-track'><div class='bar-a' style='width:{safe_score(s.get('a'))*10}%'></div></div>"
        f"<div class='bar-track'><div class='bar-b' style='width:{safe_score(s.get('b'))*10}%'></div></div>"
        f"</div></div>"
        for s in scores
    )

    q_raw = data.get("quiz") or {}
    quiz_map = {}
    for key, fallback in [("free", "Great entry pricing"), ("ai", "Stronger AI & automation"), ("easy", "Faster learning curve")]:
        entry = q_raw.get(key) or {}
        pick = str(entry.get("pick", "a")).lower()
        is_b = pick == "b"
        quiz_map[key] = {
            "name": item["tool_b"] if is_b else item["tool_a"],
            "url": item["url_b"] if is_b else item["url_a"],
            "reason": entry.get("reason") or fallback,
        }

    badge_a = f"<span class='tier-pill'>{e(data['free_badge_a'])}</span>" if data.get("free_badge_a") else ""
    badge_b = f"<span class='tier-pill'>{e(data['free_badge_b'])}</span>" if data.get("free_badge_b") else ""

    rows_html = "\n".join(
        f"<tr><td><strong>{e(r['feature'])}</strong></td><td>{e(r['a'])}</td><td>{e(r['b'])}</td></tr>"
        for r in data["rows"]
    )
    pros_a = "\n".join(f"<li>{e(p)}</li>" for p in data["pros_a"])
    pros_b = "\n".join(f"<li>{e(p)}</li>" for p in data["pros_b"])
    faqs_html = "\n".join(
        f"<details class='faq'><summary>{e(f['q'])}</summary><p>{e(f['a'])}</p></details>"
        for f in data["faq"]
    )
    faq_schema = json.dumps(
        {
            "@context": "https://schema.org",
            "@type": "FAQPage",
            "mainEntity": [
                {"@type": "Question", "name": f["q"], "acceptedAnswer": {"@type": "Answer", "text": f["a"]}}
                for f in data["faq"]
            ],
        },
        ensure_ascii=False,
    )

    related = [t for t in all_topics if t.get("done") and t["slug"] != item["slug"]][:3]
    related_html = ""
    if related:
        links = "\n".join(
            f"<a class='related-item' href='{e(t['slug'])}.html'>{e(card_title(t))}<span>{e(t['category'])}</span></a>"
            for t in related
        )
        related_html = f"<section class='related'><h2>Related Comparisons</h2><div class='related-grid'>{links}</div></section>"

    out = POST_TEMPLATE
    for k, v in {
        "__TITLE__": e(data["title"]),
        "__META_DESC__": e(data["verdict"][:155]),
        "__CANONICAL_TAG__": canonical_tag,
        "__FAVICON__": FAVICON_SVG,
        "__LOGO__": LOGO_INLINE,
        "__GA_SNIPPET__": get_ga_snippet(),
        "__LOGO_A__": logo_img(item["tool_a"], item["url_a"]),
        "__LOGO_B__": logo_img(item["tool_b"], item["url_b"]),
        "__BADGE_A__": badge_a,
        "__BADGE_B__": badge_b,
        "__FAQ_SCHEMA__": faq_schema,
        "__CATEGORY__": e(item["category"]),
        "__TODAY__": today,
        "__VERDICT__": e(data["verdict"]),
        "__QUIZ_JSON__": json.dumps(quiz_map, ensure_ascii=False),
        "__SCORES_HTML__": scores_html,
        "__TOOL_A__": e(item["tool_a"]),
        "__TOOL_B__": e(item["tool_b"]),
        "__ROWS_HTML__": rows_html,
        "__PROS_A__": pros_a,
        "__PROS_B__": pros_b,
        "__URL_A__": e(item["url_a"]),
        "__URL_B__": e(item["url_b"]),
        "__PRICE_A__": str(safe_price(data.get("est_price_a"))),
        "__PRICE_B__": str(safe_price(data.get("est_price_b"))),
        "__FAQS_HTML__": faqs_html,
        "__RELATED_HTML__": related_html,
        "__YEAR__": year,
    }.items():
        out = out.replace(k, v)
    return out


def render_alternatives(item, data):
    e = html.escape
    now = datetime.now(timezone.utc)
    today = now.strftime("%Y-%m-%d")
    year = str(now.year)
    base = get_base_url()
    canonical_tag = f'<link rel="canonical" href="{e(base)}posts/{e(item["slug"])}.html" />' if base else ""

    url_map = {a["name"].lower(): a["url"] for a in item["alts"]}
    alts_html = "\n".join(
        f"<div class='alt-card'>"
        f"<div class='alt-head'><div class='alt-title'>{logo_img(it['name'], url_map.get(it['name'].lower(), ''))}"
        f"<span>{e(it['name'])}</span></div>"
        f"<a class='btn aff-btn' data-tool='{e(it['name'])}' href='{e(url_map.get(it['name'].lower(), '#'))}' target='_blank' rel='nofollow sponsored noopener'>Try {e(it['name'])} &rarr;</a></div>"
        f"<p><strong>Best for:</strong> {e(it['best_for'])} &middot; <strong>Pricing:</strong> {e(it['pricing'])}</p>"
        f"<p>{e(it['summary'])}</p></div>"
        for it in data["items"]
    )
    faqs_html = "\n".join(
        f"<details class='faq'><summary>{e(f['q'])}</summary><p>{e(f['a'])}</p></details>"
        for f in data["faq"]
    )
    faq_schema = json.dumps(
        {
            "@context": "https://schema.org",
            "@type": "FAQPage",
            "mainEntity": [
                {"@type": "Question", "name": f["q"], "acceptedAnswer": {"@type": "Answer", "text": f["a"]}}
                for f in data["faq"]
            ],
        },
        ensure_ascii=False,
    )
    out = ALT_TEMPLATE
    for k, v in {
        "__TITLE__": e(data["title"]),
        "__META_DESC__": e(data["verdict"][:155]),
        "__CANONICAL_TAG__": canonical_tag,
        "__FAVICON__": FAVICON_SVG,
        "__LOGO__": LOGO_INLINE,
        "__GA_SNIPPET__": get_ga_snippet(),
        "__FAQ_SCHEMA__": faq_schema,
        "__CATEGORY__": e(item["category"]),
        "__TODAY__": today,
        "__VERDICT__": e(data["verdict"]),
        "__ALTS_HTML__": alts_html,
        "__FAQS_HTML__": faqs_html,
        "__YEAR__": year,
    }.items():
        out = out.replace(k, v)
    return out


def card_title(t):
    if t.get("type") == "alternatives":
        return f"Best {t['target']} Alternatives"
    return f"{t['tool_a']} vs {t['tool_b']}"


def build_card(t, idx=0, featured=False):
    e = html.escape
    cls = "card featured" if featured else "card"
    title_str = card_title(t)
    if t.get("type") == "alternatives":
        body = f'<div class="vs-row"><span class="tool-name">{e(title_str)}</span></div>'
        tags = "Roundup &middot; Top 3 Alternatives"
    else:
        body = (
            f'<div class="vs-row">'
            f'<span class="tool-chip">{logo_img(t["tool_a"], t["url_a"])}<span class="tool-name">{e(t["tool_a"])}</span></span>'
            f'<span class="vs-badge">vs</span>'
            f'<span class="tool-chip">{logo_img(t["tool_b"], t["url_b"])}<span class="tool-name">{e(t["tool_b"])}</span></span>'
            f'</div>'
        )
        tags = "Scorecard &middot; Pricing &middot; Cost Estimator"
    return (
        f'<a class="{cls}" data-idx="{idx}" data-title="{e(title_str)}" data-cat="{e(t["category"])}" href="posts/{e(t["slug"])}.html">'
        f'<div><span class="cat">{e(t["category"])}</span>{body}<div class="card-tags">{tags}</div></div>'
        f'<div class="read-more"><span>Read guide</span><span>&rarr;</span></div></a>'
    )


def is_featured(t):
    if t.get("type") == "alternatives":
        return False
    return t["tool_a"].lower() in HIGH_VALUE_TOOLS or t["tool_b"].lower() in HIGH_VALUE_TOOLS


def render_index(topics):
    e = html.escape
    year = str(datetime.now(timezone.utc).year)
    done_items = [t for t in topics if t.get("done")]
    categories = sorted({t["category"] for t in done_items})

    filter_btns = ['<button class="filter-btn active" data-cat="all">All</button>'] + [
        f'<button class="filter-btn" data-cat="{e(c)}">{e(c)}</button>'
        for c in categories
    ]

    seen_tools = set()
    hero_logos = []
    for t in topics:
        if t.get("type") == "alternatives":
            continue
        for name_key, url_key in [("tool_a", "url_a"), ("tool_b", "url_b")]:
            nm = t[name_key]
            if nm not in seen_tools and len(hero_logos) < 12:
                seen_tools.add(nm)
                hero_logos.append(logo_img(nm, t[url_key]))

    featured_items = [t for t in done_items if is_featured(t)][:3]
    featured_html = ""
    if featured_items:
        fcards = "\n".join(build_card(t, idx=i, featured=True) for i, t in enumerate(featured_items))
        featured_html = f'<section class="featured-wrap"><h2 class="section-title">&#11088; Top Featured Picks</h2><div class="cards">{fcards}</div></section>'

    cards = [build_card(t, idx=i) for i, t in enumerate(done_items)]
    cards_html = "\n".join(cards) if cards else "<p>First comparison generating soon...</p>"

    out = INDEX_TEMPLATE
    for k, v in {
        "__FAVICON__": FAVICON_SVG,
        "__LOGO__": LOGO_INLINE,
        "__GA_SNIPPET__": get_ga_snippet(),
        "__COUNT__": str(len(done_items)),
        "__HERO_LOGOS__": "\n".join(hero_logos),
        "__FEATURED_HTML__": featured_html,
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

    if os.environ.get("REBUILD_ALL", "").lower() == "true":
        for t in topics:
            if t.get("done"):
                if t.get("type") == "alternatives":
                    html_out = render_alternatives(t, generate_alternatives(t))
                else:
                    html_out = render_post(t, generate_comparison(t), topics)
                post_path = os.path.join(POSTS_DIR, f"{t['slug']}.html")
                with open(post_path, "w", encoding="utf-8") as f:
                    f.write(html_out)
                print(f"Rebuilt: {post_path}")
                time.sleep(5)
    else:
        target = next((t for t in topics if not t.get("done")), None)
        if not target:
            topics = refill_topics(topics)
            target = next((t for t in topics if not t.get("done")), None)
            if not target:
                print("No new topics generated.")
                return

        if target.get("type") == "alternatives":
            data = generate_alternatives(target)
            html_out = render_alternatives(target, data)
        else:
            data = generate_comparison(target)
            html_out = render_post(target, data, topics)

        target["done"] = True
        post_path = os.path.join(POSTS_DIR, f"{target['slug']}.html")
        with open(post_path, "w", encoding="utf-8") as f:
            f.write(html_out)
        save_topics(topics)
        print(f"Published: {post_path}")

    with open("index.html", "w", encoding="utf-8") as f:
        f.write(render_index(topics))
    about_out = ABOUT_TEMPLATE.replace("__FAVICON__", FAVICON_SVG).replace("__GA_SNIPPET__", get_ga_snippet())
    with open("about.html", "w", encoding="utf-8") as f:
        f.write(about_out)
    write_seo_files(topics)


if __name__ == "__main__":
    main()
