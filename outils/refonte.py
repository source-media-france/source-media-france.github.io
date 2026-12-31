# Refonte du 25 novembre 2026 : menus, calendrier, pages par thème, À propos en plusieurs pages,
# contribuer (formulaire), contact. Lancer depuis site/ : python3 -I refonte.py
import os, re, glob, sys, datetime, subprocess
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

SITE = os.getcwd()
FONTS = ('<link rel="preconnect" href="https://fonts.googleapis.com">\n<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>\n'
         '<link href="https://fonts.googleapis.com/css2?family=Source+Code+Pro:wght@400;700&family=Source+Sans+3:wght@400;700&family=Source+Serif+4:ital@1&display=swap" rel="stylesheet">')

EMAIL = "source.media.france@gmail.com"
INSTA = "https://www.instagram.com/source.media.france/"
TIKTOK = "https://www.tiktok.com/@source.media.france"
LINKEDIN = "https://www.linkedin.com/company/source-media-france/"
YOUTUBE = "https://www.youtube.com/@source.media.france"
FACEBOOK = "https://www.facebook.com/profile.php?id=61597128059710"

UGE = "Université Gustave Eiffel"
PERS = {
    "HB": ("Hanna Bony", "Doctorante en économie", UGE),
    "MC": ("Melchior Clerc", "Doctorant", "CERDI, Université Clermont Auvergne"),
    "MT": ("Marine de Talancé", "Enseignante-chercheuse en économie", UGE),
    "MF": ("Marin Ferry", "Enseignant-chercheur en économie", UGE),
    "AR": ("Andrea Rouchon", "Doctorant en économie", UGE),
}
def cartouche(k):
    nom, titre, etab = PERS[k]
    return f'<span class="cartouche">{nom} · {titre} · {etab}</span>'

# ------------------------------------------------------------------ thèmes et vidéos
THEMES = [
    ("le-media", "Le média", "Qui sommes-nous, et comment on travaille ?", "La vidéo qui présente SOURCE ? : qui nous sommes, et comment on va chercher la source. Notre méthode est détaillée sur la page <a href='../methode.html'>Méthode</a>."),
    ("comprendre-les-chiffres", "Comprendre les chiffres", "Comment lire un chiffre ou une étude sans se faire avoir ?", "Une série de fond, sans lien avec l'actualité : une confusion par vidéo. Les autres séries y renvoient au lieu de tout réexpliquer."),
    ("immigration", "Immigration", "Que peut-on affirmer avec certitude sur l'immigration en France ?", "Une série de Marine de Talancé. On commence par les mots : sans les définitions, aucun chiffre ne se comprend."),
    ("inegalites", "Inégalités femmes-hommes", "D'où viennent les écarts de salaire et d'emploi entre les femmes et les hommes ?", "Une série de Marine de Talancé : ce que la recherche mesure des inégalités entre les femmes et les hommes au travail, à commencer par ce qui change à la naissance d'un enfant."),
    ("dette-publique", "Dette publique", "La dette publique est-elle un vrai problème, et pour qui ?", "Une série de Marin Ferry : ce qu'est la dette, pourquoi elle augmente, puis s'il faut s'en inquiéter."),
    ("aide-au-developpement", "Aide au développement", "L'aide publique au développement, c'est quoi, et est-ce que ça marche ?", "Une série de Marin Ferry en deux épisodes : ce qu'est l'aide publique au développement et d'où vient l'argent, puis ce que la recherche dit de son efficacité."),
    ("corruption", "Corruption", "Comment définir, mesurer, expliquer et combattre la corruption ?", "Une série d'Andrea Rouchon en cinq épisodes."),
    ("education", "Éducation", "Parmi les mesures dont on parle à l'école, lesquelles ont fait leurs preuves ?", "Ce que la recherche a mesuré sur l'école, mesure par mesure."),
    ("violences", "Violences sexistes et sexuelles", "Que sait-on de ce qui réduit les violences conjugales ?", "Un sujet sensible : chaque vidéo est relue par le comité, et le numéro d'écoute 3919 est à l'écran."),
]
TH = {k: (n, q, d) for k, n, q, d in THEMES}

# statut : "date" (sortie prévue à une date), "pilote" (tourné, non publié), "prevue" (date à fixer)
V = [
 dict(t="Présentation du média", th="le-media", date="2026-12-01", page="presentation-du-media.html", a="HB", duree="45 s",
      x="Des chercheurs vont chercher la source de ce qu'on entend partout : un chiffre ou une actu, ce que la recherche en dit, et une minute pour le raconter, la source à l'écran."),
 dict(t="Immigré ou étranger : est-ce la même chose ?", th="immigration", ep=1, date="2026-12-01", page="immigre-ou-etranger.html", a="MT",
      x="La différence entre immigré et étranger, selon l'Insee : on reste immigré toute sa vie, on cesse d'être étranger en devenant français."),
 dict(t="La dette publique, c'est quoi ?", th="dette-publique", ep=1, date="2026-12-01", page="dette-publique-c-est-quoi.html", a="MF",
      x="Qui emprunte quand on parle de dette publique, et comment un déficit se transforme en dette."),
 dict(t="La corruption, c'est quoi ?", th="corruption", ep=1, date="2026-12-01", page="corruption-definition.html", a="AR",
      x="Utiliser le pouvoir lié à une fonction publique à des fins personnelles, en violation de règles en vigueur. Dans les sociétés démocratiques, elle prend trois formes : grande, bureaucratique et législative. Ces formes reflètent les institutions de chaque pays, et la frontière avec certaines pratiques légales est parfois floue."),
 dict(t="Moins d'élèves par classe, ça marche ?", th="education", date="2026-12-01", page="taille-des-classes.html", a="HB", duree="70 s",
      x="Ce qu'ont montré le Tennessee et les CP dédoublés en France : ça aide les plus jeunes, surtout les plus défavorisés. Au lycée, personne n'a fait le test."),
 dict(t="Le Français « moyen » existe-t-il ?", th="comprendre-les-chiffres", date="2026-12-06", page="moyenne-mediane.html", a="HB", duree="45 s",
      x="Pourquoi le salaire moyen n'est pas le salaire du milieu, avec les chiffres 2025 de l'Insee : la moyenne et la médiane."),
 dict(t="Migrant ou réfugié : est-ce la même chose ?", th="immigration", ep=2, date="2026-12-09", page="migrant-ou-refugie.html", a="MT",
      x="Pourquoi « migrant » est un mot large et « réfugié » un statut précis, défini par la Convention de Genève de 1951."),
 dict(t="Pourquoi la dette publique augmente-t-elle ?", th="dette-publique", ep=2, date="2026-12-11", page="dette-publique-pourquoi-elle-augmente.html", a="MF",
      x="La différence entre le déficit et la dette, et pourquoi la dette monte tant que le déficit dépasse ce qui est remboursé : l'image de la baignoire."),
 dict(t="Peut-on mesurer la corruption ?", th="corruption", ep=2, date="2026-12-13", page="peut-on-mesurer-la-corruption.html", a="AR",
      x="On ne mesure jamais la corruption en entier, mais on en mesure des traces : des avis, des pots-de-vin déclarés, de l'argent qui n'arrive pas, des routes qui coûtent moins que prévu."),
 dict(t="Pourquoi la corruption varie-t-elle d'un pays à l'autre ?", th="corruption", ep=3, date="2027-01-01", a="AR", page="pourquoi-la-corruption-varie.html",
      x="La richesse compte, mais pas seulement : à revenu égal, les écarts restent grands. L'État de droit, l'éducation ou une démocratie ancienne reviennent souvent, mais ce sont surtout des corrélations."),
 dict(t="La France dépense-t-elle plus que les autres pour l'école ?", th="education", date="2027-01-03", a="MT", page="depenses-d-education.html",
      x="En part du PIB, un peu plus que la moyenne de l'OCDE ; par élève, à peine plus ; et un peu moins une fois corrigée la façon de compter les retraites des fonctionnaires."),
 # calendrier voté à la réunion du 14 décembre 2026 (reunions/2026-12-14-reunion-4)
 dict(t="Avoir un enfant, ça change votre salaire ?", th="inegalites", date="2026-12-17", a="MT", page="penalite-de-l-enfant.html",
      x="Après une naissance, le salaire des mères décroche et celui des pères ne bouge pas : c'est la pénalité de l'enfant, mesurée en France et dans 134 pays."),
 dict(t="L'aide publique au développement, c'est quoi ?", th="aide-au-developpement", ep=1, date="2026-12-19", a="MF", page="aide-au-developpement-c-est-quoi.html",
      x="De l'argent public, donné ou prêté par des pays riches à des pays plus pauvres : d'où il vient, par où il passe, et ce qu'il pèse dans le budget."),
 dict(t="Taxe foncière à Paris : +\u00a07\u00a0points ou +\u00a052\u00a0%\u00a0?", th="comprendre-les-chiffres", date="2026-12-23", a="MT", page="points-ou-pourcentage.html",
      x="Le taux de la taxe foncière à Paris est passé de 13,5 % à 20,5 % : 7 points de plus, ou 52 % de plus. La même hausse, dite de deux façons."),
 dict(t="L'aide au développement est-elle inefficace ?", th="aide-au-developpement", ep=2, date="2026-12-29", a="MF", page="aide-au-developpement-est-elle-inefficace.html",
      x="Cinquante ans de recherche en trois périodes : pas de consensus d'abord, des effets sous conditions ensuite, puis des études projet par projet qui montrent que l'aide compte."),
 dict(t="Un million, un milliard", th="comprendre-les-chiffres", date="2026-12-15", a="HB", page="un-million-un-milliard.html", x="Entre un million et un milliard, tout est multiplié par mille : de la France à la Lune, puis les 54 milliards du budget 2027 ramenés à chaque habitant."),
 dict(t="Ce graphique dit-il la vérité ?", th="comprendre-les-chiffres", date="2026-12-27", a="HB", page="ce-graphique-dit-il-la-verite.html", x="Avant de croire un graphique, deux questions : d'où part l'échelle, et quelle durée il montre. Avec le chômage, sur un an puis sur dix ans."),
 dict(t="Combien y a-t-il d'immigrés en France ?", th="immigration", ep=3, a="MT", x="Pourquoi on entend des chiffres si différents : ça dépend de qui compte, et comment."),
 dict(t="Faut-il s'inquiéter de la dette ?", th="dette-publique", ep=3, a="MF", x="Pourquoi tout dépend de la taille de la dette par rapport à l'économie."),
 dict(t="Quelles sont les conséquences de la corruption sur l'économie ?", th="corruption", ep=4, a="AR", x=""),
 dict(t="Comment lutter contre la corruption ?", th="corruption", ep=5, a="AR", x=""),
 dict(t="285 000 victimes : les violences augmentent-elles ?", th="violences", a="HB", page="violences-conjugales-285000.html", x="Ce que compte le chiffre des violences conjugales enregistrées : ce que la police voit, pas tout ce qui se passe."),
 dict(t="Tribunaux spécialisés dans les violences intrafamiliales : ce que l'Espagne a vu", th="violences", date="2026-12-07", a="HB", page="tribunaux-specialises.html", x="En Espagne, les tribunaux spécialisés ont fait monter les plaintes et accéléré les jugements, sans mieux protéger des violences les plus graves."),
 dict(t="Le loyer protège-t-il des violences conjugales ?", th="violences", date="2026-12-21", a="HB", page="loyer-et-violences.html", x="Ce qu'une étude sur San Francisco a trouvé : quand le loyer pèse moins, il y a moins de tensions d'argent dans le couple, et moins de violences."),
]

