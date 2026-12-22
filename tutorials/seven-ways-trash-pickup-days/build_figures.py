"""Draw the tutorial's cartoons into images/. Run: python build_figures.py

This also writes images/cover.svg. The post's banner is images/cover.png, a
1200x630 screenshot of it: after changing the cover, take it again (the command
is printed at the end of a run).

The people and colors follow the figures in the UnitySVC seller documentation.
Every cartoon uses the same cast: WM (green), the resident (blue), the HOA, the
city and UnitySVC (dashed box). Dark arrows carry the service, copper arrows
carry money.
"""

from html import escape
from pathlib import Path

DEST = Path(__file__).resolve().parent / "images"
INK, TEXT, MUTED, COPPER = "#353044", "#1f1d17", "#55514a", "#855000"
LINE, BG, BLUE, GREEN, GOLD = "#d9d3c0", "#faf9f5", "#aac0fe", "#b7dfce", "#ffb547"
SKIN = "#ffdbb6"


def text(x, y, value, size=18, color=TEXT, weight=400, anchor="middle"):
    return (
        f'<text x="{x}" y="{y}" font-size="{size}" fill="{color}" '
        f'font-weight="{weight}" text-anchor="{anchor}">{escape(value)}</text>'
    )


def rect(x, y, w, h, fill="white", stroke=INK, radius=14, sw=2, dash=None):
    extra = f' stroke-dasharray="{dash}"' if dash else ""
    return (
        f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{radius}" fill="{fill}" '
        f'stroke="{stroke}" stroke-width="{sw}"{extra}/>'
    )


def person(cx, top, shirt):
    """A figure about 75 wide and 115 tall."""
    art = (
        f'<path d="M150 189V218H177V189" fill="{SKIN}"/>'
        f'<path d="M124 137C124 112 146 100 168 102C194 102 208 121 208 144L220 157Q225 163 212 167C208 190 191 202 167 201C140 200 121 182 121 156Z" fill="{SKIN}"/>'
        f'<path d="M121 143C114 116 135 98 163 100C192 97 211 119 207 143C193 139 183 129 179 118C166 138 148 141 121 143Z" fill="{INK}"/>'
        f'<circle cx="169" cy="153" r="4" fill="{INK}"/><circle cx="197" cy="151" r="3.5" fill="{INK}"/>'
        '<path d="M181 178Q194 184 205 174" fill="none"/>'
        f'<path d="M109 235C117 214 136 207 151 207Q164 220 178 207C201 210 215 221 220 238L211 334H116Z" fill="{shirt}"/>'
        f'<path d="M109 235C91 253 88 280 98 303Q104 314 118 307L119 287C107 283 111 260 121 252M216 237C234 258 230 285 243 307L269 315C281 321 275 340 264 338L232 327C217 315 207 281 205 259" fill="{SKIN}"/>'
        '<path d="M116 334H211L207 399H177L164 355L151 399H121Z" fill="#77748f"/>'
        f'<path d="M120 395H152V412H106C105 402 113 401 120 395ZM177 395H207C216 402 223 401 223 412H177Z" fill="{INK}"/>'
    )
    return (
        f'<g transform="translate({cx - 60} {top - 36}) scale(0.36)" stroke="{INK}" '
        f'stroke-width="6" stroke-linecap="round" stroke-linejoin="round">{art}</g>'
    )


