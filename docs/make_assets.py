"""
docs/make_assets.py - draws the animated pictures used by README.md.

Run from the project folder:   python docs/make_assets.py
It writes SVG files into docs/assets/ (no extra libraries needed).
To change a title, a colour or a number, edit it here and run the script again.
"""
import os

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets")
os.makedirs(OUT, exist_ok=True)

INK = "#0B1F3A"        # deep ink blue
INK2 = "#143A6B"       # lighter ink blue
SAFFRON = "#FF9F1C"    # accent
CREAM = "#FFF8EC"
LINE = "#D8E1EE"
TEXT = "#16263F"
MUTED = "#5B6B82"
GREEN = "#2E9E6B"
BLUE = "#4F8FD9"
PURPLE = "#8E75B2"
RED = "#D62828"
FONT = "'Segoe UI', 'Helvetica Neue', Arial, sans-serif"
MONO = "Consolas, 'SFMono-Regular', Menlo, monospace"


def save(name, svg):
    with open(os.path.join(OUT, name), "w", encoding="utf-8") as f:
        f.write(svg)
    print("wrote", name)


def ruler(width, y, color, step=20, big=100, height=8):
    marks = []
    for x in range(0, width + 1, step):
        h = height * 2 if x % big == 0 else height
        marks.append(f'<line x1="{x}" y1="{y}" x2="{x}" y2="{y - h}" stroke="{color}" stroke-width="1.5"/>')
    return "".join(marks) + f'<line x1="0" y1="{y}" x2="{width}" y2="{y}" stroke="{color}" stroke-width="1.5"/>'


# ----------------------------------------------------------------- title bar
def title_bar():
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 230" width="1200" height="230" role="img" aria-label="Multi-Provider AI Toolkit">
<defs>
  <linearGradient id="bg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{INK}"/><stop offset="1" stop-color="{INK2}"/></linearGradient>
  <linearGradient id="streak" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset="0.5" stop-color="#fff" stop-opacity="0.10"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>
  <clipPath id="clip"><rect width="1200" height="230" rx="18"/></clipPath>
</defs>
<g clip-path="url(#clip)">
  <rect width="1200" height="230" fill="url(#bg)"/>
  <rect x="-300" y="0" width="300" height="230" fill="url(#streak)"><animate attributeName="x" from="-300" to="1200" dur="6s" repeatCount="indefinite"/></rect>
  <g opacity="0.35">{ruler(1200, 214, SAFFRON)}</g>
  <rect x="48" y="52" width="6" height="92" rx="3" fill="{SAFFRON}"/>
  <text x="72" y="98" font-family="{FONT}" font-size="54" font-weight="700" fill="#FFFFFF">Multi-Provider AI Toolkit</text>
  <text x="74" y="140" font-family="{FONT}" font-size="24" fill="{SAFFRON}">One app. Three AI providers. Five tools. Every answer checked.</text>
  <rect x="812" y="118" width="12" height="26" fill="{SAFFRON}"><animate attributeName="opacity" values="1;0;1" dur="1.1s" repeatCount="indefinite"/></rect>
  <g font-family="{FONT}" font-size="18" font-weight="600">
    <rect x="860" y="60" width="250" height="40" rx="20" fill="#ffffff" fill-opacity="0.10" stroke="#ffffff" stroke-opacity="0.25"/>
    <circle cx="884" cy="80" r="6" fill="{GREEN}"><animate attributeName="r" values="5;8;5" dur="2s" repeatCount="indefinite"/></circle>
    <text x="902" y="86" fill="#fff">OpenAI (default)</text>
    <rect x="860" y="108" width="250" height="40" rx="20" fill="#ffffff" fill-opacity="0.10" stroke="#ffffff" stroke-opacity="0.25"/>
    <circle cx="884" cy="128" r="6" fill="{BLUE}"><animate attributeName="r" values="5;8;5" dur="2s" begin="0.4s" repeatCount="indefinite"/></circle>
    <text x="902" y="134" fill="#fff">Gemini</text>
    <rect x="860" y="156" width="250" height="40" rx="20" fill="#ffffff" fill-opacity="0.10" stroke="#ffffff" stroke-opacity="0.25"/>
    <circle cx="884" cy="176" r="6" fill="{SAFFRON}"><animate attributeName="r" values="5;8;5" dur="2s" begin="0.8s" repeatCount="indefinite"/></circle>
    <text x="902" y="182" fill="#fff">Groq</text>
  </g>