JOURS = ["lundi", "mardi", "mercredi", "jeudi", "vendredi", "samedi", "dimanche"]
MOIS = ["janvier", "février", "mars", "avril", "mai", "juin", "juillet", "août", "septembre", "octobre", "novembre", "décembre"]
def date_long(iso, jour=True):
    import datetime
    d = datetime.date.fromisoformat(iso)
    n = "1<sup>er</sup>" if d.day == 1 else str(d.day)
    return (JOURS[d.weekday()] + " " if jour else "") + f"{n} {MOIS[d.month-1]}"

# ------------------------------------------------------------------ Les vidéos publiées, à regarder sur leur page
# À chaque sortie : ajouter ici la page et l'identifiant YouTube (la fin de l'adresse youtube.com/shorts/…),
# et la miniature dans assets/videos/<nom de la page>.jpg (600 × 1067).
YT = {
    "presentation-du-media": "u5tp_oVbcWs",
    "immigre-ou-etranger": "XXbsqpyGhyI",
    "dette-publique-c-est-quoi": "Q-Y9stqWOTo",
    "corruption-definition": "J5bfzKWu-0A",
    "taille-des-classes": "Q1ztp5QlJV0",
    "moyenne-mediane": "Nk6o_oIbeM4",
    "tribunaux-specialises": "L1HzVYQYZ7M",
    "migrant-ou-refugie": "WAwnHUTKD88",
    "dette-publique-pourquoi-elle-augmente": "ThFe_8-4nJA",
    "peut-on-mesurer-la-corruption": "qXotXpK19dQ",
    "un-million-un-milliard": "VWJ5YrGNSTY",
    "penalite-de-l-enfant": "uBkWEyt-t-U",
    "aide-au-developpement-c-est-quoi": "MB2hKlNI2CY",
    "loyer-et-violences": "kKqGJDX30u4",
    "points-ou-pourcentage": "oOZDuaOLS5s",
    "ce-graphique-dit-il-la-verite": "gDjnYvCfWDc",
    "aide-au-developpement-est-elle-inefficace": "vPBfbGYudbM",
}
def en_ligne(v):
    """Une vidéo est « sortie » dès que son identifiant YouTube est dans YT."""
    return bool(v.get("page")) and v["page"][:-5] in YT

def carte(v, prefix="", montrer_theme=False, montrer_date=True, vide=""):
    bits = []
    if montrer_theme: bits.append(TH[v["th"]][0])
    if v.get("ep"): bits.append(f"épisode {v['ep']}")
    if v.get("date"):
        if montrer_date: bits.append(("sortie le " if en_ligne(v) else "à paraître le ") + date_long(v["date"]))
    else: bits.append("bientôt")
    h3 = f'<h3><a href="{prefix}{v["page"]}">{v["t"]}</a></h3>' if v.get("page") else f'<h3>{v["t"]}</h3>'
    x = v["x"] or vide
    p = "" if not x else f'<p>{x}</p>' if v.get("page") else f'<p class="gris">{x}</p>'
    if v.get("a"):
        nom, titre, etab = PERS[v["a"]]
        sous = f'<span class="qui-titre">{titre} · {etab}</span>'
        avec = f'\n      <p class="avec">Avec <strong>{nom}</strong>{sous}</p>'
    else:
        avec = ""
    return f'''    <article class="carte{'' if v.get('page') else ' a-venir'}">
      <span class="format">{" · ".join(bits)}</span>
      {h3}{chr(10) + "      " + p if p else ""}{avec}
    </article>'''

def cartes(vs, prefix="", montrer_theme=False, montrer_date=True, vide=""):
    return '  <div class="cartes">\n' + "\n".join(carte(v, prefix, montrer_theme, montrer_date, vide) for v in vs) + '\n  </div>'

# ------------------------------------------------------------------ gabarit commun
def nav(p, cur):
    th = "\n".join(f'        <a href="{p}videos/{k}.html">{n}</a>' for k, n, _, _ in THEMES)
    c = lambda key: ' aria-current="page"' if cur == key else ''
    return f'''<nav class="nav" aria-label="Navigation">
    <details class="menu">
      <summary{c("videos")}>Vidéos</summary>
      <div class="menu-liste">
        <a href="{p}videos/calendrier.html">Le calendrier des sorties</a>
        <a href="{p}videos/index.html">Toutes les séries</a>
        <span class="menu-titre">Par thème</span>
{th}
      </div>
    </details>
    <a href="{p}notions.html"{c("notions")}>Notions</a>
    <a href="{p}methode.html"{c("methode")}>Méthode</a>
    <details class="menu menu-droite">
      <summary{c("apropos")}>À propos</summary>
      <div class="menu-liste">
        <a href="{p}a-propos.html">Notre mission</a>
        <a href="{p}equipe.html">Qui sommes-nous ?</a>
        <a href="{p}contributeurs.html">Nos contributeurs</a>
        <a href="{p}contribuer.html">Contribuer</a>
        <a href="{p}contact.html">Contact</a>
      </div>
    </details>
    <a href="{p}contribuer.html" class="nav-contribuer"{c("contribuer")}>Contribuer</a>
  </nav>'''

