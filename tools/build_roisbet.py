#!/usr/bin/env python3
"""Genere roisbet.html (contenu statique, indexable, utilisable sans JS).

Usage : python3 tools/build_roisbet.py [dossier_source_linkedin]
Source : <dossier>/textes/epNN-*.md, bloc ```text sous "Post (a copier tel quel)".
Seul ce bloc est publie. Les medias sont deja dans assets/roisbet/.
"""
import html, json, re, subprocess, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = Path(sys.argv[1] if len(sys.argv) > 1 else "/Users/toutenun/Desktop/portfolio/linkedin/roisbet")
SITE = "https://moutacdie2000.github.io"
MONTHS_FR = ["janvier", "février", "mars", "avril", "mai", "juin", "juillet", "août", "septembre", "octobre", "novembre", "décembre"]
MONTHS_EN = ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"]

# n, fichier texte, titre FR, titre EN, media ("video"|"pdf"|"image"), fichier media
EPISODES = [
    (0, "ep00-bande-annonce", "Bande-annonce", "Trailer", "video", "ep00-trailer-4x5.mp4"),
    (1, "ep01-architecture", "L'architecture", "The architecture", "pdf", "ep01-architecture.pdf"),
    (2, "ep02-cotes-temps-reel", "Les cotes en temps réel", "Real-time odds", "video", "ep02-cotes-temps-reel-4x5.mp4"),
    (3, "ep03-roles-securite", "Rôles et sécurité", "Roles and security", "image", "ep03.webp"),
    (4, "ep04-back-office", "Le back-office : piloter un réseau de points de vente", "The back office: running a network of points of sale", "video", "ep04-back-office-4x5.mp4"),
    (5, "ep05-portefeuille", "Le portefeuille : « Ne jamais perdre 1 franc »", "The wallet: \"Never lose 1 franc\"", "pdf", "ep05-portefeuille.pdf"),
    (6, "ep06-coupon-ticket", "Du coupon au ticket", "From coupon to ticket", "video", "ep06-coupon-ticket-4x5-li.mp4"),
    (7, "ep07-caisse-pos", "La caisse des points de vente", "The point-of-sale till", "video", "ep07-caisse-pos-4x5-li.mp4"),
    (8, "ep08-bornes", "Les bornes en libre-service", "Self-service kiosks", "video", "ep08-bornes-4x5.mp4"),
    (9, "ep09-code-reservation", "Du téléphone au guichet : le code de réservation", "From phone to counter: the booking code", "video", "ep09-code-reservation-4x5.mp4"),
    (10, "ep10-ecran-tv", "L'écran TV de salle", "The in-venue TV screen", "video", "ep10-ecran-tv-4x5.mp4"),
    (11, "ep11-pare-feu", "Le pare-feu des paris", "The betting firewall", "pdf", "ep11-pare-feu.pdf"),
    (12, "ep12-mobile-money", "Mobile Money : dépôts et retraits", "Mobile Money: deposits and withdrawals", "video", "ep12-mobile-money-4x5.mp4"),
    (13, "ep13-site-mobile", "Le site joueur sur mobile", "The player site on mobile", "video", "ep13-site-mobile-9x16.mp4"),
    (14, "ep14-fidelite-promo", "Fidélité, codes promo, parrainage, rechargement", "Loyalty, promo codes, referral, reload bonus", "pdf", "ep14-fidelite-promo.pdf"),
    (15, "ep15-partenaires", "L'espace partenaires : chacun voit sa commission", "The partner area: everyone sees their commission", "image", "ep15.webp"),
    (16, "ep16-support", "Le support : WhatsApp, appel dans l'app, écran du joueur en direct", "Support: WhatsApp, in-app call, live view of the player's screen", "video", "ep16-support-4x5.mp4"),
    (17, "ep17-mise-en-prod", "Comment je livre et j'exploite", "How I ship and operate", "pdf", "ep17-mise-en-prod.pdf"),
    (18, "ep18-fuseau-horaire", "Le bug du fuseau horaire caché dans cinq services", "The time zone bug hidden in five services", "image", "ep18.webp"),
    (19, "ep19-bilan", "Bilan", "Retrospective", "video", "ep19-bilan-4x5-v2.mp4"),
    (20, "ep20-agents-ia", "Piloter le chantier avec des agents IA", "Steering the build with AI agents", "video", "ep20-agents-ia-4x5.mp4"),
]
E = html.escape