</g>
</svg>'''
    save("title_bar.svg", svg)


# ----------------------------------------------------------------- stat cards
def stat_cards():
    cards = [("5", "AI tools", "reply, JSON, quiz, story, invoice"), ("3", "providers", "OpenAI, Gemini, Groq"),
             ("10", "tasks", "tokens to a full app"), ("20", "runs per test", "JSON modes and retries")]
    parts = []
    for i, (big, label, small) in enumerate(cards):
        x = 12 + i * 296
        begin = f"{i * 0.25}s"
        parts.append(f'''<g transform="translate({x},10)">
  <rect width="280" height="150" rx="14" fill="#FFFFFF" stroke="{LINE}" stroke-width="1.5"/>
  <rect width="280" height="8" rx="4" fill="{SAFFRON}"/>
  <text x="140" y="80" text-anchor="middle" font-family="{FONT}" font-size="62" font-weight="800" fill="{INK}">{big}</text>
  <text x="140" y="108" text-anchor="middle" font-family="{FONT}" font-size="22" font-weight="700" fill="{INK2}">{label}</text>
  <text x="140" y="132" text-anchor="middle" font-family="{FONT}" font-size="15" fill="{MUTED}">{small}</text>
  <animate attributeName="opacity" values="0;0;1" keyTimes="0;0.15;1" dur="1.2s" begin="{begin}" fill="freeze"/>
</g>''')
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 170" width="1200" height="170" role="img" aria-label="The project in four numbers">{"".join(parts)}</svg>'''
    save("stat_cards.svg", svg)


# ----------------------------------------------------------------- divider
def divider():
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 26" width="1200" height="26" aria-hidden="true">
<g opacity="0.55">{ruler(1200, 20, MUTED, step=20, big=100, height=5)}</g>
<polygon points="0,4 12,4 6,16" fill="{SAFFRON}"><animateTransform attributeName="transform" type="translate" values="0 0;1188 0;0 0" dur="9s" repeatCount="indefinite"/></polygon>
</svg>'''
    save("divider.svg", svg)


# ----------------------------------------------------------------- helpers for diagrams
def box(x, y, w, h, title, sub="", fill="#FFFFFF", stroke=LINE, title_color=INK, accent=None):
    out = f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="12" fill="{fill}" stroke="{stroke}" stroke-width="1.8"/>'
    if accent:
        out += f'<rect x="{x}" y="{y}" width="8" height="{h}" rx="4" fill="{accent}"/>'
    out += f'<text x="{x + w / 2}" y="{y + (h / 2 - 4 if sub else h / 2 + 6)}" text-anchor="middle" font-family="{FONT}" font-size="19" font-weight="700" fill="{title_color}">{title}</text>'
    if sub:
        out += f'<text x="{x + w / 2}" y="{y + h / 2 + 18}" text-anchor="middle" font-family="{MONO}" font-size="13" fill="{MUTED}">{sub}</text>'
    return out


def arrow(x1, y1, x2, y2, color=SAFFRON):
    return (f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{color}" stroke-width="3" stroke-dasharray="9 7">'
            f'<animate attributeName="stroke-dashoffset" from="32" to="0" dur="1.6s" repeatCount="indefinite"/></line>'
            f'<polygon points="{x2},{y2} {x2 - 10 * (1 if x2 > x1 else -1 if x2 < x1 else 0)},{y2 - 7 * (1 if y2 > y1 else -1 if y2 < y1 else 0) - (7 if y2 == y1 else 0)} '
            f'{x2 - 10 * (1 if x2 > x1 else -1 if x2 < x1 else 0)},{y2 + (7 if y2 == y1 else 0) - 7 * (1 if y2 > y1 else -1 if y2 < y1 else 0) * 0}" fill="{color}"/>')


def head(x, y, direction, color=SAFFRON):
    """Arrow head. direction: r, l, d, u"""
    pts = {"r": f"{x},{y} {x - 12},{y - 8} {x - 12},{y + 8}", "l": f"{x},{y} {x + 12},{y - 8} {x + 12},{y + 8}",
           "d": f"{x},{y} {x - 8},{y - 12} {x + 8},{y - 12}", "u": f"{x},{y} {x - 8},{y + 12} {x + 8},{y + 12}"}[direction]
    return f'<polygon points="{pts}" fill="{color}"/>'


def line(x1, y1, x2, y2, color=SAFFRON):
    return (f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{color}" stroke-width="3" stroke-dasharray="9 7">'
            f'<animate attributeName="stroke-dashoffset" from="32" to="0" dur="1.6s" repeatCount="indefinite"/></line>')


# ----------------------------------------------------------------- architecture
def architecture():
    p = []
    # row 1: the path of one request
    p.append(box(20, 70, 190, 90, "Streamlit app", "app/app.py", accent=SAFFRON))
    p.append(box(250, 70, 190, 90, "5 tools", "tools/*_tool.py", accent=SAFFRON))
    p.append(box(480, 70, 210, 90, "Validate + retry", "get_structured()", accent=INK2))
    p.append(box(730, 70, 190, 90, "Provider switcher", "chat()", accent=INK2))
    for x1, x2 in [(210, 250), (440, 480), (690, 730)]:
        p.append(line(x1, 115, x2 - 12, 115)); p.append(head(x2, 115, "r"))
    # providers
    p.append(box(980, 20, 200, 56, "OpenAI (default)", "", accent=GREEN))
    p.append(box(980, 92, 200, 56, "Gemini", "", accent=BLUE))
    p.append(box(980, 164, 200, 56, "Groq", "", accent=SAFFRON))
    for y in (48, 120, 192):
        p.append(line(920, 115, 968, y)); p.append(head(980, y, "r"))
    # row 2: what comes out
    p.append(box(20, 290, 190, 80, "On screen", "answer, tokens, cost", accent=BLUE))
    p.append(box(250, 290, 190, 80, "Cloudflare FLUX", "story pictures", accent=PURPLE))
    p.append(box(480, 290, 210, 80, "core/schemas.py", "Pydantic models", accent=GREEN))
    p.append(box(730, 290, 190, 80, "calls_log.csv", "every call is saved", accent=GREEN))
    p.append(line(115, 160, 115, 278)); p.append(head(115, 290, "d"))
    p.append(line(345, 160, 345, 278)); p.append(head(345, 290, "d"))
    p.append(line(585, 160, 585, 278)); p.append(head(585, 290, "d"))
    p.append(line(825, 160, 825, 278)); p.append(head(825, 290, "d"))
    p.append(f'<text x="600" y="412" text-anchor="middle" font-family="{FONT}" font-size="16" fill="{MUTED}">One request: the app calls a tool, the tool asks a provider, the answer is checked and logged.</text>')
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 440" width="1200" height="440" role="img" aria-label="How the Multi-Provider AI Toolkit works">
<rect width="1200" height="440" rx="18" fill="{CREAM}" stroke="{LINE}"/>{"".join(p)}</svg>'''
    save("architecture.svg", svg)