def footer(p):
    return f'''<footer class="pied"><div class="wrap">
  <p class="signature"><span class="surligne">T'as la source ? On va la chercher.</span></p>
  <p>SOURCE ? est une association de chercheurs (loi 1901). Toutes les contributions sont bénévoles ; le média n'a ni financement ni partenaire.</p>
  <p class="reseaux"><a href="{INSTA}">Instagram</a> · <a href="{TIKTOK}">TikTok</a> · <a href="{YOUTUBE}">YouTube</a> · <a href="{FACEBOOK}">Facebook</a> · <a href="{LINKEDIN}">LinkedIn</a> · <a href="mailto:{EMAIL}">{EMAIL}</a></p>
  <p>Une erreur dans une vidéo ? <a href="{p}corrections.html">Signalez-la</a>. Vous êtes chercheur ou chercheuse ? <a href="{p}contribuer.html">Proposez un script</a>.</p>
  <p class="meta">Site de coulisses de SOURCE ? · <a href="{p}contact.html">contact</a></p>
</div></footer>'''

def doc(fname, titre, desc, sur, h1, sous, main, cur, sous_voix="nous"):
    p = "../" if fname.startswith("videos/") else ""
    sous_html = f'<p class="sous">{sous}</p>' if sous_voix == "dit" else f'<p class="explique">{sous}</p>'
    html = f'''<!doctype html>
<html lang="fr">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{titre}</title>
<meta name="description" content="{desc}">
<link rel="icon" href="{p}assets/logo/logo-jaune.png">
{FONTS}
<link rel="stylesheet" href="{p}style.css?v=20261228">
</head>
<body>
<a class="saut" href="#contenu">Aller au contenu</a>
<header class="entete"><div class="wrap">
  <a class="logo" href="{p}index.html"><span class="c">[</span>SOURCE<span class="q">?</span><span class="c">]</span></a>
  {nav(p, cur)}
</div></header>

<section class="titre"><div class="wrap">
  <p class="sur">{sur}</p>
  <h1>{h1}</h1>
  {sous_html}
</div></section>

<main id="contenu" class="contenu"><div class="wrap">

{main}

</div></main>

{footer(p)}
<script src="{p}site.js?v=20261228"></script>
</body>
</html>
'''
    open(os.path.join(SITE, fname), "w", encoding="utf-8").write(html)
    print("ok", fname)

def num(i, t, ident=None):
    idattr = f' id="{ident}"' if ident else ''
    return f'<h2{idattr}><span class="num">{i}</span>{t}</h2>'

# ------------------------------------------------------------------ 1. Calendrier
# Deux vues des mêmes vidéos : le calendrier en images (une grille par mois, un visage par sortie)
# et le programme (la liste, avec les titres). site.js n'affiche qu'un mois à la fois, marque le
# jour J, filtre les deux vues par thème et par intervenant, et ouvre la fiche d'une vidéo au clic.
# Sans JavaScript : tous les mois à la suite, tout le programme, et chaque vidéo mène à sa page.
# Les mois vont du premier au dernier mois daté, et au moins jusqu'à MOIS_OUVERT.
MOIS_OUVERT = (2027, 1)
MOIS_COURTS = ["janv.", "févr.", "mars", "avr.", "mai", "juin", "juil.", "août", "sept.", "oct.", "nov.", "déc."]
JOURS_COURTS = ["Lun.", "Mar.", "Mer.", "Jeu.", "Ven.", "Sam.", "Dim."]
def affiche(v):
    """La petite miniature d'une vidéo (240 × 427), fabriquée à partir de assets/videos/<page>.jpg ; vide s'il n'y en a pas."""
    if not v.get("page"): return ""
    nom = v["page"][:-5] + ".jpg"
    grande, petite = os.path.join(SITE, "assets/videos", nom), os.path.join(SITE, "assets/videos/mini", nom)
    if not os.path.exists(grande): return ""
    if not os.path.exists(petite) or os.path.getmtime(petite) < os.path.getmtime(grande):
        os.makedirs(os.path.dirname(petite), exist_ok=True)
        subprocess.run(["sips", "-z", "427", "240", grande, "--out", petite], check=True, stdout=subprocess.DEVNULL)
    return f'<img src="../assets/videos/mini/{nom}" alt="" width="240" height="427" loading="lazy">'
def lien_cal(v, classe, corps):
    """Une vidéo cliquable, dans la grille ou dans le programme : un lien si elle a une page, sinon un bouton (site.js)."""
    balise, href = ("a", f' href="{v["page"]}"') if v.get("page") else ("button", "")
    etat = "en-ligne" if en_ligne(v) else "a-venir"
    typ = "" if v.get("page") else ' type="button"'
    return f'<{balise}{typ} class="{classe} {etat}"{href} data-fiche="fiche-{V.index(v)}" data-theme="{v["th"]}" data-qui="{v["a"]}" aria-label="{v["t"]}, {"en ligne" if en_ligne(v) else "à venir"}">{corps}</{balise}>'
def tete(v):
    return affiche(v) or '<span class="cal-sans" aria-hidden="true">?</span>'
def insecable(t):
    return re.sub(r" ([?:!»%])", "\u00a0\\1", t).replace("« ", "«\u00a0")
def ligne_prog(v):
    if v.get("date"):
        d = datetime.date.fromisoformat(v["date"])
        quand = f'<span class="prog-date" data-jour="{v["date"]}"><b>{d.day}</b><small>{JOURS_COURTS[d.weekday()].lower()} {MOIS_COURTS[d.month-1]}</small></span>'
    else:
        quand = '<span class="prog-date"><small>bientôt</small></span>'
    ep = f" · épisode {v['ep']}" if v.get("ep") else ""
    return "    " + lien_cal(v, "prog-ligne", f'{quand}<span class="prog-texte"><span class="prog-titre">{insecable(v["t"])}</span><span class="prog-de">{PERS[v["a"]][0]} · {TH[v["th"]][0]}{ep}</span></span><span class="prog-tete">{tete(v)}</span>')
def fiche_cal(v):
    """Ce qui s'ouvre au clic dans le calendrier : la carte de la vidéo, sa miniature si elle est sortie, le lien vers sa page."""
    img = affiche(v).replace("/mini/", "/").replace('width="240" height="427"', 'width="600" height="1067"')
    lien = ""
    if v.get("page"):
        lien = f'<p><a class="fiche-lien" href="{v["page"]}">{"Voir la vidéo et ses sources" if en_ligne(v) else "Lire la page et ses sources"}</a></p>'
    return f'''  <template id="fiche-{V.index(v)}">
{img}
{carte(v, montrer_theme=True, vide="Le résumé sera disponible à la date de sortie.")}
{lien}
  </template>'''
def grille_mois(annee, mois):
    premier = datetime.date(annee, mois, 1)
    debut = premier - datetime.timedelta(days=premier.weekday())
    suivant = datetime.date(annee + (mois == 12), mois % 12 + 1, 1)
    fin = suivant - datetime.timedelta(days=1)
    fin = fin + datetime.timedelta(days=6 - fin.weekday())
    cases = []
    d = debut
    while d <= fin:
        iso = d.isoformat()
        if d.month != mois:
            cases.append('      <div class="cal-jour hors" aria-hidden="true"></div>')
        else:
            vs = [v for v in V if v.get("date") == iso]
            n = "1<sup>er</sup>" if d.day == 1 else str(d.day)
            etiq = "".join(lien_cal(v, "cal-video", tete(v)) for v in vs) + (f'<span class="cal-plus" aria-hidden="true">+{len(vs)-1}</span>' if len(vs) > 1 else "")
            classe = "cal-jour" + ("" if vs else " vide")
            cases.append(f'      <div class="{classe}" data-jour="{iso}" data-nom="{date_long(iso).replace("<sup>er</sup>", "er")}"><span class="cal-date">{n}</span>{etiq}</div>')
        d += datetime.timedelta(days=1)
    entete = "".join(f'<div>{j}</div>' for j in JOURS_COURTS)
    return f'''  <div class="cal">
    <div class="cal-entete" aria-hidden="true">{entete}</div>
    <div class="cal-grille">
{chr(10).join(cases)}
    </div>
  </div>'''
dates_mois = sorted({(int(j[:4]), int(j[5:7])) for j in [v["date"] for v in V if v.get("date")]})
mois_cal = [dates_mois[0]]
while mois_cal[-1] < max(dates_mois[-1], MOIS_OUVERT):
    an, mo = mois_cal[-1]
    mois_cal.append((an + (mo == 12), mo % 12 + 1))