def icon(name, x, y, scale=1.0):
    shapes = {
        "truck": f'<path d="M2 6H30V30H2Z" fill="{GREEN}"/><path d="M30 14H40L48 22V30H30Z" fill="white"/><circle cx="12" cy="31" r="5" fill="white"/><circle cx="38" cy="31" r="5" fill="white"/><path d="M10 13L16 24L22 13" fill="none"/>',
        "houses": f'<path d="M2 20L13 9L24 20V34H2Z" fill="white"/><path d="M24 16L35 5L46 16V34H24Z" fill="{SKIN}"/><path d="M9 34V26H17V34M31 34V24H39V34"/>',
        "cityhall": '<path d="M2 14L24 2L46 14Z" fill="#ebe7d8"/><path d="M6 14H42V34H6Z" fill="white"/><path d="M13 18V30M21 18V30M28 18V30M35 18V30M2 34H46"/>',
        "bell": f'<path d="M8 28Q12 24 12 16Q13 6 22 6Q31 6 32 16Q32 24 36 28Z" fill="{GOLD}"/><path d="M18 32Q22 37 26 32M22 6V2"/>',
        "coin": f'<circle cx="18" cy="18" r="16" fill="{GOLD}"/><path d="M23 11H17Q10 15 18 18Q27 22 15 25M18 7V29" fill="none"/>',
        "wallet": f'<rect x="2" y="5" width="34" height="26" rx="6" fill="{GOLD}"/><path d="M25 14H38V25H25Z" fill="#ffe0ae"/>',
        "card": '<rect x="2" y="6" width="40" height="28" rx="5" fill="white"/><path d="M2 14H42M8 26H18"/>',
        "box": '<path d="M3 12L20 3L37 12V31L20 40L3 31Z" fill="#d5def5"/><path d="M3 12L20 21L37 12M20 21V40"/>',
    }
    return (
        f'<g transform="translate({x} {y}) scale({scale})" fill="none" stroke="{INK}" '
        f'stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round">{shapes[name]}</g>'
    )


def flow(d, money=False, dashed=False):
    color, marker = (COPPER, "money") if money else (INK, "service")
    extra = ' stroke-dasharray="6 7"' if dashed else ""
    return (
        f'<path d="{d}" fill="none" stroke="{color}" stroke-width="2.8" '
        f'stroke-linecap="round" stroke-linejoin="round" marker-end="url(#{marker})"{extra}/>'
    )


def label(x, y, value, money=False):
    return text(x, y, value, 17, COPPER if money else TEXT, 600)


def wm(cx=705, top=120, caption="WM (you)", note=None):
    out = person(cx - 8, top, GREEN) + icon("truck", cx + 22, top + 74)
    out += text(cx, top + 143, caption, 19, TEXT, 700)
    return out + (text(cx, top + 164, note, 15, MUTED) if note else "")


def resident(cx=90, top=120, note=None):
    out = person(cx, top, BLUE) + text(cx, top + 143, "Resident", 19, TEXT, 700)
    return out + (text(cx, top + 164, note, 15, MUTED) if note else "")


def org(kind, x, y, title, note):
    out = rect(x, y, 150, 108) + icon(kind, x + 51, y + 12)
    return out + text(x + 75, y + 72, title, 19, TEXT, 700) + text(x + 75, y + 94, note, 14, MUTED)


def hub(x, y, w, h, *lines):
    out = rect(x, y, w, h, "#f7efdf", "#bb8d45", 22, 2, "6 7")
    out += text(x + w / 2, y + 32, "UnitySVC", 21, COPPER, 700)
    for i, line in enumerate(lines):
        out += text(x + w / 2, y + 60 + i * 23, line, 16, TEXT)
    return out


def card(x, y, w, h, *lines):
    out = rect(x, y, w, h)
    for i, line in enumerate(lines):
        first = i == 0
        out += text(x + w / 2, y + 28 + i * 23, line, 17 if first else 15, TEXT if first else MUTED, 600 if first else 400)
    return out


def small(art, x, y, scale):
    return f'<g transform="translate({x} {y}) scale({scale}) translate({-x} {-y})">{art}</g>'


def money():
    out = rect(20, 20, 370, 340, "white", LINE) + rect(410, 20, 370, 340, "#f7efdf", "#bb8d45", dash="6 7")
    out += text(205, 56, "On your own", 22, TEXT, 700)
    out += person(75, 100, BLUE) + icon("card", 180, 130, 1.4)
    out += flow("M118 158H170", money=True) + flow("M250 158H300", money=True)
    out += text(330, 152, "You", 19, TEXT, 700) + icon("truck", 306, 165)
    out += text(205, 262, "A card for every small vendor", 17)
    out += text(205, 292, "A fixed fee on every charge", 17)
    out += text(205, 330, "A 1¢ charge loses money", 19, COPPER, 700)
    out += text(595, 56, "With UnitySVC", 22, TEXT, 700)
    # Two customers stand for many: dots and dashed lines are the ones left out.
    for top, y in ((76, 112), (190, 226)):
        out += small(person(455, top, BLUE), 455, top, 0.65) + icon("wallet", 530, y - 18)
        out += flow(f"M486 {y}H522", money=True)
    out += flow("M574 112C625 112 630 162 682 166", money=True)
    out += flow("M574 226C625 226 630 182 682 178", money=True)
    out += flow("M574 172H682", money=True, dashed=True)
    for x in (455, 549):
        out += "".join(f'<circle cx="{x}" cy="{cy}" r="3.5" fill="{MUTED}"/>' for cy in (160, 172, 184))
    out += text(725, 152, "You", 19, TEXT, 700) + icon("truck", 701, 165)
    out += text(595, 292, "One card and wallet per customer", 17)
    out += text(595, 317, "Shared by every seller", 17)
    out += text(595, 346, "A 1¢ charge works", 19, COPPER, 700)
    return out