# ----------------------------------------------------------------- retry loop
def retry_loop():
    steps = [("1  Ask", "JSON mode +\\nschema in prompt"), ("2  Parse", "strip code fences,\\njson.loads"),
             ("3  Validate", "Pydantic: keys,\\ntypes, ranges, maths"), ("4  Decide", "valid? done.\\nwrong? go to 5"),
             ("5  Retry", "send the error back,\\nmax 3 attempts")]
    p = []
    for i, (t, sub) in enumerate(steps):
        x = 30 + i * 232
        color = [INK2, INK2, GREEN, SAFFRON, RED][i]
        p.append(f'<rect x="{x}" y="60" width="200" height="120" rx="14" fill="#FFFFFF" stroke="{LINE}" stroke-width="1.8"/>')
        p.append(f'<rect x="{x}" y="60" width="200" height="10" rx="5" fill="{color}"/>')
        p.append(f'<text x="{x + 100}" y="108" text-anchor="middle" font-family="{FONT}" font-size="22" font-weight="700" fill="{INK}">{t}</text>')
        for j, part in enumerate(sub.split("\\n")):
            p.append(f'<text x="{x + 100}" y="{138 + j * 20}" text-anchor="middle" font-family="{FONT}" font-size="15" fill="{MUTED}">{part}</text>')
        if i < 4:
            p.append(line(x + 200, 120, x + 230, 120)); p.append(head(x + 232, 120, "r"))
    # loop-back arrow from step 5 to step 1
    p.append(f'<path d="M 1062 180 L 1062 235 L 130 235 L 130 190" fill="none" stroke="{RED}" stroke-width="3" stroke-dasharray="9 7"><animate attributeName="stroke-dashoffset" from="32" to="0" dur="1.6s" repeatCount="indefinite"/></path>')
    p.append(head(130, 182, "u", RED))
    p.append(f'<text x="600" y="262" text-anchor="middle" font-family="{FONT}" font-size="17" font-weight="600" fill="{RED}">the model sees its own mistake and fixes it</text>')
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 290" width="1200" height="290" role="img" aria-label="The validate and retry loop in five steps">
<rect width="1200" height="290" rx="18" fill="{CREAM}" stroke="{LINE}"/>{"".join(p)}</svg>'''
    save("retry_loop.svg", svg)


# ----------------------------------------------------------------- journey
def journey():
    tasks = [("1", "Keys + tokens"), ("2", "Chat client"), ("3", "Compare + cost"), ("4", "JSON modes"), ("5", "Pydantic retries"),
             ("6", "Prompts + tone"), ("7", "3 text tools"), ("8", "Story chain"), ("9", "Vision + invoices"), ("10", "Full app + log")]
    p = []
    for row in range(2):
        y = 80 + row * 130
        p.append(f'<line x1="90" y1="{y}" x2="1110" y2="{y}" stroke="{LINE}" stroke-width="6" stroke-linecap="round"/>')
    for i, (n, label) in enumerate(tasks):
        row, col = divmod(i, 5)
        x = 90 + col * 255
        y = 80 + row * 130
        p.append(f'<circle cx="{x}" cy="{y}" r="30" fill="{INK}" stroke="{SAFFRON}" stroke-width="4"><animate attributeName="r" values="30;33;30" dur="3s" begin="{i * 0.3}s" repeatCount="indefinite"/></circle>')
        p.append(f'<text x="{x}" y="{y + 8}" text-anchor="middle" font-family="{FONT}" font-size="22" font-weight="800" fill="#FFFFFF">{n}</text>')
        p.append(f'<text x="{x}" y="{y + 56}" text-anchor="middle" font-family="{FONT}" font-size="17" font-weight="600" fill="{INK}">{label}</text>')
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 290" width="1200" height="290" role="img" aria-label="The ten tasks">
<rect width="1200" height="290" rx="18" fill="{CREAM}" stroke="{LINE}"/>{"".join(p)}</svg>'''
    save("journey.svg", svg)