blocs_mois, boutons_mois = [], []
for an, mo in mois_cal:
    cle, nom_mois = f"{an}-{mo:02d}", f"{MOIS[mo-1].capitalize()} {an}"
    vide_mois = "" if (an, mo) in dates_mois else f'\n  <p class="cal-rien">Les dates de {MOIS[mo-1]} seront ajoutées ici. En attendant, voici <a href="#bientot">les prochaines vidéos</a>.</p>'
    boutons_mois.append(f'<button type="button" data-mois="{cle}">{nom_mois}</button>')
    blocs_mois.append(f'''  <section class="cal-bloc" id="mois-{cle}" data-mois="{cle}" aria-label="{nom_mois}">
  <h3 class="cal-nom">{nom_mois}</h3>{vide_mois}
{grille_mois(an, mo)}
  </section>''')
barre_mois = f'''  <div class="cal-barre" role="group" aria-label="Choisir un mois" hidden>
    <button type="button" class="cal-fleche" data-pas="-1" aria-label="Mois précédent">←</button>
    {"".join(boutons_mois)}
    <button type="button" class="cal-fleche" data-pas="1" aria-label="Mois suivant">→</button>
  </div>'''
fiches_cal = chr(10).join(fiche_cal(v) for v in V)
legende = '''  <p class="cal-legende"><span class="cal-cle"><span class="cal-puce">12</span> en ligne</span> <span class="cal-cle"><span class="cal-puce a-venir">12</span> à venir</span> <span class="cal-cle"><span class="cal-puce aujourdhui">12</span> aujourd'hui</span></p>'''
# Les filtres : seulement les thèmes et les personnes qui ont au moins une vidéo.
options = "".join(f'<option value="{k}">{n}</option>' for k, n, _, _ in THEMES if any(v["th"] == k for v in V))
def visage(k):
    """La miniature la plus récente de la personne, pour son bouton."""
    vs = sorted([v for v in V if v["a"] == k and v.get("date") and affiche(v)], key=lambda v: v["date"])
    return affiche(vs[-1]).replace(' loading="lazy"', "") if vs else ""
boutons_qui = "".join(f'<button type="button" data-qui="{k}" aria-pressed="false" aria-label="{PERS[k][0]}">{visage(k)}{PERS[k][0].split()[0]}</button>' for k in PERS if any(v["a"] == k for v in V))
filtres = f'''  <div class="cal-filtres" hidden>
    <label>Thème <select data-filtre="theme"><option value="">Tous les thèmes</option>{options}</select></label>
    <div class="cal-qui" role="group" aria-label="Intervenant"><span class="cal-qui-nom">Avec</span><button type="button" data-qui="" aria-pressed="true">Tout le monde</button>{boutons_qui}</div>
  </div>
  <p class="cal-compte" aria-live="polite" hidden></p>'''
def groupe(titre, vs, ident):
    return f'''  <section class="prog-groupe" id="{ident}">
  <h2>{titre}</h2>
  <div class="prog">
{chr(10).join(ligne_prog(v) for v in vs)}
  </div>
  </section>''' if vs else ""
datees = sorted([v for v in V if v.get("date")], key=lambda v: v["date"])
programme = (chr(10) + chr(10)).join(g for g in (
    groupe("Prochainement", [v for v in datees if not en_ligne(v)], "prochainement"),
    groupe("Bientôt", [v for v in V if not v.get("date") and not v.get("pilote")], "bientot"),
    groupe("Déjà en ligne", [v for v in datees[::-1] if en_ligne(v)], "en-ligne")) if g)
main = f'''  <p>Toutes les sorties, passées et à venir. Cliquez sur une vidéo pour voir de quoi il s'agit.</p>

  <div class="cal-duo">
{filtres}

  <div class="cal-gauche">
{barre_mois}

{(chr(10) + chr(10)).join(blocs_mois)}

{legende}
  </div>

  <div class="cal-droite">
{programme}
  </div>
  </div>

{fiches_cal}
'''
doc("videos/calendrier.html", "Le calendrier des sorties · SOURCE ?",
    "Les dates de sortie des vidéos SOURCE ? à partir du 1er décembre 2026, et les vidéos prévues.",
    "vidéos", "Le calendrier des sorties", "Lancement le mardi 1<sup>er</sup> décembre 2026 : cinq vidéos le premier jour, puis de nouvelles vidéos chaque semaine.", main, "videos")

# ------------------------------------------------------------------ 2. Une page par thème
def ordre(v):
    groupe = 0 if (v.get("page") and v.get("date")) else 1 if v.get("pilote") else 2 if v.get("date") else 3
    return (groupe, v.get("ep") or 99, v.get("date") or "9999")
for k, n, q, d in THEMES:
    vs = sorted([v for v in V if v["th"] == k], key=ordre)
    autres = " · ".join(f'<a href="{kk}.html">{nn}</a>' for kk, nn, _, _ in THEMES if kk != k)
    main = f'''  <p>{d}</p>

{cartes(vs, vide="Le résumé sera disponible à la date de sortie.")}

  <p class="meta">Les autres séries : {autres}</p>'''
    doc(f"videos/{k}.html", f"{n} · SOURCE ?", f"{q} Les vidéos SOURCE ? sur ce thème, avec leurs sources et leurs données.",
        "série", n, q, main, "videos")

# ------------------------------------------------------------------ 3. Toutes les séries
tuiles = []
for k, n, q, d in THEMES:
    vs = [v for v in V if v["th"] == k]
    prochaines = sorted(v["date"] for v in vs if v.get("date") and not en_ligne(v))
    nb = sum(en_ligne(v) for v in vs)
    info = f"{len(vs)} vidéo{'s' if len(vs) > 1 else ''}"
    if nb: info += f" · {nb} en ligne"
    if prochaines: info += " · prochaine le " + date_long(prochaines[0], jour=False)
    tuiles.append(f'''    <a class="serie" href="{k}.html">
      <span class="format">{info}</span>
      <h3>{n}</h3>
      <p>{q}</p>
    </a>''')
main = f'''  <p>Chaque série prend un thème et le découpe en vidéos d'une minute, qui se comprennent chacune seule. Pour voir les vidéos dans l'ordre de leur sortie, ouvrez <a href="calendrier.html">le calendrier</a>.</p>

  <div class="series">
{chr(10).join(tuiles)}
  </div>'''
doc("videos/index.html", "Les séries · SOURCE ?", "Les séries de vidéos SOURCE ?, par thème : le média, comprendre les chiffres, immigration, inégalités femmes-hommes, dette publique, aide au développement, corruption, éducation, violences.",
    "vidéos", "Les séries", "Une série par thème. Chaque vidéo a sa page, avec un résumé, l'explication en images, les sources et les données.", main, "videos")