def read_post(slug):
    txt = (SRC / "textes" / f"{slug}.md").read_text(encoding="utf-8")
    block = re.search(r"## Post \(à copier tel quel\)\s*```text\n(.*?)\n```", txt, re.S)
    if not block:
        raise SystemExit(f"bloc Post introuvable : {slug}")
    lines = block.group(1).strip().split("\n")
    m = re.match(r"\[(.+?) · Reconstruire RoisBet, (.+)\]", lines[0])
    if not m:
        raise SystemExit(f"en-tete de periode introuvable : {slug}")
    return m.group(1), "\n".join(lines[1:]).strip()


def month_span(period):
    found = [(p.start(), MONTHS_FR.index(p.group(0).lower())) for p in re.finditer("|".join(MONTHS_FR), period, re.I)]
    idx = [i for _, i in sorted(found)]
    return idx[0], idx[-1]


def period_en(period):
    out = period
    for fr, en in zip(MONTHS_FR, MONTHS_EN):
        out = re.sub(fr, en, out, flags=re.I)
    return out


def body_html(post):
    parts = []
    for para in re.split(r"\n\s*\n", post):
        rows = para.split("\n")
        if all(r.startswith("- ") for r in rows):
            parts.append("<ul>" + "".join(f"<li>{E(r[2:])}</li>" for r in rows) + "</ul>")
        elif para.startswith("#"):
            parts.append(f'<p class="tags">{E(para)}</p>')
        else:
            parts.append("<p>" + "<br>".join(E(r) for r in rows) + "</p>")
    return "".join(parts)


def video_len(name):
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(ROOT / "assets/roisbet/video" / name)], capture_output=True, text=True).stdout.strip()
    s = round(float(out))
    return f"{s // 60}:{s % 60:02d}"


def pdf_pages(name):
    out = subprocess.run(["pdfinfo", str(ROOT / "assets/roisbet/pdf" / name)], capture_output=True, text=True).stdout
    return int(re.search(r"Pages:\s+(\d+)", out).group(1))


def bi(fr, en, tag="span", cls="", extra=""):
    c = f' class="{cls}"' if cls else ""
    return f'<{tag}{c} data-en="{E(en)}"{extra}>{E(fr)}</{tag}>'