def t1():
    out = resident() + wm(note="your website") + hub(270, 40, 260, 105, "Catalog: lists your site")
    out += flow("M122 120C160 80 200 80 260 85") + label(160, 68, "1. finds you")
    out += flow("M140 185H650") + label(400, 173, "2. visits, types a zip code")
    out += flow("M140 250H650", money=True) + label(400, 278, "3. pays you directly, if at all", True)
    return out


def t2():
    out = org("houses", 20, 40, "HOA", "its portal") + org("cityhall", 20, 220, "City", "its website")
    out += hub(300, 90, 220, 190, "Checks their key", "Forwards the call", "Meters each call") + wm(note="your API")
    out += flow("M180 94C230 94 240 145 290 145") + flow("M180 274C230 274 240 225 290 225")
    out += label(232, 80, "zip code")
    out += flow("M530 160H650") + label(590, 148, "your key")
    out += flow("M290 190C240 190 230 130 180 130", money=False, dashed=True) + label(218, 190, "dates")
    out += flow("M410 290V335H705V305", money=True) + label(560, 327, "you get paid per call", True)
    return out


def t3():
    out = org("houses", 20, 40, "HOA", "enrolls: 78701") + org("cityhall", 20, 220, "City", "enrolls: 78702")
    out += hub(290, 40, 250, 300) + wm(note="same API as T2")
    out += card(310, 100, 210, 62, "HOA's own address", "remembers 78701")
    out += card(310, 240, 210, 62, "City's own address", "remembers 78702")
    out += flow("M180 100C230 100 250 130 300 130") + flow("M180 274H300")
    out += label(235, 90, "just ask") + label(235, 262, "just ask")
    out += flow("M524 130C590 130 600 170 650 170") + flow("M524 270C590 270 600 210 650 210")
    out += label(600, 112, "adds the zip")
    return out


def t4():
    out = resident(note="or HOA") + wm(note="ship one image")
    out += hub(250, 30, 300, 320)
    out += rect(285, 90, 230, 150) + icon("box", 380, 105)
    out += text(400, 170, "Private copy of your app", 17, TEXT, 600)
    out += text(400, 195, "one per enrollment", 15, MUTED) + icon("bell", 378, 200, 0.9)
    out += flow("M650 170H528") + label(590, 156, "container")
    out += flow("M278 160H140") + label(210, 146, "reminders")
    out += flow("M110 292V325H360V250", money=True) + label(180, 350, "pays per minute", True)
    out += flow("M440 250V325H700V305", money=True) + label(590, 350, "your share", True)
    return out


def alert_figure(paid):
    out = resident() + wm(note="your scheduled worker") + hub(270, 40, 260, 230, "Holds their approval", "and their channels")
    out += icon("bell", 378, 140, 1.2)
    out += flow("M650 165H540") + label(595, 151, "due today")
    out += flow("M260 165H140") + label(200, 151, "alert")
    out += text(400, 215, "their email, chat, etc.", 15, MUTED)
    if paid:
        out += flow("M90 292V330H330V280", money=True) + label(150, 355, "1¢ from wallet", True)
        out += flow("M470 280V330H700V305", money=True) + label(590, 355, "your share", True)
    else:
        out += text(400, 320, "Free: no money moves", 20, COPPER, 700)
        out += text(400, 348, "You never see their passwords", 16, MUTED)
    return out


def t7():
    out = resident() + wm(note="a person, or a program") + hub(250, 30, 300, 250)
    out += card(280, 85, 240, 70, "Private room", "“When is pickup?”")
    out += card(280, 175, 240, 70, "Your answer", "“Trash: Friday”")
    out += flow("M140 135C200 135 210 120 272 120") + label(195, 108, "asks")
    out += flow("M650 210H528") + label(590, 196, "answers") + flow("M272 210H140") + label(195, 196, "reads")
    out += flow("M90 292V330H330V288", money=True) + label(160, 355, "1¢ an answer", True)
    out += flow("M470 288V330H700V305", money=True) + label(590, 355, "your share", True)
    return out