# ------------------------------------------------------------------ 4. Notre mission (À propos)
main = f'''  <div class="sommaire"><ul>
    <li><a href="#mission">Notre mission</a></li>
    <li><a href="#pas">Ce que SOURCE ? n'est pas</a></li>
    <li><a href="#engagements">Nos engagements</a></li>
    <li><a href="#independance">Indépendance</a></li>
  </ul></div>

  {num(1, "Notre mission", "mission")}

  <p>SOURCE ? utilise la recherche scientifique pour aider à comprendre les sujets qui circulent dans la société et sur Internet.</p>

  <p>Nous partons d'une question, d'une affirmation, d'une donnée, d'une actualité ou d'un contenu qui interpelle le public, puis nous cherchons ce que les travaux scientifiques permettent réellement d'en dire.</p>

  <p>Nous nous adressons d'abord aux 18-30 ans, et plus largement à toute personne qui s'informe sur les réseaux sociaux. <strong>Personne n'est censé connaître le sujet avant de regarder la vidéo.</strong> Nous simplifions l'explication, pas la science.</p>

  <div class="principe"><p>Tout peut devenir un sujet.<br>La recherche est notre méthode.<br>La vulgarisation est notre responsabilité.</p></div>

  {num(2, "Ce que SOURCE ? n'est pas", "pas")}

  <ul>
    <li><strong>Pas un média politique ni militant.</strong> Nous pouvons traiter de politique ou de politiques publiques quand la recherche permet d'éclairer le sujet. Nous ne soutenons ni parti ni candidat.</li>
    <li><strong>Pas un distributeur de verdicts.</strong> Nous ne répondons pas « vrai » ou « faux ». La conclusion peut être : confirmé, démonté, plus compliqué, ou « on ne sait pas ».</li>
    <li><strong>Pas un compte qui démonte les gens.</strong> Un contenu ou un commentaire est une porte d'entrée vers le sujet, pas une cible. Nous répondons à la phrase, pas à la personne.</li>
    <li><strong>Pas un média d'économie.</strong> Le comité compte surtout des économistes, mais la question détermine l'expertise nécessaire : nous mobilisons les disciplines pertinentes et nous faisons relire par elles.</li>
  </ul>

  {num(3, "Nos engagements", "engagements")}

  <ul>
    <li>Citer nos sources, à l'écran et sur ce site.</li>
    <li>Corriger nos erreurs, publiquement : voir <a href="corrections.html">les corrections</a>.</li>
    <li>Signaler les incertitudes importantes.</li>
    <li>Ne pas exagérer les résultats scientifiques, et choisir nos mots selon le degré de certitude.</li>
    <li>Ne pas fabriquer artificiellement une controverse.</li>
    <li>Respecter les chercheurs et les populations concernées.</li>
    <li>Privilégier la compréhension au sensationnel : l'accroche peut être accrocheuse, jamais trompeuse.</li>
  </ul>

  <p>Chaque vidéo distingue le résultat de son interprétation, la corrélation de la causalité, une étude isolée de l'ensemble de la recherche, et l'opinion du chercheur du résultat scientifique. Le détail est dans <a href="methode.html">notre méthode</a>.</p>

  {num(4, "Indépendance", "independance")}

  <p>SOURCE ? est une association loi 1901, déclarée en décembre 2026 sous le numéro RNA W771023813. Elle a pour objet de produire et de diffuser des contenus d'information fondés sur la recherche scientifique et relus par des chercheurs, d'en rendre publiques les sources, les données et les méthodes, de mener des actions d'éducation aux médias et à l'information, et de former des chercheurs à la communication scientifique.</p>

  <p>Son bureau : <strong>Hanna Bony</strong>, présidente ; <strong>Marine de Talancé</strong>, trésorière ; <strong>Marin Ferry</strong>, secrétaire.</p>

  <p>L'association est indépendante de tout parti politique, de tout intérêt économique et de toute institution : aucun financeur, partenaire ou donateur ne peut intervenir dans le choix, l'écriture ou la publication des contenus. Elle n'a aujourd'hui ni financement ni partenaire, et toutes les contributions sont bénévoles. Ses statuts l'engagent à publier chaque année sur ce site la liste de ses financements : de qui ils viennent et à quoi ils servent.</p>

  <p>Les chercheurs parlent en leur nom, pas au nom de leur institution. Les prises de position n'engagent que leur auteur.</p>

  <p><strong>Intelligence artificielle.</strong> Les scripts sont écrits par des humains. L'intelligence artificielle peut servir au montage (sous-titres, découpe, son), jamais à l'écriture.</p>'''
doc("a-propos.html", "Notre mission · SOURCE ?", "La mission de SOURCE ?, ce que le média n'est pas, ses engagements et son indépendance.",
    "à propos", "Notre mission", "Un média fait par des chercheurs, pour comprendre ce qui circule.", main, "apropos")

# ------------------------------------------------------------------ 5. Qui sommes-nous ?
LIENS = {
    "HB": [("Site", "https://hannabony.com/"), ("LinkedIn", "https://www.linkedin.com/in/hannabony/")],
    "MC": [("Site", "https://melchiorclerc.github.io/"), ("LinkedIn", "https://www.linkedin.com/in/melchior-clerc-443851200/")],
    "MT": [("Site", "https://marinedetalance.weebly.com/"), ("LinkedIn", "https://www.linkedin.com/in/marine-de-talanc%C3%A9-71893b46/")],
    "MF": [("Site", "https://marinferry.github.io/"), ("LinkedIn", "https://www.linkedin.com/in/marin-ferry/")],
    "AR": [("LinkedIn", "https://www.linkedin.com/in/andrearouchon/")],
}
MEMBRES = [
    ("HB", "Membre du comité directeur. Présidente de l'association."),
    ("MC", "Membre du comité directeur."),
    ("MT", "Membre du comité directeur. Trésorière de l'association."),
    ("MF", "Membre du comité directeur. Secrétaire de l'association."),
    ("AR", "Membre du comité directeur. Membre fondateur de l'association. Il a construit l'espace de travail du collectif."),
]
SPECIALITES = {
    "HB": "Violences faites aux femmes, normes sociales, évaluation des politiques publiques",
    "MC": "Migrations et dynamiques familiales",
    "MT": "Économie de l'éducation, migrations, évaluation des politiques publiques",
    "MF": "Financement international et intérieur, économie politique, politiques environnementales",
    "AR": "Corruption, dette, performances des firmes",
}
SERIES = {
    "HB": ["le-media", "comprendre-les-chiffres", "education", "violences"],
    "MC": [],
    "MT": ["immigration", "inegalites", "comprendre-les-chiffres", "education"],
    "MF": ["dette-publique", "aide-au-developpement"],
    "AR": ["corruption"],
}
def serie_html(k):
    if not SERIES[k]: return ""
    liens = ", ".join(f'<a href="videos/{s}.html">{TH[s][0]}</a>' for s in SERIES[k])
    return f'\n        <p><span class="etiquette-membre">Ses vidéos</span> {liens}</p>'
fiches = []
for k, role in MEMBRES:
    nom, titre, etab = PERS[k]
    initiales = "".join(w[0] for w in nom.replace("de ", "").split())
    t = f"{titre} · {etab}"
    slug = nom.lower().replace(" ", "-").replace("é", "e")
    if os.path.exists(os.path.join(SITE, "assets/equipe", slug + ".jpg")):
        portrait = f'<img class="portrait" src="assets/equipe/{slug}.jpg" alt="Photo de {nom}" width="96" height="96">'
    else:
        portrait = f'<!-- Photo : déposer assets/equipe/{slug}.jpg (carrée, 600 px), puis relancer outils/refonte.py -->\n      <div class="portrait" aria-hidden="true">{initiales}</div>'
    fiches.append(f'''    <article class="membre">
      {portrait}
      <div>
        <h3>{nom}</h3>
        <p class="titre-membre">{t}</p>
        <p>{role}</p>
        <p><span class="etiquette-membre">Spécialités</span> {SPECIALITES[k]}</p>{serie_html(k)}
        <p class="liens">{" · ".join(f'<a href="{u}">{l}</a>' for l, u in LIENS[k])}</p>
      </div>
    </article>''')
main = f'''  <p>SOURCE ? a été fondé par cinq chercheurs, qui forment son comité directeur. Le comité tient la ligne éditoriale, choisit les sujets, relit et valide chaque script et chaque vidéo avant publication. Pendant les deux premiers mois, ce sont aussi les visages des vidéos.</p>

  <p>Depuis décembre 2026, SOURCE ? est une association loi 1901. Le détail est sur la page <a href="a-propos.html#independance">Notre mission</a>.</p>

  <div class="membres">
{chr(10).join(fiches)}
  </div>

  {num(1, "Et les autres chercheurs")}

  <p>Le collectif a vocation à s'ouvrir, et à d'autres disciplines que l'économie. Chaque vidéo est écrite par un chercheur ou une chercheuse qui connaît le sujet, et son nom est donné à l'écran, dans la description et sur ce site. Ceux qui nous ont déjà aidés sont sur la page <a href="contributeurs.html">Nos contributeurs</a>. Vous voulez proposer un sujet ? <a href="contribuer.html">Contribuez</a>.</p>'''
doc("equipe.html", "Qui sommes-nous ? · SOURCE ?", "Les cinq membres du comité directeur de SOURCE ? : Hanna Bony, Melchior Clerc, Marine de Talancé, Marin Ferry et Andrea Rouchon.",
    "à propos", "Qui sommes-nous ?", "Cinq chercheurs, un comité directeur, et une porte ouverte à tous les autres.", main, "apropos")