def media_html(n, kind, f, title, title_en):
    nn = f"ep{n:02d}"
    tall = n == 13
    alt_fr = f"Aperçu de l'épisode {n} : {title}"
    alt_en = f"Preview of episode {n}: {title_en}"
    dims = (720, 1280) if tall else (720, 900)
    pic = (f'<picture><source type="image/webp" srcset="assets/roisbet/posters/{nn}.webp">'
           f'<img src="assets/roisbet/posters/{nn}.jpg" width="{dims[0]}" height="{dims[1]}" loading="lazy" decoding="async" '
           f'alt="{E(alt_fr)}" data-en-alt="{E(alt_en)}"></picture>')
    if kind == "video":
        d = video_len(f)
        cap = bi(f"Vidéo, {d}. Sous-titres français incrustés.", f"Video, {d}. Burned-in French subtitles.", "figcaption")
        fb = bi("Voir la vidéo (MP4)", "Watch the video (MP4)", "a", extra=f' href="assets/roisbet/video/{f}"')
        vid = (f'<video controls preload="none" playsinline poster="assets/roisbet/posters/{nn}.jpg" width="{dims[0]}" height="{dims[1]}" '
               f'aria-label="{E(alt_fr)}" data-en-aria-label="{E(alt_en)}"><source src="assets/roisbet/video/{f}" type="video/mp4"><p>{fb}</p></video>')
        return f'<figure class="ep-media{" tall" if tall else ""}">{vid}{cap}</figure>', ""
    if kind == "pdf":
        p = pdf_pages(f)
        href = f"assets/roisbet/pdf/{f}"
        cap = bi(f"Carrousel, {p} pages (PDF).", f"Carousel, {p} pages (PDF).", "figcaption")
        btn = bi("Voir le carrousel (PDF)", "View the carousel (PDF)", "a", "btn-pdf", f' href="{href}" target="_blank" rel="noopener"')
        return f'<figure class="ep-media"><a href="{href}" target="_blank" rel="noopener" tabindex="-1" aria-hidden="true">{pic}</a>{cap}</figure>', btn
    href = f"assets/roisbet/full/{f}"
    cap = bi("Image fixe.", "Still image.", "figcaption")
    btn = bi("Voir l'image en grand", "View the full image", "a", "btn-pdf", f' href="{href}" target="_blank" rel="noopener"')
    return f'<figure class="ep-media"><a href="{href}" target="_blank" rel="noopener" tabindex="-1" aria-hidden="true">{pic}</a>{cap}</figure>', btn


KIND_EN = {"Service": "Service", "Interface": "Interface", "Outillage": "Tooling"}
LABEL_EN = {
    "Back-office": "Back office", "Caisse POS": "Point-of-sale till", "Tickets et paris": "Tickets and bets",
    "Cotes (fournisseurs)": "Odds (providers)", "Portefeuille": "Wallet", "Authentification et droits": "Authentication and permissions",
    "Site joueur": "Player site", "Poste parieur et codes de réservation": "Bettor station and booking codes",
    "Promotions et fidélité": "Promotions and loyalty", "Pare-feu des paris": "Betting firewall",
    "Bibliothèques partagées": "Shared libraries", "Espace partenaires": "Partner area", "Bornes et terminal": "Kiosks and terminal",
    "Support (service)": "Support (service)", "Contenu": "Content", "Diffusion": "Broadcast", "Audit": "Audit",
    "Console support": "Support console", "Infrastructure et déploiement": "Infrastructure and deployment",
    "Écran TV de salle": "In-venue TV screen", "Scripts d’exploitation": "Operations scripts",
    "Espace de travail de la plateforme": "Platform workspace", "Kiosque": "Kiosk", "Terminal (ancienne version)": "Terminal (legacy version)",
}


def fmt(n, lang):
    return f"{n:,}".replace(",", " " if lang == "fr" else ",")


def webp_size(path):
    """Largeur et hauteur d'un WebP VP8/VP8L/VP8X, lues dans l'en-tête."""
    b = path.read_bytes()[:30]
    kind = b[12:16]
    if kind == b"VP8X":
        return 1 + int.from_bytes(b[24:27], "little"), 1 + int.from_bytes(b[27:30], "little")
    if kind == b"VP8L":
        v = int.from_bytes(b[21:25], "little")
        return (v & 0x3FFF) + 1, ((v >> 14) & 0x3FFF) + 1
    return int.from_bytes(b[26:28], "little") & 0x3FFF, int.from_bytes(b[28:30], "little") & 0x3FFF