# ----------------------------------------------------------------- results chart (notebook-style cell)
def results_chart():
    lat = [("Groq", 0.48, GREEN), ("OpenAI", 1.39, BLUE), ("Gemini", 6.12, SAFFRON)]
    cost = [("OpenAI", 4.05, BLUE), ("Groq", 6.17, GREEN), ("Gemini", 13.95, SAFFRON)]
    p = []
    p.append(f'<rect x="0" y="0" width="1200" height="44" rx="14" fill="{INK}"/><rect x="0" y="30" width="1200" height="14" fill="{INK}"/>')
    p.append(f'<text x="24" y="29" font-family="{MONO}" font-size="16" fill="{SAFFRON}">In [7]:</text>')
    p.append(f'<text x="110" y="29" font-family="{MONO}" font-size="16" fill="#FFFFFF">plot(latency_of_5_prompts, monthly_cost_of_30000_replies)</text>')

    def panel(x0, title, unit, data, vmax, prefix=""):
        out = [f'<text x="{x0}" y="92" font-family="{FONT}" font-size="20" font-weight="700" fill="{INK}">{title}</text>']
        for i, (name, value, color) in enumerate(data):
            y = 118 + i * 76
            w = 380 * value / vmax
            out.append(f'<text x="{x0}" y="{y + 28}" font-family="{FONT}" font-size="18" font-weight="600" fill="{TEXT}">{name}</text>')
            out.append(f'<rect x="{x0 + 90}" y="{y}" width="{w:.1f}" height="40" rx="8" fill="{color}"><animate attributeName="width" from="0" to="{w:.1f}" dur="1.2s" begin="{i * 0.2}s" fill="freeze"/></rect>')
            out.append(f'<text x="{x0 + 90 + w + 10:.1f}" y="{y + 28}" font-family="{MONO}" font-size="18" font-weight="700" fill="{INK}">{prefix}{value}{unit}</text>')
        return "".join(out)

    p.append(panel(40, "Average latency of 5 prompts (lower is better)", " s", lat, 6.12))
    p.append(f'<line x1="600" y1="70" x2="600" y2="350" stroke="{LINE}" stroke-width="2" stroke-dasharray="6 6"/>')
    p.append(panel(640, "Monthly cost, 30,000 replies", "", cost, 13.95, prefix="$"))
    p.append(f'<text x="24" y="392" font-family="{MONO}" font-size="14" fill="{MUTED}">Out[7]:  one run, 20 Dec 2026. Gemini is on its paid-tier price here; its free tier costs $0 but has limits.</text>')
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 410" width="1200" height="410" role="img" aria-label="Latency and monthly cost of the three providers">
<rect width="1200" height="410" rx="14" fill="#FFFFFF" stroke="{LINE}" stroke-width="2"/>{"".join(p)}</svg>'''
    save("results_chart.svg", svg)


if __name__ == "__main__":
    title_bar(); stat_cards(); divider(); architecture(); retry_loop(); journey(); results_chart()
    print("done")