# ------------------------------------------------------------------ 5 bis. Nos contributeurs
# Les chercheurs et chercheuses hors comité qui ont aidé : relecture d'un script, écriture, tournage.
# Pour en ajouter un : une entrée dans CONTRIB, avec les pages des vidéos concernées.
CONTRIB = [
    dict(nom="Daniel Pérez-Parra", titre="Chercheur postdoctoral en économie",
         etab="Institut de recherche pour le développement (IRD), LEDa-DIAL (Université Paris-Dauphine) et CES (Université Paris 1 Panthéon-Sorbonne)",
         liens=[("Site", "https://dperezparra.github.io/fr/")],
         relu=["tribunaux-specialises.html", "loyer-et-violences.html"]),
    # ajoutée le 15 décembre 2026 à la demande d'Hanna : relectrice de l'épisode 2 sur l'aide au développement
    dict(nom="Lisa Chauvet", titre="Professeure des Universités", etab="Université Paris 1 Panthéon-Sorbonne", liens=[("Site", "https://sites.google.com/site/lisachauvetdial/home")],
         relu=["aide-au-developpement-est-elle-inefficace.html"]),
    # ajouté le 21 décembre 2026 à la demande d'Hanna : relecteur de la vidéo de Marine sur la pénalité de l'enfant
    dict(nom="Emmanuel Valat", titre="Maître de conférences en économie", etab="Université Gustave Eiffel, laboratoire ERUDITE", liens=[("Site", "https://sites.google.com/site/emmanuelvalat/")],
         relu=["penalite-de-l-enfant.html"]),
    # ajouté le 31 décembre 2026 : relecteur de la vidéo de Marine sur les dépenses d'éducation (nom et profil donnés par Hanna le 30 décembre)
    dict(nom="Moussa Kheddache", titre="Doctorant en économie de l'éducation", etab="Université Gustave Eiffel", liens=[("LinkedIn", "https://www.linkedin.com/in/moussa-kheddache-18a82322b/")],
         relu=["depenses-d-education.html"]),
]
VP = {v["page"]: v for v in V if v.get("page")}
def video_contrib(page):
    v = VP[page]
    if v.get("date"):
        quand = ("sortie le " if en_ligne(v) else "à paraître le ") + date_long(v["date"], jour=False)
    else:
        quand = "bientôt"
    return f'<li><a href="videos/{page}">{v["t"]}</a> <span class="gris">· {quand}</span></li>'
fiches = []
for c in CONTRIB:
    initiales = "".join(w[0] for w in c["nom"].replace("-", " ").split())[:2]
    slug = c["nom"].lower().replace(" ", "-").replace("é", "e")
    if os.path.exists(os.path.join(SITE, "assets/equipe", slug + ".jpg")):
        portrait = f'<img class="portrait" src="assets/equipe/{slug}.jpg" alt="Photo de {c["nom"]}" width="96" height="96">'
    else:
        portrait = f'<div class="portrait" aria-hidden="true">{initiales}</div>'
    fait = ""
    if c.get("relu"):
        lis = (chr(10) + "          ").join(video_contrib(x) for x in c["relu"])
        fait += f'''
        <p><span class="etiquette-membre">{c.get("role", "A relu et validé le script de")}</span></p>
        <ul class="contrib-videos">
          {lis}
        </ul>'''
    liens = " · ".join(f'<a href="{u}">{l}</a>' for l, u in c["liens"])
    liens = f'\n        <p class="liens">{liens}</p>' if liens else ""
    fiches.append(f'''    <article class="membre">
      {portrait}
      <div>
        <h3>{c["nom"]}</h3>
        <p class="titre-membre">{c["titre"]} · {c["etab"]}</p>{fait}{liens}
      </div>
    </article>''')
main = f'''  <p>SOURCE ? ne se fait pas qu'à cinq. Voici les chercheurs et chercheuses, hors du <a href="equipe.html">comité directeur</a>, qui ont prêté leur savoir à une vidéo : en relisant un script, en l'écrivant ou en venant le présenter. Chaque contribution est bénévole, et chaque nom est donné dans la description de la vidéo et sur sa page.</p>

  {num(1, "Ils ont relu nos scripts", "relecteurs")}

  <p>Avant le tournage, un spécialiste du sujet relit le script : il vérifie que les chiffres disent bien ce que dit la recherche, et que rien d'important ne manque.</p>

  <div class="membres">
{chr(10).join(fiches)}
  </div>

  {num(2, "Et vous ?")}

  <p>Chercheur ou chercheuse, vous pouvez <a href="contribuer.html">proposer un script</a> ou <a href="contribuer-relecture.html">devenir relecteur ou relectrice</a>. Tout le monde peut <a href="contribuer-sujet.html">proposer un sujet ou une question</a>.</p>'''
doc("contributeurs.html", "Nos contributeurs · SOURCE ?", "Les chercheurs et chercheuses qui ont contribué aux vidéos de SOURCE ? : relecture des scripts, écriture, tournage.",
    "à propos", "Nos contributeurs", "Les chercheurs et chercheuses qui nous aident, hors du comité directeur.", main, "apropos")

# ------------------------------------------------------------------ 6. Contribuer
ONGLETS = [("contribuer.html", "Proposer un script", "chercheurs"), ("contribuer-sujet.html", "Proposer un sujet ou une question", "tout le monde"), ("contribuer-relecture.html", "Devenir relecteur ou relectrice", "chercheurs")]
def onglets(actif):
    liens = "\n".join(f'    <a href="{h}"{" aria-current=" + chr(34) + "page" + chr(34) if h == actif else ""}><strong>{n}</strong><span>{q}</span></a>' for h, n, q in ONGLETS)
    return f'  <nav class="onglets" aria-label="Façons de contribuer">\n{liens}\n  </nav>'

def entete_form(sujet, merci):
    return f'''    <input type="hidden" name="_subject" value="{sujet}">
    <input type="hidden" name="_template" value="table">
    <input type="hidden" name="_next" value="https://source-media-france.github.io/merci.html">
    <input type="hidden" name="_autoresponse" value="{merci}">
    <input type="text" name="_honey" class="piege" tabindex="-1" autocomplete="off" aria-hidden="true">'''

STATUTS = ["Doctorant ou doctorante", "Post-doctorant ou post-doctorante", "ATER (attaché temporaire d'enseignement et de recherche)",
           "Maître ou maîtresse de conférences", "Maître ou maîtresse de conférences HDR", "Professeur ou professeure des universités",
           "Chargé ou chargée de recherche", "Directeur ou directrice de recherche", "Chercheur associé ou chercheuse associée",
           "Ingénieur ou ingénieure de recherche", "Enseignant-chercheur ou enseignante-chercheuse (autre statut)",
           "Chercheur ou chercheuse hors université (organisme public, institut, association)", "Autre"]
FORMATS = ["Format libre", "LE CHIFFRE : une statistique qui circule", "L'ÉTUDE : une étude comme point de départ", "REACT : réagir à un contenu",
           "ACTU : éclairer une actualité", "ON EST ALLÉ VOIR : remonter une piste", "3 MINUTES AVEC… : un phénomène ou sa propre recherche"]