def cartes_html():
    cartes = sorted(json.loads((ROOT / "tools" / "cartes.json").read_text(encoding="utf-8")), key=lambda c: -c["commits"])
    out = []
    for c in cartes:
        s = c["slug"]
        w, h = webp_size(ROOT / "assets" / "github" / "pages" / f"{s}.webp")
        le = LABEL_EN[c["label"]]
        alt_fr = f"Page Contributeurs GitHub, {c['label']} : {fmt(c['commits'], 'fr')} commits, n°{c['rank']} des contributeurs"
        alt_en = f"GitHub Contributors page, {le}: {fmt(c['commits'], 'en')} commits, rank #{c['rank']} among contributors"
        cap_fr = f"{fmt(c['commits'], 'fr')} commits · n°{c['rank']}"
        cap_en = f"{fmt(c['commits'], 'en')} commits · rank #{c['rank']}"
        out.append(f'''<figure><a href="assets/github/pages/{s}.webp" target="_blank" rel="noopener"><img src="assets/github/pages/{s}.webp" width="{w}" height="{h}" loading="lazy" decoding="async" alt="{E(alt_fr)}" data-en-alt="{E(alt_en)}"></a>'''
                   f'''<figcaption><strong data-en="{E(le)}">{E(c['label'])}</strong><br><span data-en="{E(KIND_EN[c['kind']])}">{E(c['kind'])}</span> · <span data-en="{E(cap_en)}">{E(cap_fr)}</span></figcaption></figure>''')
    return "\n".join(out), len(cartes), sum(c["commits"] for c in cartes), sum(c["rank"] == 1 for c in cartes)


def build():
    cards, frise, ld = [], [], []
    for n, slug, t, te, kind, f in EPISODES:
        period, post = read_post(slug)
        pe = period_en(period)
        s, e = month_span(period)
        media, btn = media_html(n, kind, f, t, te)
        strip = "".join(f'<i{" class=on" if s <= m <= e else ""}></i>' for m in range(12))
        cards.append(f'''<article class="ep" id="ep-{n}" aria-labelledby="ep-{n}-t">
{media}
<div class="ep-body">
<p class="ep-num">{bi("Épisode", "Episode")} {n}</p>
<h3 id="ep-{n}-t" data-en="{E(te)}">{E(t)}</h3>
<p class="ep-period"><span class="strip" aria-hidden="true">{strip}</span>{bi(period, pe)}</p>
<details class="post"><summary>{bi("Lire le post", "Read the post (in French)")}</summary>
<div class="post-body" lang="fr">
{body_html(post)}
</div></details>
{btn}
</div>
</article>''')
        frise.append(f'<li><a href="#ep-{n}" title="{E(t)}" data-en-title="{E(te)}"><span class="f-n">{n}</span><span class="f-t" data-en="{E(te)}">{E(t)}</span>'
                     f'<span class="f-bar" aria-hidden="true"><b style="grid-column:{s + 1}/{e + 2}"></b></span><span class="sr" data-en="{E(pe)}">{E(period)}</span></a></li>')
        ld.append({"@type": "ListItem", "position": n + 1, "name": f"Reconstruire RoisBet, épisode {n} : {t}", "url": f"{SITE}/roisbet.html#ep-{n}"})
    tpl = (ROOT / "tools" / "roisbet.template.html").read_text(encoding="utf-8")
    ldj = json.dumps({"@context": "https://schema.org", "@type": "CollectionPage", "name": "Reconstruire RoisBet", "inLanguage": "fr",
                      "url": f"{SITE}/roisbet.html", "author": {"@type": "Person", "name": "Noumabeu Moutacdie Jordan", "url": f"{SITE}/"},
                      "mainEntity": {"@type": "ItemList", "numberOfItems": len(ld), "itemListElement": ld}}, ensure_ascii=False)
    grid, n_dep, n_com, n_one = cartes_html()
    tpl = (tpl.replace("%%CARTES%%", grid).replace("%%N_DEPOTS%%", str(n_dep))
           .replace("%%N_COMMITS_FR%%", fmt(n_com, "fr")).replace("%%N_COMMITS_EN%%", fmt(n_com, "en")).replace("%%N_UN%%", str(n_one)))
    out = tpl.replace("%%FRISE%%", "\n".join(frise)).replace("%%EPISODES%%", "\n".join(cards)).replace("%%JSONLD%%", ldj)
    (ROOT / "roisbet.html").write_text(out, encoding="utf-8")
    print("roisbet.html :", len(out.splitlines()), "lignes")


build()