FIGURES = {
    "money": (money, "Small charges", "On your own, card sign-ups and fixed fees make a one-cent charge lose money. With UnitySVC, each of many customers keeps one prepaid wallet for every seller, you collect from all of them, and a one-cent charge works."),
    "t1": (t1, "T1 Listing only", "A resident finds WM in the UnitySVC catalog, visits WM's website and pays WM directly."),
    "t2": (t2, "T2 Metered gateway", "An HOA portal and a city website call WM's API through the UnitySVC gateway, which meters each call and pays WM."),
    "t3": (t3, "T3 Per-customer gateway", "The HOA and the city each enroll once with a zip code and get their own address. The gateway adds the zip code when calling WM."),
    "t4": (t4, "T4 Hosted app", "WM supplies a container image. UnitySVC runs a private copy for each resident or HOA, bills by the minute and pays WM its share."),
    "t5": (lambda: alert_figure(False), "T5 App using Me services", "WM's worker sends an alert through the resident's own notification channels, with their approval. Nothing is charged."),
    "t6": (lambda: alert_figure(True), "T6 Paid app", "As T5, and one cent per alert comes from the resident's UnitySVC wallet. WM receives its share."),
    "t7": (t7, "T7 Human service", "A resident asks in a private room, WM answers, and one cent per answer is billed to the resident's wallet."),
}


def cover():
    """The post's banner: the title over the cast, larger than in the article."""
    out = f'<rect width="1200" height="630" fill="{BG}"/>'
    out += text(600, 82, "Seven ways to bring your app", 54, TEXT, 700)
    out += text(600, 146, "to customers on UnitySVC", 54, COPPER, 700)
    scene = org("houses", 20, 0, "HOA", "for its homes") + resident(95, 150)
    scene += hub(262, 55, 236, 170, "Finds customers", "Delivers your service", "Collects payment")
    scene += wm(cx=690, top=82)
    scene += flow("M180 55C225 55 215 105 252 105") + flow("M145 200C200 200 215 178 252 178")
    scene += flow("M628 108H510") + text(569, 96, "your app", 18, TEXT, 600)
    scene += flow("M506 180H624", money=True) + text(567, 207, "you get paid", 18, COPPER, 700)
    return out + f'<g transform="translate(66 176) scale(1.42)">{scene}</g>'


def svg(scene, title, alt, width=800, height=380):
    markers = "".join(
        f'<marker id="{name}" viewBox="0 0 12 12" refX="10" refY="6" markerWidth="9" markerHeight="9" orient="auto">'
        f'<path d="M2 2L10 6L2 10" fill="none" stroke="{color}" stroke-width="1.6" stroke-linecap="round"/></marker>'
        for name, color in (("service", INK), ("money", COPPER))
    )
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}" role="img">'
        f"<title>{escape(title)}</title><desc>{escape(alt)}</desc>"
        f"<defs><style>text{{font-family:InterTight,Inter,Arial,sans-serif}}</style>{markers}</defs>"
        f"{rect(1, 1, width - 2, height - 2, BG, LINE, 20, 1.5) if scene is not cover else ''}{scene()}</svg>\n"
    )


if __name__ == "__main__":
    DEST.mkdir(exist_ok=True)
    for name, (scene, title, alt) in FIGURES.items():
        (DEST / f"{name}.svg").write_text(svg(scene, title, alt), encoding="utf-8")
    art = svg(cover, "Seven ways to bring your app to customers on UnitySVC",
              "An HOA and a resident reach a waste management company through UnitySVC, which collects payment for it.",
              1200, 630)
    (DEST / "cover.svg").write_text(art, encoding="utf-8")
    print(f"Wrote {len(FIGURES)} figures and cover.svg to {DEST}")
    # A headless window is smaller than --window-size, so shoot larger and crop to 1200x630.
    print("Banner: chrome --headless=new --window-size=1300,850 --screenshot=shot.png <path to images/cover.svg>,")
    print("then crop shot.png to 1200x630 from the top left and save it as images/cover.png")