MAX_MOTS = 350
opts = lambda xs: "\n".join(f'          <option>{x}</option>' for x in xs)
main = f'''{onglets("contribuer.html")}

  <p>Chercheurs et chercheuses, nous sommes là pour vulgariser vos idées et vos connaissances. Vous connaissez un sujet, une étude, un chiffre qui circule mal ? Proposez-nous un script.</p>

  {num(1, "Comment ça se passe")}

  <ol>
    <li><strong>Vous proposez une idée</strong>, vous rassemblez la documentation, et vous lisez <a href="a-propos.html">nos engagements</a> et <a href="methode.html">notre méthode</a>.</li>
    <li><strong>Vous écrivez un script</strong> : une question, une réponse, une source principale, une limite. Une minute de vidéo, c'est environ 150 mots.</li>
    <li><strong>Le comité directeur le relit</strong>, le valide ou non, et propose si besoin des changements sur la forme.</li>
    <li><strong>Vous validez</strong> la version retravaillée. Vous avez le dernier mot sur ce qui est vrai ; nous, sur ce qui est clair.</li>
    <li><strong>Si vous ne souhaitez pas vous filmer</strong>, le comité prend en charge la vidéo, et vous validez la version finale. Rien n'est publié sans votre accord, et vous êtes nommé et crédité.</li>
  </ol>

  <div class="principe"><p>Vous parlez en votre nom de chercheur ou de chercheuse, pas au nom de votre institution. Vous pouvez présenter vos propres travaux : dites-le simplement. Et vous n'intervenez pas sur un sujet avec lequel vous avez un conflit d'intérêts.</p></div>

  {num(2, "Proposer un script", "formulaire")}

  <form class="formulaire" action="https://formsubmit.co/{EMAIL}" method="POST">
    <input type="hidden" name="_subject" value="SOURCE ? : nouvelle proposition de script">
    <input type="hidden" name="_template" value="table">
    <input type="hidden" name="_next" value="https://source-media-france.github.io/merci.html">
    <input type="hidden" name="_autoresponse" value="Merci pour votre proposition ! Le comité de SOURCE ? la lit et vous répond à cette adresse. T'as la source ? On va la chercher.">
    <input type="text" name="_honey" class="piege" tabindex="-1" autocomplete="off" aria-hidden="true">

    <div class="deux">
      <label><span class="libelle">Prénom et nom <span class="requis">*</span></span><input type="text" name="nom" required autocomplete="name"></label>
      <label><span class="libelle">Adresse e-mail <span class="requis">*</span></span><input type="email" name="email" required autocomplete="email"></label>
    </div>
    <div class="deux">
      <label><span class="libelle">Statut <span class="requis">*</span></span>
        <select name="statut" required>
          <option value="" disabled selected>Choisir…</option>
{opts(STATUTS)}
        </select>
      </label>
      <label><span class="libelle">Affiliation <span class="requis">*</span></span><input type="text" name="affiliation" required placeholder="laboratoire, université ou organisme"></label>
    </div>
    <div class="deux">
      <label><span class="libelle">Discipline <span class="requis">*</span></span><input type="text" name="discipline" required placeholder="économie, sociologie, épidémiologie…"></label>
      <label><span class="libelle">Format souhaité</span>
        <select name="format">
{opts(FORMATS)}
        </select>
      </label>
    </div>
    <label><span class="libelle">La question de la vidéo <span class="requis">*</span></span><input type="text" name="question" required maxlength="200" placeholder="par exemple : les jeunes travaillent-ils moins que leurs parents ?"></label>
    <label><span class="libelle">Le script <span class="requis">*</span> <span class="aide">{MAX_MOTS} mots au maximum, soit un peu plus de deux minutes de vidéo</span></span>
      <textarea name="script" rows="12" required data-max-mots="{MAX_MOTS}"></textarea>
      <span class="compteur" aria-live="polite"></span>
    </label>
    <label><span class="libelle">Les sources <span class="aide">un lien ou une référence par ligne : article, rapport, base de données</span></span>
      <textarea name="sources" rows="4"></textarea>
    </label>
    <fieldset>
      <legend>Souhaitez-vous apparaître dans la vidéo ?</legend>
      <label class="choix"><input type="radio" name="tournage" value="oui"> Oui, je me filme</label>
      <label class="choix"><input type="radio" name="tournage" value="non"> Non, le comité s'en charge</label>
      <label class="choix"><input type="radio" name="tournage" value="à discuter" checked> À discuter</label>
    </fieldset>
    <label class="choix"><input type="checkbox" name="engagement" value="oui" required> J'ai lu les engagements de SOURCE ? et je n'ai pas de conflit d'intérêts, économique ou politique, avec ce sujet. <span class="requis">*</span></label>

    <button type="submit">Envoyer ma proposition</button>
    <p class="meta">Le formulaire passe par le service FormSubmit, qui transmet votre message à {EMAIL}. Vos informations ne servent qu'à vous répondre. Si le formulaire ne fonctionne pas, écrivez-nous directement à <a href="mailto:{EMAIL}">{EMAIL}</a>.</p>
  </form>

  {num(3, "Une autre idée ?")}

  <p>Vous voulez nous parler d'un sujet sans avoir encore de script, ou vous filmer pour une vidéo ? Écrivez-nous à <a href="mailto:{EMAIL}">{EMAIL}</a>.</p>'''
doc("contribuer.html", "Contribuer · SOURCE ?", "Chercheurs et chercheuses : proposez un script de vidéo à SOURCE ?. Le comité le relit, vous validez, et la vidéo est publiée avec votre nom.",
    "contribuer", "Contribuer", "Vous écrivez le script, nous en faisons une vidéo, et vous validez avant toute publication.", main, "contribuer")

# ------------------------------------------------------------------ 6 bis. Proposer un sujet (ouvert à tous)
PUBLICS = ["Étudiant ou étudiante", "Lycéen ou lycéenne", "Enseignant ou enseignante", "Chercheur ou chercheuse", "Journaliste", "Autre"]
MAX_SUJET = 200
main = f'''{onglets("contribuer-sujet.html")}

  <p>Un chiffre vous intrigue, une affirmation vous paraît bizarre, une question vous trotte dans la tête ? Proposez-la. Pas besoin d'être chercheur : les meilleures idées de vidéos viennent souvent de questions toutes simples.</p>

  <div class="principe"><p>Une bonne question est précise. « Les jeunes et le travail » n'est pas une question. « Les jeunes travaillent-ils moins que leurs parents au même âge ? » en est une.</p></div>

  {num(1, "Proposer un sujet ou poser une question", "formulaire")}

  <form class="formulaire" action="https://formsubmit.co/{EMAIL}" method="POST">
{entete_form("SOURCE ? : nouvelle question ou idée de sujet", "Merci pour votre question ! Le comité de SOURCE ? la lit. Si elle devient une vidéo, nous vous le dirons. T'as la source ? On va la chercher.")}

    <div class="deux">
      <label><span class="libelle">Prénom ou pseudo</span><input type="text" name="nom" autocomplete="given-name"></label>
      <label><span class="libelle">Adresse e-mail <span class="aide">si vous voulez une réponse</span></span><input type="email" name="email" autocomplete="email"></label>
    </div>
    <label><span class="libelle">Vous êtes</span>
      <select name="profil">
        <option value="" selected>Je préfère ne pas le dire</option>
{opts(PUBLICS)}
      </select>
    </label>
    <label><span class="libelle">Votre sujet ou votre question <span class="requis">*</span> <span class="aide">{MAX_SUJET} mots au maximum</span></span>
      <textarea name="question" rows="7" required data-max-mots="{MAX_SUJET}" placeholder="par exemple : on entend partout que… est-ce vrai ?"></textarea>
      <span class="compteur" aria-live="polite"></span>
    </label>
    <label><span class="libelle">Où l'avez-vous vu ? <span class="aide">un lien vers la vidéo, l'article ou le post, si vous l'avez</span></span>
      <input type="text" name="lien">
    </label>

    <button type="submit">Envoyer ma question</button>
    <p class="meta">Le formulaire passe par le service FormSubmit, qui transmet votre message à {EMAIL}. Vos informations ne servent qu'à vous répondre. Si le formulaire ne fonctionne pas, écrivez-nous directement à <a href="mailto:{EMAIL}">{EMAIL}</a>.</p>
  </form>'''
doc("contribuer-sujet.html", "Proposer un sujet · SOURCE ?", "Proposez un sujet ou posez une question à SOURCE ? : un chiffre qui vous intrigue, une affirmation qui vous paraît bizarre. Ouvert à tout le monde.",
    "contribuer", "Proposer un sujet", "Une question, un chiffre qui circule, une affirmation qui vous paraît bizarre : dites-le-nous.", main, "contribuer")

# ------------------------------------------------------------------ 6 ter. Devenir relecteur ou relectrice
DISPOS = ["Une relecture par mois", "Deux ou trois par mois", "Ponctuellement, quand un sujet touche ma spécialité"]
main = f'''{onglets("contribuer-relecture.html")}

  <p>Chaque script est relu avant d'être tourné. Quand un sujet sort de notre spécialité, nous cherchons un chercheur ou une chercheuse du domaine pour vérifier que ce que dit la vidéo correspond à l'état des connaissances.</p>

  {num(1, "Ce qu'on vous demande")}

  <ul>
    <li><strong>Relire un script court</strong>, de quelques centaines de mots au plus, avec ses sources.</li>
    <li><strong>Vérifier le fond</strong> : les chiffres, ce que disent les études citées, le degré de certitude des mots employés. La forme, c'est notre travail.</li>
    <li><strong>Répondre dans un délai raisonnable</strong>, convenu avec le comité pour chaque script. Vous pouvez toujours refuser un sujet.</li>
    <li><strong>Signaler tout conflit d'intérêts</strong>, économique ou politique, avec le sujet.</li>
  </ul>

  {num(2, "Proposer de relire", "formulaire")}

  <form class="formulaire" action="https://formsubmit.co/{EMAIL}" method="POST">
{entete_form("SOURCE ? : proposition de relecture", "Merci de proposer votre aide ! Le comité de SOURCE ? vous écrira quand un script touchera votre domaine. T'as la source ? On va la chercher.")}

    <div class="deux">
      <label><span class="libelle">Prénom et nom <span class="requis">*</span></span><input type="text" name="nom" required autocomplete="name"></label>
      <label><span class="libelle">Adresse e-mail <span class="requis">*</span></span><input type="email" name="email" required autocomplete="email"></label>
    </div>
    <div class="deux">
      <label><span class="libelle">Statut <span class="requis">*</span></span>
        <select name="statut" required>
          <option value="" disabled selected>Choisir…</option>
{opts(STATUTS)}
        </select>
      </label>
      <label><span class="libelle">Affiliation <span class="requis">*</span></span><input type="text" name="affiliation" required placeholder="laboratoire, université ou organisme"></label>
    </div>
    <div class="deux">
      <label><span class="libelle">Discipline <span class="requis">*</span></span><input type="text" name="discipline" required placeholder="économie, sociologie, épidémiologie…"></label>
      <label><span class="libelle">Disponibilité</span>
        <select name="disponibilite">
{opts(DISPOS)}
        </select>
      </label>
    </div>
    <label><span class="libelle">Vos domaines de spécialité <span class="requis">*</span> <span class="aide">les sujets sur lesquels vous pouvez relire</span></span>
      <textarea name="domaines" rows="4" required data-max-mots="150"></textarea>
      <span class="compteur" aria-live="polite"></span>
    </label>
    <label><span class="libelle">Une page qui présente vos travaux <span class="aide">page personnelle, page de laboratoire, Google Scholar, HAL…</span></span>
      <input type="text" name="page">
    </label>
    <label class="choix"><input type="checkbox" name="engagement" value="oui" required> J'ai lu les engagements de SOURCE ? et je signalerai tout conflit d'intérêts avec un sujet qu'on me propose de relire. <span class="requis">*</span></label>

    <button type="submit">Proposer de relire</button>
    <p class="meta">Le formulaire passe par le service FormSubmit, qui transmet votre message à {EMAIL}. Vos informations ne servent qu'à vous recontacter pour une relecture. Si le formulaire ne fonctionne pas, écrivez-nous directement à <a href="mailto:{EMAIL}">{EMAIL}</a>.</p>
  </form>'''
doc("contribuer-relecture.html", "Devenir relecteur · SOURCE ?", "Chercheurs et chercheuses : proposez de relire les scripts de SOURCE ? dans votre domaine.",
    "contribuer", "Devenir relecteur ou relectrice", "Vous connaissez un domaine ? Aidez-nous à vérifier que nos vidéos disent juste.", main, "contribuer")

# ------------------------------------------------------------------ 7. Contact
main = f'''  <div class="contacts">
    <a class="contact" href="mailto:{EMAIL}"><span class="format">e-mail</span><strong>{EMAIL}</strong><span>questions, signalements d'erreur, chercheurs intéressés</span></a>
    <a class="contact" href="{INSTA}"><span class="format">Instagram</span><strong>@source.media.france</strong><span>les vidéos et les carrousels</span></a>
    <a class="contact" href="{TIKTOK}"><span class="format">TikTok</span><strong>@source.media.france</strong><span>les vidéos</span></a>
    <a class="contact" href="{YOUTUBE}"><span class="format">YouTube</span><strong>@source.media.france</strong><span>les vidéos, en Shorts</span></a>
    <a class="contact" href="{FACEBOOK}"><span class="format">Facebook</span><strong>SOURCE ?</strong><span>les vidéos et les carrousels</span></a>
    <a class="contact" href="{LINKEDIN}"><span class="format">LinkedIn</span><strong>SOURCE ?</strong><span>les vidéos et les nouvelles du collectif</span></a>
  </div>

  <ul>
    <li>Pour <strong>signaler une erreur</strong> : écrivez-nous en indiquant la vidéo, le moment et la source qui vous fait penser qu'il y a une erreur. Voir <a href="corrections.html">les corrections</a>.</li>
    <li>Pour <strong>proposer un sujet ou poser une question</strong> : passez par <a href="contribuer-sujet.html">ce formulaire</a>, ouvert à tout le monde.</li>
    <li>Pour <strong>proposer un script</strong> ou <strong>devenir relecteur</strong>, si vous êtes chercheur ou chercheuse : voir <a href="contribuer.html">Contribuer</a>.</li>
    <li>Pour <strong>une question sur une vidéo</strong> : posez-la en commentaire. Une bonne question est souvent le sujet d'une prochaine vidéo.</li>
  </ul>'''
doc("contact.html", "Contact · SOURCE ?", "Où trouver SOURCE ? : e-mail, Instagram, TikTok, YouTube, Facebook et LinkedIn.",
    "à propos", "Contact", "Où nous trouver, et comment nous écrire.", main, "apropos")

# ------------------------------------------------------------------ 8. Merci
doc("merci.html", "Merci · SOURCE ?", "Votre proposition a bien été envoyée.", "contribuer", "Merci !",
    "Votre message est bien parti.", '''  <p>Le comité directeur le lit. Si vous avez laissé une adresse e-mail, nous vous répondrons, et un e-mail de confirmation vient de vous être envoyé.</p>

  <p><a href="videos/calendrier.html">Voir les prochaines vidéos</a> · <a href="index.html">Revenir à l'accueil</a></p>''', "contribuer")

def lecteur(t, slug):
    """Pose le lecteur sous la date de sortie, une seule fois (aussi sur les pages écrites à la main)."""
    t = re.sub(r'\n\n  <!-- lecteur -->.*?<!-- /lecteur -->', '', t, flags=re.S)
    if slug not in YT: return t
    titre = re.search(r'<h1>(.*?)</h1>', t, re.S).group(1)
    bloc = f'''

  <!-- lecteur -->
  <div class="lecteur">
    <a href="https://www.youtube.com/shorts/{YT[slug]}" data-youtube="{YT[slug]}" data-titre="{titre}"><img src="../assets/videos/{slug}.jpg" alt="" width="600" height="1067"><span class="lire">Voir la vidéo</span></a>
  </div>
  <p class="meta lecteur-note">La vidéo est hébergée par YouTube, qui ne se charge que si vous cliquez.</p>
  <!-- /lecteur -->'''
    t, n = re.subn(r'<p><span class="statut">.*?</span></p>', lambda m: m.group(0) + bloc, t, count=1, flags=re.S)
    assert n == 1, slug
    return t

# ------------------------------------------------------------------ 9. Menu et pied de page des autres pages
NEW = {"videos/calendrier.html", "videos/index.html", "a-propos.html", "equipe.html", "contributeurs.html", "contribuer.html", "contribuer-sujet.html", "contribuer-relecture.html", "contact.html", "merci.html"} | {f"videos/{k}.html" for k, *_ in THEMES}
for f in sorted(glob.glob("*.html") + glob.glob("videos/*.html")):
    if f in NEW: continue
    t = open(f, encoding="utf-8").read()
    p = "../" if f.startswith("videos/") else ""
    cur = "videos" if f.startswith("videos/") else {"notions.html": "notions", "methode.html": "methode"}.get(f, "")
    t = re.sub(r'<nav class="nav" aria-label="Navigation">.*?</nav>', lambda m: nav(p, cur), t, count=1, flags=re.S)
    t = re.sub(r'<footer class="pied">.*?</footer>', lambda m: footer(p), t, count=1, flags=re.S)
    if f.startswith("videos/"): t = lecteur(t, os.path.basename(f)[:-5])
    open(f, "w", encoding="utf-8").write(t)
    print("menu", f)

# ------------------------------------------------------------------ 10. Accueil : le lancement
f = "index.html"; t = open(f, encoding="utf-8").read()
a = t.index('<h2><span class="num">2</span>'); b = t.index('<h2><span class="num">3</span>')
dernieres = sorted([v for v in V if v.get("date") and en_ligne(v)], key=lambda v: v["date"], reverse=True)[:4]
suivante = sorted([v for v in V if v.get("date") and not en_ligne(v)], key=lambda v: v["date"])[:1]
prochaine = "" if not suivante else f'''  <p><strong>Prochaine sortie, {date_long(suivante[0]["date"])} :</strong> <a href="videos/{suivante[0]["page"]}">{suivante[0]["t"]}</a></p>\n\n''' if suivante[0].get("page") else f'''  <p><strong>Prochaine sortie, {date_long(suivante[0]["date"])} :</strong> {suivante[0]["t"]}</p>\n\n'''
t = t[:a] + f'''<h2><span class="num">2</span>Les dernières vidéos</h2>

  <p>Lancement le mardi 1<sup>er</sup> décembre 2026, puis de nouvelles vidéos chaque semaine.</p>

{cartes(dernieres, prefix="videos/", montrer_theme=True)}

{prochaine}  <p><a href="videos/calendrier.html">Le calendrier des sorties</a> · <a href="videos/index.html">toutes les séries</a></p>

  ''' + t[b:]
t = t.replace('<p><a href="a-propos.html">Qui nous sommes, nos engagements, et comment contribuer</a></p>',
              '<p><a href="equipe.html">Qui sommes-nous ?</a> · <a href="a-propos.html">notre mission</a> · <a href="contribuer.html">contribuer</a></p>')
open(f, "w", encoding="utf-8").write(t); print("ok index.html")

# Liens vers les pages des chercheurs, sur toutes les pages
import liens_chercheurs; liens_chercheurs.appliquer()
