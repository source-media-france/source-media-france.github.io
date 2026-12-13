# Génère les pages des vidéos du lancement (semaines 1 et 2). Lancer depuis le dossier site/ :
#   python3 -I chemin/pages.py
import os, sys, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from svg import *
from liens import L, F   # liens et chiffres vérifiés, remplis à part
from legendes import LEG  # textes publiés sous les vidéos

SITE = os.getcwd()
EXPL = {
 "presentation-du-media.html": "Des chercheurs vont chercher la source de ce qu'on entend partout : un chiffre ou une actu, ce que la recherche en dit, et une minute pour le raconter, la source à l'écran.",
 "immigre-ou-etranger.html": "La différence entre immigré et étranger, selon l'Insee : on reste immigré toute sa vie, on cesse d'être étranger en devenant français.",
 "dette-publique-c-est-quoi.html": "Qui emprunte quand on parle de dette publique, et comment un déficit se transforme en dette.",
 "dette-publique-pourquoi-elle-augmente.html": "La différence entre le déficit et la dette, et pourquoi la dette monte tant que le déficit dépasse ce qui est remboursé.",
 "taille-des-classes.html": "Ce qu'ont montré le Tennessee et les CP dédoublés en France : ça aide les plus jeunes, surtout les plus défavorisés. Au lycée, personne n'a fait le test.",
 "moyenne-mediane.html": "Pourquoi le salaire moyen n'est pas le salaire du milieu, avec les chiffres 2025 de l'Insee : la moyenne et la médiane.",
 "violences-conjugales-285000.html": "Ce que compte le chiffre des violences conjugales enregistrées : ce que la police voit, pas tout ce qui se passe.",
 "tribunaux-specialises.html": "En Espagne, les tribunaux spécialisés ont fait monter les plaintes et accéléré les jugements, sans mieux protéger des violences les plus graves.",
 "loyer-et-violences.html": "Ce qu'une étude sur San Francisco a trouvé : quand le loyer pèse moins, il y a moins de tensions d'argent dans le couple, et moins de violences.",
 "migrant-ou-refugie.html": "Pourquoi « migrant » est un mot large et « réfugié » un statut précis, défini par la Convention de Genève de 1951.",
 "un-million-un-milliard.html": "Entre un million et un milliard, tout est multiplié par mille : de la France à la Lune, puis les 54 milliards du budget 2027 ramenés à chaque habitant.",
 "peut-on-mesurer-la-corruption.html": "On ne mesure jamais la corruption en entier, mais on en mesure des traces : des avis, des pots-de-vin déclarés, de l'argent qui n'arrive pas, des routes qui coûtent moins que prévu.",
 "ce-graphique-dit-il-la-verite.html": "Avant de croire un graphique, deux questions : d'où part l'échelle, et quelle durée il montre. Avec le chômage, sur un an puis sur dix ans.",
}
GRIS_C = ' class="gris"'
MONO_C = ' class="mono"'
TITRE_IMMIG = "Insee, 2026, L'essentiel sur les immigrés et les étrangers"
base = open(os.path.join(SITE, "videos/presentation-du-media.html"), encoding="utf-8").read()
HEAD = base[:base.index('<section class="titre">')]
FOOT = base[base.index('<footer class="pied">'):]

HB = '<span class="cartouche">Hanna Bony · Doctorante en économie · Université Gustave Eiffel</span>'
MT = '<span class="cartouche">Marine de Talancé · Enseignante-chercheuse en économie · Université Gustave Eiffel</span>'
MF = '<span class="cartouche">Marin Ferry · Enseignant-chercheur en économie · Université Gustave Eiffel</span>'

def a(cle, texte=None):
    url = L[cle]
    if not url:
        return f'{texte or ""} <span class="meta">[lien à compléter]</span>'.strip()
    lib = texte or url.replace("https://", "").replace("http://", "").rstrip("/")
    return f'<a href="{url}">{lib}</a>'

def verif(cle):
    """Statut d'un chiffre : texte libre stocké dans F[cle]['statut']."""
    st = F[cle]["statut"]
    if st.startswith("à vérifier"):
        return '<span class="crochet">à vérifier</span>' + st[len("à vérifier"):]
    return st

def page(fname, titre, desc, sur, accroche, statut, fiche, explication, montre, sources, donnees, relecture):
    sections = []
    if fname in LEG:
        fiche = [r for r in fiche if r[0] != "Légende publiée"]
        fiche.append(("Texte publié avec la vidéo", '<span class="gris">' + "<br>".join(esc(l) for l in LEG[fname]) + '</span>'))
    sections.append(("En une phrase", '<table class="fiche">\n' + "\n".join(f'    <tr><th>{k}</th><td>{v}</td></tr>' for k, v in fiche) + '\n  </table>'))
    sections.append(("L'explication, en images", explication))
    t_m, oui, non, lab_oui, lab_non = montre
    sections.append((t_m, f'''<div class="montre">
    <div class="oui">
      <span class="etiquette">{lab_oui}</span>
      <ul>
{chr(10).join("        <li>"+x+"</li>" for x in oui)}
      </ul>
    </div>
    <div class="non">
      <span class="etiquette">{lab_non}</span>
      <ul>
{chr(10).join("        <li>"+x+"</li>" for x in non)}
      </ul>
    </div>
  </div>'''))
    sections.append(("Les sources", sources))
    if donnees:
        sections.append(("Les données et les calculs", donnees))
    rel = '<div class="table-scroll"><table>\n    <tr><th>Étape</th><th>Qui</th><th>Statut</th></tr>\n' + "\n".join(
        "    <tr><td>" + e + "</td><td" + (GRIS_C if q.startswith("à ") else "") + ">" + q + "</td><td" + (GRIS_C if s != "fait" else "") + ">" + s + "</td></tr>" for e, q, s in relecture) + '\n  </table></div>'
    sections.append(("Corrections", '<p>Aucune correction pour l\'instant. Une erreur ? <a href="../corrections.html">Signalez-la</a>.</p>'))
    body = "\n\n".join(f'  <h2><span class="num">{i}</span>{h}</h2>\n\n  {c}' for i, (h, c) in enumerate(sections, 1))
    head = re.sub(r'<title>.*?</title>', f'<title>{titre} · SOURCE ?</title>', HEAD)
    head = re.sub(r'<meta name="description" content=".*?">', f'<meta name="description" content="{desc}">', head)
    html = f'''{head}<section class="titre"><div class="wrap">
  <p class="sur">{sur}</p>
  <h1>{titre}</h1>
  <p class="explique">{EXPL.get(fname, accroche)}</p>
</div></section>

<main id="contenu" class="contenu"><div class="wrap">

  <p><span class="statut">{statut}</span></p>

{body}

</div></main>

{FOOT}'''
    open(os.path.join(SITE, "videos", fname), "w", encoding="utf-8").write(html)
    print("ok", fname)

REL_HANNA = [("Écriture du script", "Hanna Bony", "fait"), ("Relecture par le comité", "à compléter", "en cours"),
             ("Validation technique (sous-titres, habillage, sources à l'écran)", "à compléter", "en cours"),
             ("Accord de la chercheuse sur la version montée", "Hanna Bony", "en cours")]
def rel_auteur(nom, chercheur="du chercheur"):
    return [("Écriture du script", nom, "fait"), ("Relecture par le comité", "à compléter", "en cours"),
            ("Validation technique (sous-titres, habillage, sources à l'écran)", "à compléter", "en cours"),
            (f"Accord {chercheur} sur la version montée", nom, "en cours")]

def liste_sources(items):
    return "<ol>\n" + "\n".join(f"    <li>{x}</li>" for x in items) + "\n  </ol>"

def tableau(lignes, entetes=("Chiffre", "Valeur", "Source et statut")):
    s = '<div class="table-scroll"><table>\n    <tr>' + "".join(f"<th>{h}</th>" for h in entetes) + "</tr>\n"
    for l in lignes:
        s += "    <tr>" + "".join("<td" + (MONO_C if i == 1 else "") + ">" + c + "</td>" for i, c in enumerate(l)) + "</tr>\n"
    return s + "  </table></div>"

# =====================================================================================
# 1. Présentation du média
etapes = svg("p1", "Trois étapes : un chiffre ou une actu, on lit la recherche, une vidéo d'une minute avec la source à l'écran.", 640, 150,
    boite(10, 40, 180, 70, [("Un chiffre", True), ("ou une actu", False)], "noir") +
    fleche(194, 75, 226, 75) +
    boite(230, 40, 180, 70, [("La recherche", True), ("on la lit", False)], "noir") +
    fleche(414, 75, 446, 75) +
    boite(450, 40, 180, 70, [("Une minute", True), ("la source à l'écran", False)], "jaune") +
    texte(320, 140, "le chemin de chaque vidéo", 13, cls="gris"))

page("presentation-du-media.html", "Présentation du média",
     "Qu'est-ce que SOURCE ? Des chercheurs qui vont chercher la source de ce qu'on entend partout : un chiffre ou une actu, ce que la recherche en dit, une minute pour le raconter, la source à l'écran.",
     "Le média · sortie le mardi 1<sup>er</sup> décembre",
     "« Les immigrés coûtent des milliards à l'État. » « La dette est insoutenable. » « Le chômage explose. » Ces phrases-là, tu les as déjà entendues. Mais qui est allé les vérifier ?",
     "sortie le mardi 1<sup>er</sup> décembre 2026, 17 h",
     [("La question", "Qu'est-ce que SOURCE ?, et comment ça marche ?"),
      ("La réponse", "Des chercheurs qui vont chercher la source de ce qu'on entend partout : un chiffre ou une actu, ce que la recherche en dit, et une minute pour le raconter, la source à l'écran."),
      ("Résumé", "La vidéo s'ouvre sur trois phrases qu'on entend partout : « les immigrés coûtent des milliards à l'État », « la dette est insoutenable », « le chômage explose ». Qui est allé les vérifier ? Hanna se présente : doctorante en économie, elle travaille, avec d'autres chercheurs, toute l'année sur ces questions, mais dans les médias, ils n'ont pas forcément d'espace ni assez de temps pour les expliquer. D'où SOURCE ? : on prend un chiffre ou une actualité, on regarde ce que la recherche en dit, et on l'explique en moins d'une minute, avec toutes les sources à l'écran. Sur ce site, on retrouve les calculs, les données et les sources. Le collectif est indépendant et bénévole : pas de parti, pas de financement, et il ne dit pas quoi penser. Elle termine en invitant chacun à proposer en commentaire un chiffre ou une actu qui l'intrigue : plus d'une vidéo par semaine à partir de maintenant."),
      ("Avec", HB),
      ("La limite", "La vidéo ne répond à aucune des trois phrases : elle montre la démarche. Chacune a sa propre vidéo, ou sa série."),
      ("Thème", '<a href="le-media.html">Le média</a>'),
      ("Pour aller plus loin", '<a href="../methode.html">Notre méthode</a> · <a href="../a-propos.html">Notre mission</a> · <a href="../equipe.html">Qui sommes-nous ?</a>')],
     f'''<p class="chapeau">Des phrases circulent, répétées jusqu'à sembler vraies, sans que personne ne dise d'où elles viennent. SOURCE ? part de ces phrases et va chercher ce que la recherche en dit.</p>

  <p>Les trois phrases de l'ouverture ont été choisies parce qu'on les entend partout, et parce que chacune a sa vidéo prévue. Aucune n'est attribuée à quelqu'un : on répond à la phrase, pas à la personne qui l'a dite.</p>

  <div class="table-scroll"><table>
    <tr><th>La phrase</th><th>Ce qu'on va chercher</th><th>La vidéo qui y répond</th></tr>
    <tr><td><em>« Les immigrés coûtent des milliards à l'État. »</em></td><td>D'abord, de qui on parle : immigré, étranger, migrant, réfugié ne sont pas les mêmes personnes.</td><td><a href="immigration.html">la série Immigration</a>, de Marine de Talancé</td></tr>
    <tr><td><em>« La dette est insoutenable. »</em></td><td>D'abord, ce qu'est la dette publique, et pourquoi elle augmente.</td><td><a href="dette-publique.html">la série Dette publique</a>, de Marin Ferry</td></tr>
    <tr><td><em>« Le chômage explose. »</em></td><td>D'où part l'échelle du graphique, et sur quelle durée on regarde.</td><td><a href="ce-graphique-dit-il-la-verite.html">Ce graphique dit-il la vérité ?</a></td></tr>
  </table></div>

  <figure class="figure">
    {etapes}
    <figcaption>Le chemin de chaque vidéo : un chiffre ou une actu, ce que la recherche en dit, et une minute pour le raconter, la source à l'écran.</figcaption>
  </figure>

  <p>Au bout du chemin, il n'y a pas de tampon « vrai » ou « faux ». Selon la question posée, la réponse change. Les vidéos se terminent donc par l'une de ces quatre réponses.</p>

  <div class="tuiles">
    <div class="tuile"><p class="quoi">Confirmé</p><p>La recherche va dans le sens de la phrase.</p></div>
    <div class="tuile"><p class="quoi">Démonté</p><p>La recherche dit autre chose, et on montre quoi.</p></div>
    <div class="tuile"><p class="quoi">Plus compliqué</p><p>C'est vrai dans un cas, pas dans un autre.</p></div>
    <div class="tuile jaune"><p class="quoi">On ne sait pas</p><p>Il n'y a pas encore de résultat solide. C'est une réponse valable.</p></div>
  </div>

  <p>Le collectif est <strong>indépendant et bénévole</strong> : il n'a ni financement, ni partenaire, ni parti. Les membres du comité directeur sont présentés sur la page <a href="../equipe.html">Qui sommes-nous ?</a>.</p>''',
     ("Ce que SOURCE ? fait, ce qu'il ne fait pas",
      ["Partir d'un chiffre ou d'une actualité qui circule.", "Aller lire la source d'origine et ce que la recherche en dit.", "Mettre la source à l'écran, et sur ce site, pour que chacun puisse vérifier."],
      ["Dire quoi penser, ou pour qui voter.", "Distribuer des « vrai » ou des « faux ».", "Répondre à une personne : on répond à la phrase, pas à celui ou celle qui l'a dite."],
      "On fait", "On ne fait pas"),
     '<p>Cette vidéo ne cite aucun chiffre : elle présente la démarche. Les sources de chaque sujet sont sur la page de la vidéo qui y répond. Les règles que le collectif s\'est données sont sur les pages <a href="../methode.html">Méthode</a> et <a href="../a-propos.html">Notre mission</a>.</p>',
     None,
     REL_HANNA)

# =====================================================================================
# 2. Immigré ou étranger (Marine)
fi = F["immig"]
venn = svg("i1", f"Deux cercles qui se chevauchent : les immigrés ({fi['immigres_txt']}) et les étrangers ({fi['etrangers_txt']}). Une partie des immigrés sont devenus français ; une partie des étrangers sont nés en France.", 640, 370,
    texte(185, 22, "IMMIGRÉS", 15, gras=True) + texte(185, 40, fi["immigres_txt"], 13, cls="gris") +
    texte(455, 22, "ÉTRANGERS", 15, gras=True) + texte(455, 40, fi["etrangers_txt"], 13, cls="gris") +
    '<g transform="translate(0,35)">' +
    f'<circle cx="245" cy="160" r="135" fill="{ENCRE}" fill-opacity="0.08" stroke="{ENCRE}" stroke-width="2.5"/>'
    f'<circle cx="395" cy="160" r="135" fill="{JAUNE}" fill-opacity="0.45" stroke="{ENCRE}" stroke-width="2.5"/>' +
    texte(170, 150, "immigrés", 14, gras=True) + texte(170, 168, "devenus français", 14, gras=True) +
    texte(170, 192, fi["immig_francais_txt"], 13, cls="gris") + texte(170, 230, "comme Fatou", 13, cls="gris") +
    texte(320, 158, "immigrés", 13, gras=True) + texte(320, 175, "étrangers", 13, gras=True) +
    texte(472, 150, "étrangers", 14, gras=True) + texte(472, 168, "nés en France", 14, gras=True) +
    texte(472, 192, fi["etr_nes_france_txt"], 13, cls="gris") + texte(472, 230, "comme Yanis", 13, cls="gris") +
    '</g>' + texte(320, 362, f"France, {fi['annee']}", 13, cls="gris"))

page("immigre-ou-etranger.html", "Immigré ou étranger : est-ce la même chose ?",
     "Immigré et étranger, ce n'est pas la même chose : un immigré est né étranger à l'étranger, un étranger n'a pas la nationalité française aujourd'hui. Résumé, explication en images et sources de la vidéo de Marine de Talancé.",
     "Immigration · épisode 1 · sortie le mardi 1<sup>er</sup> décembre",
     "Un immigré sur trois est français. Oui, français. Comment c'est possible ?",
     "sortie le mardi 1<sup>er</sup> décembre 2026 · carrousel le mercredi 2 décembre",
     [("La question", "Immigré et étranger, est-ce la même chose ?"),
      ("La réponse", "Non. Un immigré est né étranger, à l'étranger, et le reste toute sa vie. Un étranger est quelqu'un qui n'a pas la nationalité française aujourd'hui. On peut donc être immigré et français, ou étranger sans être immigré."),
      ("Résumé", f"En France, c'est l'Insee, l'institut national de la statistique, qui compte, et il compte avec des critères précis. Fatou est née au Sénégal de parents sénégalais et vient vivre à Lyon : elle est immigrée. Dix ans plus tard, elle devient française : elle cesse d'être étrangère, mais elle reste immigrée, car immigré, c'est pour la vie. Yanis, cinq ans, est né en France de parents marocains : il est étranger, mais pas immigré, puisqu'il est né en France. Au total, environ un immigré sur trois est français, comme Fatou, et {fi['etr_nes_france_phrase']} d'étrangers sont nés en France, comme Yanis. Selon le mot qu'on choisit, les chiffres et les personnes ne sont pas les mêmes."),
      ("Avec", MT),
      ("Source principale", f'<span class="crochet long">{a("insee_immig", TITRE_IMMIG)}</span>'),
      ("La limite", "Les chiffres viennent du recensement : ils comptent les personnes qui vivent en France depuis au moins un an, ou qui comptent y rester au moins un an."),
      ("Thème", '<a href="immigration.html">Immigration</a> · épisode 1'),
      ("Légende publiée", '<span class="gris">Immigré, étranger : est-ce la même chose ? Non : un immigré est né étranger à l\'étranger, un étranger n\'a pas la nationalité française aujourd\'hui. Avec Marine de Talancé, enseignante-chercheuse en économie à l\'Université Gustave Eiffel. Les prises de position n\'engagent que leur auteur.</span>')],
     f'''<p class="chapeau">Dans le débat public, « immigré » et « étranger » sont souvent employés l'un pour l'autre. Pour l'Insee, ce sont deux populations différentes, qui se recouvrent en partie seulement.</p>

  <p>Pour être <strong>immigré</strong>, il faut deux choses : être né à l'étranger, et être né sans la nationalité française. C'est une question de naissance, donc ça ne change jamais. Pour être <strong>étranger</strong>, il suffit de ne pas avoir la nationalité française aujourd'hui. C'est une question de nationalité, donc ça peut changer.</p>

  <div class="table-scroll"><table>
    <tr><th></th><th>Née à l'étranger</th><th>Née étrangère</th><th>Française aujourd'hui</th><th>Immigrée ?</th><th>Étrangère ?</th></tr>
    <tr><td><strong>Fatou</strong>, à son arrivée à Lyon</td><td>oui</td><td>oui</td><td>non</td><td><strong>oui</strong></td><td><strong>oui</strong></td></tr>
    <tr><td><strong>Fatou</strong>, dix ans après, naturalisée</td><td>oui</td><td>oui</td><td>oui</td><td><span class="surligne"><strong>oui</strong></span></td><td>non</td></tr>
    <tr><td><strong>Yanis</strong>, cinq ans, né en France de parents marocains</td><td>non</td><td>oui</td><td>non</td><td>non</td><td><strong>oui</strong></td></tr>
  </table></div>

  <p>D'où deux groupes qui se chevauchent. Au milieu, les immigrés qui sont encore étrangers. À gauche, les immigrés devenus français. À droite, les étrangers nés en France.</p>

  <figure class="figure">
    {venn}
    <figcaption>Immigrés et étrangers : deux groupes qui ne se confondent pas. Environ un immigré sur trois est français ; {fi['etr_nes_france_phrase']} d'étrangers sont nés en France.<span class="src">[Insee, 2026 · L'essentiel sur les immigrés et les étrangers]</span></figcaption>
  </figure>

  <p>Quand un chiffre sur l'immigration circule, la première question à poser est donc : de qui parle-t-on, des immigrés ou des étrangers ? Les deux chiffres sont justes, mais ils ne comptent pas les mêmes personnes.</p>''',
     ("Ce qu'elle montre, ce qu'elle ne montre pas",
      ["Que « immigré » et « étranger » sont deux catégories différentes, définies par l'Insee.", "Qu'on reste immigré toute sa vie, alors qu'on cesse d'être étranger en devenant français.", "Qu'un même débat peut citer deux chiffres justes qui ne comptent pas les mêmes personnes."],
      ["Combien de personnes arrivent en France chaque année : c'est une autre question, et un autre chiffre.", "Ce que coûte ou rapporte l'immigration.", "La différence entre migrant et réfugié : c'est l'épisode suivant."],
      "Elle montre", "Elle ne montre pas"),
     liste_sources([
       f'<strong>Insee</strong>, « L\'essentiel sur les immigrés et les étrangers », 2026. Les définitions, et les chiffres du recensement. Accès libre. {a("insee_immig")}',
       f'<strong>Insee</strong>, « S\'y retrouver dans les chiffres de l\'immigration », blog de l\'Insee. Pourquoi plusieurs chiffres circulent. Accès libre. {a("insee_blog_immig")}',
     ]),
     f'''<h3>Les bases de données utilisées</h3>

  <ul>
    <li><strong>Le recensement de la population</strong> (Insee) : il compte les personnes qui résident en France depuis au moins un an, ou qui comptent y rester au moins un an, y compris les personnes en situation irrégulière. {a("insee_immig", "Tableaux et infographie de l'Insee")}.</li>
  </ul>

  {tableau([
       ["Immigrés vivant en France", fi["immigres_txt"], verif("immig_immigres")],
       ["Étrangers vivant en France", fi["etrangers_txt"], verif("immig_etrangers")],
       ["Part des immigrés qui ont la nationalité française", fi["immig_francais_txt"], verif("immig_francais")],
       ["Étrangers nés en France", fi["etr_nes_france_txt"], verif("immig_nes_france")],
     ])}''',
     rel_auteur("Marine de Talancé", "de la chercheuse"))

# =====================================================================================
# 3. Dette publique, c'est quoi ? (Marin)
apu = svg("d1", "Les administrations publiques regroupent trois ensembles : les administrations centrales, les administrations locales et les administrations de sécurité sociale. La Banque de France et les entreprises publiques comme EDF n'en font pas partie.", 640, 270,
    boite(170, 10, 300, 50, [("Les administrations publiques", True)], "jaune") +
    fleche(250, 62, 110, 106) + fleche(320, 62, 320, 106) + fleche(390, 62, 530, 106) +
    boite(10, 110, 200, 90, [("Centrales", True), ("éducation, sécurité,", False), ("justice", False)], "noir") +
    boite(220, 110, 200, 90, [("Locales", True), ("mairies, petites routes,", False), ("déchets", False)], "noir") +
    boite(430, 110, 200, 90, [("Sécurité sociale", True), ("sécu, hôpitaux,", False), ("chômage", False)], "noir") +
    texte(320, 240, "n'en font pas partie : la Banque de France, les entreprises publiques comme EDF", 13, cls="gris"))

balance = svg("d2", "Les recettes publiques sont plus petites que les dépenses publiques. L'écart, le déficit, est comblé par un emprunt : c'est la dette.", 640, 300,
    f'<line x1="40" y1="250" x2="420" y2="250" stroke="{ENCRE}" stroke-width="1.5"/>'
    f'<rect x="70" y="110" width="120" height="140" fill="{ENCRE}"/>' + texte(130, 275, "Recettes", 15, gras=True) + texte(130, 293, "impôts, TVA, cotisations", 12, cls="gris") +
    f'<rect x="250" y="40" width="120" height="210" fill="{ENCRE}"/>' + texte(310, 275, "Dépenses", 15, gras=True) + texte(310, 293, "profs, hôpitaux, routes…", 12, cls="gris") +
    f'<rect x="70" y="40" width="120" height="70" fill="{JAUNE}" stroke="{ENCRE}" stroke-width="1.5" stroke-dasharray="6 4"/>' +
    texte(130, 72, "déficit", 15, gras=True) + texte(130, 90, "ce qui manque", 12) +
    fleche(196, 75, 450, 75) +
    boite(455, 45, 175, 60, [("Emprunt", True), ("= dette publique", False)], "jaune") +
    texte(540, 135, "auprès des banques", 13, cls="gris") + texte(540, 152, "ou sur les marchés", 13, cls="gris") + texte(540, 169, "financiers", 13, cls="gris") +
    texte(540, 205, "remboursé plus tard", 13, cls="gris"))

page("dette-publique-c-est-quoi.html", "La dette publique, c'est quoi ?",
     "La dette publique, c'est l'argent que les administrations publiques empruntent quand leurs recettes ne couvrent pas leurs dépenses. Résumé, explication en images et sources de la vidéo de Marin Ferry.",
     "Dette publique · épisode 1 · sortie le mardi 1<sup>er</sup> décembre",
     "Depuis plusieurs mois, on entend beaucoup parler de la dette publique française. Mais savez-vous vraiment ce que c'est ?",
     "sortie le mardi 1<sup>er</sup> décembre 2026 · carrousel le jeudi 3 décembre",
     [("La question", "La dette publique, c'est quoi ?"),
      ("La réponse", "L'argent que les administrations publiques empruntent quand leurs recettes ne couvrent pas leurs dépenses."),
      ("Résumé", "Une dette, c'est une somme d'argent empruntée, comme quand une personne ou une entreprise emprunte à sa banque. Pour la dette publique, ceux qui empruntent sont les administrations publiques : l'État et ses administrations centrales, les collectivités locales, et la sécurité sociale. La Banque de France et les entreprises publiques comme EDF n'en font pas partie. Ces administrations financent les services publics avec les impôts et les cotisations qu'elles collectent. Quand ces recettes ne suffisent pas à couvrir les dépenses, il manque de l'argent : c'est le déficit. Pour le combler, elles empruntent, auprès des banques ou sur les marchés financiers. Cet emprunt, qu'il faudra rembourser plus tard, c'est la dette publique."),
      ("Avec", MF),
      ("Source principale", f'<span class="crochet long">{a("insee_dette_def", "Insee, définition de la dette publique")}</span>'),
      ("La limite", "La vidéo explique ce qu'est la dette et d'où elle vient, pas s'il faut s'en inquiéter. C'est une autre question, pour un prochain épisode."),
      ("Thème", '<a href="dette-publique.html">Dette publique</a> · épisode 1 · suite : <a href="dette-publique-pourquoi-elle-augmente.html">pourquoi la dette augmente</a>'),
      ("Légende publiée", '<span class="gris">La dette publique, c\'est quoi ? L\'argent que les administrations publiques empruntent quand leurs recettes ne couvrent pas leurs dépenses. Avec Marin Ferry, enseignant-chercheur en économie à l\'Université Gustave Eiffel. Les prises de position n\'engagent que leur auteur.</span>')],
     f'''<p class="chapeau">On parle de « la dette de la France » comme d'un seul bloc. En réalité, ceux qui empruntent sont un ensemble précis d'administrations, et la dette naît d'un mécanisme simple : dépenser plus qu'on ne reçoit.</p>

  <p>Premier point : qui emprunte ? Les statisticiens parlent des <strong>administrations publiques</strong>. Elles regroupent trois ensembles.</p>

  <figure class="figure">
    {apu}
    <figcaption>Les trois ensembles qui forment les administrations publiques, et ce qui n'en fait pas partie.<span class="src">[définition de l'Insee · schéma]</span></figcaption>
  </figure>

  <p>Deuxième point : pourquoi emprunter ? Ces administrations paient les services publics, du salaire des professeurs au matériel des hôpitaux, avec les impôts et les cotisations qu'elles collectent. Quand les dépenses dépassent les recettes, il manque de l'argent : c'est le <strong>déficit</strong>. Pour le combler, elles empruntent.</p>

  <figure class="figure">
    {balance}
    <figcaption>Le mécanisme : quand les recettes ne couvrent pas les dépenses, l'écart est emprunté. Cet emprunt, c'est la dette publique.<span class="src">[schéma, sans échelle]</span></figcaption>
  </figure>

  <p>Le déficit, c'est ce qui manque sur une année. La dette, c'est ce qui a été emprunté et pas encore remboursé. Pourquoi la dette française grossit d'année en année, c'est l'objet de <a href="dette-publique-pourquoi-elle-augmente.html">l'épisode suivant</a>.</p>''',
     ("Ce qu'elle montre, ce qu'elle ne montre pas",
      ["Qui emprunte quand on parle de dette publique : les administrations centrales, locales et de sécurité sociale.", "D'où vient la dette : un déficit, comblé par un emprunt.", "La différence entre l'argent qui manque sur une année (le déficit) et ce qui reste à rembourser (la dette)."],
      ["Combien vaut la dette française aujourd'hui.", "S'il faut s'inquiéter de la dette : tout dépend de sa taille par rapport à l'économie.", "À qui la France doit de l'argent."],
      "Elle montre", "Elle ne montre pas"),
     liste_sources([
       f'<strong>Insee</strong>, définition de la dette publique au sens de Maastricht. {a("insee_dette_def")}',
       f'<strong>Insee</strong>, définition des administrations publiques. {a("insee_apu_def")}',
       '<span class="gris">Le script de la vidéo ne cite pas encore de source : ces deux définitions sont à confirmer par Marin Ferry.</span>',
     ]),
     None,
     rel_auteur("Marin Ferry"))

# =====================================================================================
# 4. Pourquoi la dette augmente (Marin)
baignoire = svg("d3", "Une baignoire : le robinet du déficit la remplit, la bonde du remboursement la vide. Tant que le robinet coule plus fort que la bonde, le niveau, le stock de dette, monte.", 640, 330,
    '<g transform="translate(-40,0)">' +
    # robinet
    f'<rect x="120" y="40" width="130" height="22" fill="{ENCRE}"/><rect x="228" y="62" width="22" height="30" fill="{ENCRE}"/>'
    f'<rect x="232" y="92" width="14" height="120" fill="{JAUNE}"/>' +
    texte(185, 30, "le robinet : le déficit", 14, gras=True) + texte(185, 112, "chaque année,", 13, cls="gris", anchor="end") + texte(185, 128, "une nouvelle dette", 13, cls="gris", anchor="end") +
    # baignoire
    f'<path d="M180,150 L180,270 Q180,290 200,290 L480,290 Q500,290 500,270 L500,150" fill="none" stroke="{ENCRE}" stroke-width="5"/>'
    f'<rect x="183" y="200" width="314" height="87" fill="{JAUNE}" fill-opacity="0.55"/>'
    f'<line x1="183" y1="200" x2="497" y2="200" stroke="{ENCRE}" stroke-width="2"/>' +
    texte(340, 240, "le stock de dette", 16, gras=True) + texte(340, 260, "tout ce qui reste à rembourser", 13) +
    # bonde
    f'<rect x="420" y="290" width="16" height="22" fill="{ENCRE}"/>' + fleche(428, 312, 428, 328, 2) +
    texte(450, 318, "la bonde : le remboursement", 14, gras=True, anchor="start") + '</g>' +
    texte(475, 205, "le niveau monte", 13, cls="gris", anchor="start") + texte(475, 221, "si le robinet coule", 13, cls="gris", anchor="start") + texte(475, 237, "plus fort que la bonde", 13, cls="gris", anchor="start"))


DETTE = {2004: 1134.3, 2005: 1201.5, 2006: 1207.3, 2007: 1268.9, 2008: 1389.4, 2009: 1627.2, 2010: 1722.2, 2011: 1830.1, 2012: 1915.8, 2013: 2005.0, 2014: 2071.1, 2015: 2134.9, 2016: 2190.5, 2017: 2263.3, 2018: 2320.7, 2019: 2387.4, 2020: 2663.9, 2021: 2828.8, 2022: 2955.6, 2023: 3103.2, 2024: 3306.1, 2025: 3460.1}
DEFICIT = {2004: 60.3, 2005: 61.8, 2006: 49.1, 2007: 57.9, 2008: 69.7, 2009: 142.8, 2010: 142.8, 2011: 109.4, 2012: 108.0, 2013: 104.7, 2014: 98.5, 2015: 85.7, 2016: 84.0, 2017: 77.1, 2018: 54.6, 2019: 58.2, 2020: 207.1, 2021: 165.1, 2022: 125.9, 2023: 151.9, 2024: 169.1, 2025: 151.6}
def graphe_dette():
    W, x0, x1 = 640, 60, 625; n = len(DETTE); pas = (x1 - x0) / n; bw = pas * 0.7
    y0, haut = 250, 210          # base des barres de dette, hauteur pour 3 500 Md
    yd, hd = 285, 70             # base des barres de déficit, hauteur pour 210 Md
    b = []
    for v in (1000, 2000, 3000):
        y = y0 - v / 3500 * haut
        b.append(f'<line x1="{x0}" y1="{y:.1f}" x2="{x1}" y2="{y:.1f}" stroke="{GRISCLAIR}"/>' + texte(x0 - 6, y + 4, f"{v//1000} 000", 12, anchor="end", cls="gris"))
    b.append(f'<line x1="{x0}" y1="{y0}" x2="{x1}" y2="{y0}" stroke="{ENCRE}" stroke-width="1.5"/>')
    for i, (an, v) in enumerate(DETTE.items()):
        x = x0 + i * pas + (pas - bw) / 2; h = v / 3500 * haut
        b.append(f'<rect x="{x:.1f}" y="{y0-h:.1f}" width="{bw:.1f}" height="{h:.1f}" fill="{ENCRE}"><title>Dette fin {an} : {fr(v, 1)} milliards €</title></rect>')
        d = DEFICIT[an]; hh = d / 210 * hd
        b.append(f'<rect x="{x:.1f}" y="{yd}" width="{bw:.1f}" height="{hh:.1f}" fill="{JAUNE}" stroke="{ENCRE}" stroke-width="0.8"><title>Déficit {an} : {fr(d, 1)} milliards €</title></rect>')
        if an in (2004, 2009, 2014, 2020, 2025):
            b.append(texte(x + bw / 2, y0 + 20, str(an), 12, cls="gris"))
    xa = x0 + (pas - bw) / 2; xz = x0 + (n - 1) * pas + (pas - bw) / 2
    b.append(texte(xa + bw / 2, y0 - DETTE[2004] / 3500 * haut - 8, "1 134", 13, gras=True))
    b.append(texte(xz + bw / 2 - 6, y0 - DETTE[2025] / 3500 * haut - 8, "3 460", 13, gras=True))
    b.append(texte(x0 + 4, 22, "Dette publique en fin d'année, milliards d'euros", 13, anchor="start", gras=True))
    b.append(texte(x0 + 4, yd + hd + 22, "En jaune, sous l'axe : le déficit de chaque année, de 49 à 207 milliards d'euros", 13, anchor="start", cls="gris"))
    return svg("d4", "La dette publique française passe de 1 134 milliards d'euros fin 2004 à 3 460 milliards fin 2025. Chaque année de 2004 à 2025, les comptes publics sont en déficit, de 49 à 207 milliards d'euros.", W, 395, "".join(b))

page("dette-publique-pourquoi-elle-augmente.html", "Pourquoi la dette publique augmente-t-elle ?",
     "La dette publique augmente parce que chaque déficit ajoute une nouvelle dette au stock, et que tant que ce déficit dépasse ce qui est remboursé, le stock grossit. Résumé, explication en images et sources de la vidéo de Marin Ferry.",
     "Dette publique · épisode 2 · sortie le vendredi 11 décembre",
     "La dette publique française ne cesse d'augmenter. Mais avant de s'alarmer : pourquoi augmente-t-elle ?",
     "sortie le vendredi 11 décembre 2026 · carrousel le samedi 12 décembre",
     [("La question", "Pourquoi la dette publique augmente-t-elle ?"),
      ("La réponse", "Parce que chaque année de déficit ajoute une nouvelle dette au stock, et que tant que ce déficit dépasse ce qui est remboursé, le stock grossit."),
      ("Résumé", "Si, une année, les dépenses publiques dépassent les recettes, l'État emprunte : c'est le déficit, et il crée une dette. Si le déficit se répète l'année suivante, une nouvelle dette s'ajoute à la précédente, et ainsi de suite : c'est le stock de dette. Une partie de ce stock est remboursée chaque année ; mais si ce remboursement est plus petit que la nouvelle dette, le stock continue de grossir. C'est l'image de la baignoire : tant que le robinet du déficit coule plus fort que la bonde du remboursement, le niveau monte. C'est ce que montre le graphique de la vidéo : depuis 2004, la dette française augmente, avec des comptes publics en déficit chaque année. Marin conclut qu'une dette qui augmente n'est pas une catastrophe en soi, et qu'elle peut même être utile si elle est bien employée : tout dépend de sa taille par rapport à l'économie."),
      ("Avec", MF),
      ("Source principale", f'<span class="crochet long">{a("insee_dette_trim", "Insee, la dette trimestrielle de Maastricht")}</span>'),
      ("La limite", "La vidéo explique pourquoi la dette monte, pas s'il faut s'en inquiéter : la réponse dépend de la taille de la dette par rapport à la richesse produite chaque année. C'est une autre question."),
      ("Thème", '<a href="dette-publique.html">Dette publique</a> · épisode 2 · avant : <a href="dette-publique-c-est-quoi.html">la dette publique, c\'est quoi ?</a>')],
     f'''<p class="chapeau">Fin juin 2026, la dette publique française atteint 3 595,5 milliards d'euros, soit 119 % de la richesse produite en un an, un record <span class="crochet">Insee, 29 septembre 2026</span>. Le chiffre fait peur. Avant de savoir s'il faut s'en inquiéter, il faut comprendre pourquoi elle monte, et pour ça, distinguer deux choses : le déficit et la dette.</p>

  <div class="tuiles">
    <div class="tuile"><p class="quoi">Le déficit</p><p>Ce qui manque <strong>sur une année</strong>, quand les dépenses dépassent les recettes. C'est un flux : il recommence chaque année.</p></div>
    <div class="tuile jaune"><p class="quoi">La dette</p><p><strong>Tout ce qui a été emprunté</strong> et pas encore remboursé, année après année. C'est un stock : il s'accumule.</p></div>
  </div>

  <p>Chaque année de déficit ajoute une nouvelle dette au stock. Une partie du stock est remboursée chaque année. Le niveau de la dette dépend donc de la course entre les deux : ce qui entre et ce qui sort.</p>

  <figure class="figure">
    {baignoire}
    <figcaption>L'image de la baignoire : tant que le robinet du déficit coule plus fort que la bonde du remboursement, le niveau de la dette monte.<span class="src">[schéma, sans échelle]</span></figcaption>
  </figure>

  <figure class="figure">
    {graphe_dette()}
    <figcaption>De 2004 à 2025, les comptes publics sont en déficit chaque année, sans exception : le robinet ne se ferme jamais, et la dette est multipliée par trois, de 1 134 à 3 460 milliards d'euros.<span class="src">[Insee, dette trimestrielle de Maastricht et comptes nationaux annuels base 2020 · feuilles de calcul de Marin Ferry]</span></figcaption>
  </figure>

  <p>C'est ce que montre le graphique de la vidéo, refait ici à partir des feuilles de calcul de Marin : sur toute la période, le robinet ne se ferme jamais, et la dette grossit. Ça ne dit pas encore si c'est grave. Une dette qui monte peut financer des dépenses utiles ; ce qui compte, c'est sa taille par rapport à l'économie, et c'est l'objet d'un prochain épisode.</p>''',
     ("Ce qu'elle montre, ce qu'elle ne montre pas",
      ["La différence entre le déficit, qui recommence chaque année, et la dette, qui s'accumule.", "Pourquoi la dette monte tant que le déficit dépasse ce qui est remboursé.", "Que la dette française augmente parce que les budgets sont en déficit chaque année."],
      ["Qu'une dette qui augmente serait forcément une catastrophe.", "À partir de quel niveau une dette devient un problème.", "Ce qui pourrait faire baisser la dette."],
      "Elle montre", "Elle ne montre pas"),
     liste_sources([
       f'<strong>Insee</strong>, la dette trimestrielle de Maastricht des administrations publiques, dernière publication. Le montant de la dette, en milliards d\'euros et en part du PIB. {a("insee_dette_trim")}',
       f'<strong>Insee</strong>, définition de la dette publique au sens de Maastricht. {a("insee_dette_def")}',
       f'<strong>Insee</strong>, comptes nationaux annuels, base 2020 : capacité ou besoin de financement des administrations publiques au sens de Maastricht, par sous-secteur, depuis 1949. <a href="https://www.insee.fr/fr/outil-interactif/5367857/tableau/10_ECC/15_FIN">insee.fr, tableau interactif</a>',
       '<strong>Eurostat</strong>, « Government deficit/surplus, debt and associated data » (gov_10dd_edpt1) : le solde et la dette des pays de l\'Union européenne depuis 2004, pour le graphique de la zone euro. <a href="https://ec.europa.eu/eurostat/databrowser/view/gov_10dd_edpt1/default/table">ec.europa.eu/eurostat</a>',
     ]),
     f'''<h3>Les feuilles de calcul de Marin, à télécharger</h3>

  <p>Les graphiques de la vidéo ont été faits par Marin Ferry à partir de ces deux fichiers, tels qu'il les a extraits en novembre 2026.</p>

  <ul>
    <li><a href="../donnees/Dossier_dette/Finance_publique_france_SOURCE.xlsx" download>Finance_publique_france_SOURCE.xlsx</a> : le solde des administrations publiques depuis 1949, par sous-secteur (Insee, comptes nationaux), et la dette de Maastricht trimestre par trimestre depuis 2000 (Insee).</li>
    <li><a href="../donnees/Finance_publique_UE_SOURCE.xlsx" download>Finance_publique_UE_SOURCE.xlsx</a> : le solde et la dette des pays de l'Union européenne depuis 2004, en millions d'euros (Eurostat, extrait le 3 novembre 2026).</li>
    <li><a href="../donnees/dette-deficit-france-2004-2025.csv" download>dette-deficit-france-2004-2025.csv</a> : les chiffres du graphique ci-dessus, tirés du premier fichier, en format texte.</li>
  </ul>

  ''' + tableau([
       ["Dette publique au sens de Maastricht, fin du deuxième trimestre 2026", "3 595,5 milliards €", "vérifié dans la source le 25 novembre 2026 : Insee, Informations rapides n° 239, 29 septembre 2026"],
       ["La même dette, rapportée au produit intérieur brut (PIB)", "119,0 %", "idem ; le PIB est la richesse produite en France en un an"],
       ["Dette publique, fin 2004 puis fin 2025", "1 134,3 puis 3 460,1 milliards €", "feuille de calcul de Marin Ferry, d'après l'Insee ; valeurs du quatrième trimestre"],
       ["Déficit public, 2025", "151,6 milliards € · 5,1 % du PIB", "feuille de calcul de Marin Ferry, d'après l'Insee, comptes nationaux annuels base 2020"],
       ["Années en déficit entre 2004 et 2025", "22 sur 22", "feuille de calcul de Marin Ferry, d'après l'Insee ; le plus faible : 49,1 milliards € en 2006 ; le plus fort : 207,1 milliards € en 2020"],
     ]),
     rel_auteur("Marin Ferry"))

# =====================================================================================
# 5. Taille des classes (Hanna)
fc = F["classes"]
tennessee = barres_h("c1", "Project STAR, Tennessee : 43,7 % des élèves passés par une petite classe ont passé l'examen d'entrée à l'université, contre 40,0 % des élèves des classes normales.",
    [("Petites classes\n13 à 17 élèves", 43.7, "43,7 %", True), ("Classes normales\n22 à 25 élèves", 40.0, "40,0 %", False)],
    50, [0, 10, 20, 30, 40, 50], lambda v: f"{v} %", "part des élèves qui passent l'examen d'entrée à l'université", label_w=190)
cp = barres_h("c2", "CP dans les écoles les plus défavorisées : 22 élèves par classe avant 2017, 13 après le dédoublement.",
    [("CP avant 2017", 22, "22 élèves", False), ("CP dédoublé", 13, "13 élèves", True)],
    25, [0, 5, 10, 15, 20, 25], lambda v: str(v), "élèves par classe, éducation prioritaire renforcée (REP+)", label_w=150)

page("taille-des-classes.html", "Moins d'élèves par classe, ça marche ?",
     "Réduire la taille des classes aide les plus jeunes élèves ; au lycée, personne ne l'a mesuré. Résumé, graphiques et sources de la vidéo de Hanna Bony : Tennessee, et les CP dédoublés en France.",
     "Éducation · sortie le mardi 1<sup>er</sup> décembre",
     "Au lycée général, en France, il y a en moyenne trente élèves par classe. En CP dans les quartiers les plus pauvres : treize. Est-ce que moins d'élèves, ça donne de meilleurs résultats ?",
     "sortie le mardi 1<sup>er</sup> décembre 2026 · carrousel le samedi 5 décembre",
     [("La question", "Moins d'élèves par classe, est-ce que ça donne de meilleurs résultats ?"),
      ("La réponse", "Pour les plus jeunes, oui : deux expériences le montrent. Au lycée, personne ne l'a mesuré."),
      ("Résumé", "En septembre 2026, des lycéens bloquent leur lycée ; parmi leurs revendications, des classes trop chargées. Est-ce que moins d'élèves, ça donne de meilleurs résultats ? Ça a été testé. Au Tennessee, en 1985, 11 600 enfants de cinq à huit ans sont tirés au sort : une petite classe d'environ quinze élèves, ou une classe normale d'environ vingt-trois. Dès la première année, ceux des petites classes prennent de l'avance en lecture et en maths, cinq places de mieux sur un classement de cent, et encore plus chez les enfants des familles pauvres. À dix-huit ans, ils sont plus nombreux à passer l'examen d'entrée à l'université : 44 %, contre 40 %. La France l'a fait à partir de 2017 : dans les écoles les plus défavorisées, les CP puis les CE1 sont passés de vingt-deux à treize élèves. En fin de CE1, l'écart avec les autres écoles s'est réduit de 16 % en français et de 38 % en maths. Le ministère a suivi ces élèves jusqu'en sixième : en français, ce progrès a disparu ; en maths, il en reste parfois un peu. Conclusion : ça aide les plus jeunes, et surtout les plus défavorisés. Au lycée, personne n'a fait le test."),
      ("Avec", HB),
      ("Source principale", f'<span class="crochet long">{a("krueger_whitmore", "Krueger et Whitmore, 2001, Economic Journal")}</span> <span class="crochet long">{a("depp_2026", "DEPP, Synthèse n° 8, 2026")}</span>'),
      ("La limite", "Les deux expériences portent sur l'école primaire. En France, l'effet est net en fin de CE1, puis s'estompe : à l'entrée en sixième, il a disparu en français et reste faible en maths. Pour une terminale à trente, la recherche ne sait pas encore répondre."),
      ("Thème", '<a href="education.html">Éducation</a>'),
      ("Légende publiée", '<span class="gris">Des classes moins chargées, ça marche ? Au primaire oui, surtout pour les élèves défavorisés ; au lycée, on ne sait presque rien. Avec Hanna Bony, doctorante en économie à l\'Université Gustave Eiffel. Les prises de position n\'engagent que leur auteur.</span>')],
     f'''<p class="chapeau">Réduire la taille des classes revient dans chaque débat sur l'école. C'est l'une des rares mesures éducatives qui ont été testées avec un vrai tirage au sort. Voici ce qu'on a trouvé, et où s'arrêtent les résultats.</p>

  <p><strong>Le Tennessee, 1985.</strong> L'expérience s'appelle Project STAR. Pendant leurs premières années d'école, 11 600 enfants sont répartis au hasard entre des petites classes, de 13 à 17 élèves, et des classes normales, de 22 à 25. Comme le hasard a fait les groupes, la seule différence entre eux, c'est la taille de la classe. Des années plus tard, les chercheurs regardent combien passent l'examen d'entrée à l'université.</p>

  <figure class="figure">
    {tennessee}
    <figcaption>Les élèves passés par une petite classe sont un peu plus nombreux à passer l'examen d'entrée à l'université. L'échelle part de zéro : l'écart est réel, mais modeste.<span class="src">[Krueger et Whitmore, 2001, Economic Journal · Project STAR]</span></figcaption>
  </figure>

  <div class="tuiles">
    <div class="tuile jaune"><div class="chiffre">+ 5</div><p class="quoi">places sur 100, dès la première année</p><p>Rangés dans un classement de cent élèves, ceux des petites classes gagnent en moyenne cinq places en lecture et en maths. L'avance est plus grande pour les enfants des familles pauvres.</p></div>
    <div class="tuile"><div class="chiffre">44 %</div><p class="quoi">contre 40 %</p><p>passent, à dix-huit ans, l'examen d'entrée à l'université : un test d'admission, plutôt qu'un diplôme comme le bac.</p></div>
  </div>

  <p><strong>La France, 2017.</strong> Dans les écoles de l'éducation prioritaire renforcée, les classes de CP, puis de CE1, sont coupées en deux. Le ministère de l'Éducation nationale compare ces élèves à des élèves semblables d'écoles qui n'ont pas été dédoublées.</p>

  <figure class="figure">
    {cp}
    <figcaption>Le dédoublement des CP : de 22 à 13 élèves par classe dans les écoles les plus défavorisées.<span class="src">[DEPP · rentrée 2017]</span></figcaption>
  </figure>

  <div class="tuiles">
    <div class="tuile"><div class="chiffre">16 %</div><p class="quoi">du retard rattrapé, en français</p><p>En fin de CE1, l'effet du dédoublement équivaut à 16 % de l'écart qui séparait, à l'entrée en CP, ces élèves de ceux des écoles hors éducation prioritaire.</p></div>
    <div class="tuile"><div class="chiffre">38 %</div><p class="quoi">du retard rattrapé, en maths</p><p>Même mesure, en mathématiques.</p></div>
  </div>

  <p><strong>Et en sixième ?</strong> Le ministère a suivi ces élèves cinq ans plus tard, à l'entrée au collège. En français, le progrès a disparu. En maths, il en reste un peu, mais pas pour toutes les générations : rien pour la première (entrée en sixième en 2022), un effet modeste pour les deux suivantes. L'étude d'octobre 2026 avance deux explications : les enseignants ont eu besoin de temps pour changer leurs pratiques, et les maths s'apprennent surtout à l'école, alors que la lecture se travaille aussi à la maison.</p>

  <p>Les deux expériences vont dans le même sens : pour les plus jeunes, et surtout pour les élèves défavorisés, des classes plus petites aident. Mais l'effet s'estompe avec le temps en France, et aucune expérience comparable n'a été menée au lycée. Pour une terminale à trente élèves, la recherche ne sait pas encore répondre.</p>''',
     ("Ce qu'elle montre, ce qu'elle ne montre pas",
      ["Que la taille des classes a été testée avec un vrai tirage au sort, au Tennessee.", "Qu'au primaire, des classes plus petites améliorent les résultats, surtout pour les élèves défavorisés.", "Qu'en France, l'effet du dédoublement des CP est net en fin de CE1, puis s'estompe."],
      ["Ce qui se passerait au lycée : personne ne l'a mesuré.", "Si réduire les classes est la meilleure façon de dépenser le même argent.", "Pourquoi l'effet s'estompe en France, ni s'il durera au-delà de la sixième."],
      "Elle montre", "Elle ne montre pas"),
     liste_sources([
       f'<strong>Krueger A. B. et Whitmore D. M.</strong>, « The Effect of Attending a Small Class in the Early Grades on College-Test Taking and Middle School Test Results: Evidence from Project STAR », <em>The Economic Journal</em>, 2001. Les 43,7 % contre 40,0 %. {a("krueger_whitmore")}',
       f'<strong>Krueger A. B.</strong>, « Experimental Estimates of Education Production Functions », <em>Quarterly Journal of Economics</em>, 1999. L\'analyse de référence de Project STAR. {a("krueger1999")}',
       f'<strong>DEPP</strong> (service statistique du ministère de l\'Éducation nationale), Charpentier A., « Réduction de la taille de classe en éducation prioritaire : que nous apprennent les données de la DEPP ? », <em>Synthèse</em> n° 8, février 2026. Les 16 % et 38 % en fin de CE1 (d\'après Andreu et co-auteurs, document de travail 2021.E04), et l\'absence de différence en sixième pour la première génération. Accès libre. {a("depp_2026")}',
       f'<strong>DEPP</strong>, El Bah, « Les effets à long terme de la réduction de la taille de classe en éducation prioritaire », document de travail n° 2026-E18, 13 octobre 2026 : les trois premières générations à l\'entrée en sixième. Accès libre. {a("depp_2026_oct")}',
       f'<strong>DEPP</strong>, <em>Note d\'information</em> n° 26.38, août 2026 : 30,2 élèves par classe en moyenne dans les formations générales et technologiques des lycées, à la rentrée 2025. Accès libre. {a("depp_lycee")}',
       f'<strong>Fredriksson P., Öckert B. et Oosterbeek H.</strong>, « Long-Term Effects of Class Size », <em>Quarterly Journal of Economics</em>, 2013. Les effets à long terme en Suède, présentés dans le carrousel. {a("fredriksson")}',
     ]),
     f'''<h3>Les bases de données utilisées</h3>

  <ul>
    <li><strong>Project STAR</strong> (Tennessee, 1985-1989) : les données de l'expérience sont publiques et ont été réanalysées par de nombreux chercheurs ; elles sont décrites dans les articles de Krueger.</li>
    <li><strong>Les évaluations nationales de CP et de CE1</strong> (DEPP), qui servent à comparer les élèves des classes dédoublées à des élèves comparables.</li>
  </ul>

  <h3>Nos calculs, à télécharger</h3>

  <ul>
    <li><a href="../donnees/taille-des-classes.csv" download>taille-des-classes.csv</a> : tous les chiffres de la vidéo, avec leur source et leur statut.</li>
  </ul>

  {tableau([
       ["Élèves de l'expérience Project STAR", "11 600", verif("star_eleves")],
       ["Taille des classes, Tennessee", "13-17 contre 22-25", verif("star_tailles")],
       ["Avance des petites classes dès la fin de la première année", "5 points de rang centile", "vérifié dans l'article le 26 novembre 2026 : Krueger et Whitmore, 2001 ; davantage pour les élèves pauvres et les minorités"],
       ["Examen d'entrée à l'université, petites classes contre classes normales", "43,7 % contre 40,0 %", verif("star_examen")],
       ["CP en éducation prioritaire renforcée", "22 puis 13 élèves", verif("cp_taille")],
       ["Effet du dédoublement en fin de CE1, en part de l'écart de départ, français et maths", "16 % et 38 %", verif("cp_effet")],
       ["Effet du dédoublement à l'entrée en sixième, en maths, deuxième puis troisième génération", "+ 0,036 puis + 0,070 écart-type", "vérifié dans la source le 30 novembre 2026 : DEPP, document de travail n° 2026-E18 ; rien pour la première génération ; aucun effet durable en français"],
       ["Élèves par classe au lycée général et technologique", fc["lycee_txt"], verif("lycee")],
     ])}''',
     [("Écriture du script", "Hanna Bony", "fait"), ("Relecture scientifique extérieure", "à compléter", "demandée"),
      ("Relecture par le comité", "à compléter", "en cours"), ("Validation technique (sous-titres, habillage, sources à l'écran)", "à compléter", "en cours"),
      ("Accord de la chercheuse sur la version montée", "Hanna Bony", "en cours")])

# =====================================================================================
# 6. Le Français « moyen » (Hanna) — remplace la page pilote
# L'exemple de la vidéo : 9 personnes à 2 000 €, une à 20 000 €.
EX = [2000] * 9 + [20000]
def dix_salaires():
    moy = sum(EX) / len(EX); med = 2000
    Y = lambda v: 380 - v / 20000 * 340
    b = []
    for i, v in enumerate(EX):
        x = 60 + i * 56
        b.append(f'<rect x="{x}" y="{Y(v):.1f}" width="44" height="{380 - Y(v):.1f}" fill="{JAUNE if v > 2000 else ENCRE}" stroke="{ENCRE}"/>')
        b.append(texte(x + 22, 402, fr(v), 14, gras=v > 2000))
    b.append(f'<line x1="50" y1="{Y(moy):.1f}" x2="620" y2="{Y(moy):.1f}" stroke="{ENCRE}" stroke-width="3"/>')
    b.append(f'<rect x="60" y="{Y(moy) - 34:.1f}" width="200" height="26" fill="{JAUNE}" stroke="{ENCRE}"/>' + texte(160, round(Y(moy) - 15, 1), "moyenne : 3 800 €", 16, gras=True))
    b.append(f'<line x1="50" y1="{Y(med):.1f}" x2="620" y2="{Y(med):.1f}" stroke="{GRIS}" stroke-width="2" stroke-dasharray="6 5"/>')
    b.append(texte(300, round(Y(med) - 8, 1), "médiane : 2 000 €", 15, anchor="start", cls="gris", gras=True))
    b.append(texte(340, 430, "salaire mensuel de chacune des 10 personnes, en euros", 13, cls="gris"))
    return svg("m1", "Dix salaires : neuf de 2 000 euros, un de 20 000 euros. La moyenne, 3 800 euros, est au-dessus de neuf barres sur dix. La médiane, 2 000 euros, est au niveau des neuf barres.", 640, 445, "".join(b))

def rang_salaires():
    b = []
    for i, v in enumerate(EX):
        x = 25 + i * 60; milieu = i in (4, 5)
        b.append(f'<rect x="{x}" y="40" width="52" height="52" fill="{JAUNE if milieu else BLANC}" stroke="{ENCRE}" stroke-width="{2.5 if milieu else 1.5}"/>')
        b.append(texte(x + 26, 72, fr(v), 15 if v < 10000 else 13, gras=milieu or v > 2000))
        b.append(texte(x + 26, 26, f"{i + 1}e" if i else "1er", 13, cls="gris"))
    b.append(f'<path d="M{25 + 4 * 60 + 4} 102 v14 h112 v-14" fill="none" stroke="{ENCRE}" stroke-width="2"/>')
    b.append(texte(25 + 5 * 60 - 4, 140, "les deux du milieu : (2 000 + 2 000) ÷ 2 = 2 000 €", 15, gras=True))
    return svg("m2", "Les dix salaires rangés du plus petit au plus grand. Comme il y en a dix, le milieu tombe entre le 5e et le 6e : tous deux gagnent 2 000 euros, la médiane est donc 2 000 euros.", 640, 155, "".join(b))

def cent_salaries():
    b = []
    for i in range(100):
        r, c = divmod(i, 20); x = 40 + c * 28; y = 20 + r * 28
        if i < 50:   st = f'fill="{ENCRE}"'
        elif i < 60: st = f'fill="{ENCRE}" fill-opacity="0.55"'
        elif i < 70: st = f'fill="{JAUNE}" stroke="{ENCRE}"'
        else:        st = f'fill="{ENCRE}" fill-opacity="0.12"'
        b.append(f'<rect x="{x}" y="{y}" width="22" height="22" {st}/>')
    leg = [(f'fill="{ENCRE}"', "les 50 premiers gagnent moins de 2 238 €", "c'est la médiane"),
           (f'fill="{ENCRE}" fill-opacity="0.55"', "les 10 suivants, moins de 2 497 €", "toujours sous la moyenne"),
           (f'fill="{JAUNE}" stroke="{ENCRE}"', "c'est parmi ces 10-là que passe la moyenne, 2 797 €", "le 70e gagne 2 850 €, déjà au-dessus"),
           (f'fill="{ENCRE}" fill-opacity="0.12"', "les 30 derniers gagnent plus de 2 850 €", "")]
    for k, (st, t1, t2) in enumerate(leg):
        y = 185 + k * 44
        b.append(f'<rect x="40" y="{y - 16}" width="20" height="20" {st}/>' + texte(72, y, t1, 16, anchor="start", gras=True))
        if t2: b.append(texte(72, y + 18, t2, 14, anchor="start", cls="gris"))
    return svg("m3", "Cent salariés du privé rangés du plus petit au plus grand salaire. Les 50 premiers gagnent moins de 2 238 euros (la médiane), les 60 premiers moins de 2 497 euros, les 70 premiers moins de 2 850 euros. La moyenne, 2 797 euros, passe entre le 60e et le 70e : entre 60 et 70 salariés sur 100 gagnent moins que la moyenne.",
               640, 185 + 3 * 44 + 30, "".join(b))

def labo_moyenne():
    h = lambda v: f"{v / 40000 * 100:.1f}%"
    barres = "".join(f'<span class="labo-barre{" labo-varie" if i == 9 else ""}" style="height:{h(v)}"></span>' for i, v in enumerate(EX))
    return f'''<div class="labo" data-labo-moyenne>
    <p class="labo-titre">À vous de jouer : changez le plus gros salaire</p>
    <div class="labo-graphe" aria-hidden="true">
      {barres}
      <span class="labo-ligne labo-moy" style="bottom:{h(3800)}"><span>moyenne</span></span>
      <span class="labo-ligne labo-med" style="bottom:{h(2000)}"><span>médiane</span></span>
    </div>
    <label class="labo-curseur">Le 10e salaire : <output>20 000 €</output>
      <input type="range" min="2000" max="40000" step="1000" value="20000" aria-label="Le plus gros des dix salaires, en euros">
    </label>
    <p class="labo-resultats"><span>Moyenne <strong data-moy>3 800 €</strong></span><span>Médiane <strong data-med>2 000 €</strong></span></p>
    <p class="meta">Les neuf autres gagnent 2 000 €. Poussez le curseur : la moyenne suit le plus gros salaire, la médiane ne bouge pas.</p>
  </div>'''

page("moyenne-mediane.html", "Le Français « moyen » existe-t-il ?",
     "Le salaire moyen dans le privé est de 2 797 euros net, le salaire médian de 2 238 euros : la moyenne n'est pas le milieu. Résumé, formules, exemples et sources de la vidéo de Hanna Bony.",
     "Comprendre les chiffres · sortie le dimanche 6 décembre",
     "L'Insee vient de publier le salaire moyen dans le privé : deux mille sept cent quatre-vingt-dix-sept euros net par mois. Vous gagnez moins ? Vous êtes comme la majorité des salariés.",
     "sortie le dimanche 6 décembre 2026 · carrousel le lundi 7 décembre",
     [("La question", "Quand on dit « salaire moyen », est-ce que la moitié des gens gagnent moins ?"),
      ("La réponse", "Non. La moyenne n'est pas le milieu. Le milieu, c'est la médiane, et elle est nettement plus basse : plus de la moitié des salariés gagnent moins que le salaire moyen."),
      ("Résumé", "L'Insee a publié en octobre 2026 le salaire moyen dans le secteur privé en 2025 : 2 797 euros net par mois, en équivalent temps plein. Une moyenne, c'est tous les salaires additionnés, puis divisés par le nombre de salariés : les très hauts salaires tirent le résultat vers le haut. L'autre chiffre, c'est la médiane, le salaire du milieu : la moitié des salariés gagne moins, la moitié gagne plus. Elle est de 2 238 euros, soit 559 euros de moins que la moyenne. C'est la médiane qui dit où l'on se situe par rapport aux autres. Quand on vous parle du Français moyen, demandez : la moyenne, ou le milieu ?"),
      ("Avec", HB),
      ("Source principale", f'<span class="crochet long">{a("insee_salaires", "Insee Première n° 2132, octobre 2026")}</span>'),
      ("La limite", "Aucun des deux chiffres n'est faux : ils ne répondent pas à la même question. Et les deux portent sur les salariés du privé, en équivalent temps plein."),
      ("Thème", '<a href="comprendre-les-chiffres.html">Comprendre les chiffres</a>'),
      ("Notion", '<a href="../notions.html#moyenne-mediane">Moyenne et médiane</a>'),
      ("Légende publiée", '<span class="gris">Le salaire du « Français moyen » existe-t-il ? La moyenne (2 797 €) dépasse la médiane (2 238 €) : plus de la moitié des salariés du privé gagnent moins que la moyenne. Avec Hanna Bony, doctorante en économie à l\'Université Gustave Eiffel. Les prises de position n\'engagent que leur auteur.</span>')],
     f'''<p class="chapeau">Deux chiffres résument les salaires du privé en France : 2 797 € et 2 238 €. Ils sont tous les deux justes, et ils ne répondent pas à la même question. Pour comprendre pourquoi, il suffit de dix personnes.</p>

  <h3>L'exemple : dix personnes</h3>

  <p>Neuf gagnent 2 000 € par mois. La dixième gagne 20 000 €.</p>

  <figure class="figure">
    {dix_salaires()}
    <figcaption>Un seul gros salaire, et la moyenne passe au-dessus de neuf personnes sur dix. La médiane, elle, reste au niveau de la majorité.<span class="src">[exemple de la vidéo]</span></figcaption>
  </figure>

  <h3>La moyenne : on additionne, on divise</h3>

  <div class="formule">
    <p class="formule-ligne"><span class="formule-nom">moyenne</span> = <span class="frac"><span>somme de tous les salaires</span><span>nombre de personnes</span></span></p>
    <p class="formule-ligne">= <span class="frac"><span>2 000 × 9 + 20 000</span><span>10</span></span> = <span class="frac"><span>38 000</span><span>10</span></span> = <strong class="surligne">3 800 €</strong></p>
    <p class="formule-math">En notation mathématique : <span class="frac"><span>x<sub>1</sub> + x<sub>2</sub> + … + x<sub>n</sub></span><span>n</span></span>, où chaque <var>x</var> est un salaire et <var>n</var> le nombre de salariés.</p>
  </div>

  <p>Personne ne gagne 3 800 €, et neuf personnes sur dix gagnent moins. C'est le défaut de la moyenne : le gros salaire de 20 000 € pèse dix fois plus que les autres dans l'addition.</p>

  <h3>La médiane : on range, on prend le milieu</h3>

  <figure class="figure">
    {rang_salaires()}
    <figcaption>On range les salaires du plus petit au plus grand. Avec dix personnes, le milieu tombe entre la 5e et la 6e.</figcaption>
  </figure>

  <div class="formule">
    <p class="formule-ligne">Si le nombre de personnes est <strong>impair</strong>, la médiane est le salaire de la personne du milieu. Sur 11 personnes, c'est la 6e : 5 gagnent moins, 5 gagnent plus.</p>
    <p class="formule-ligne">S'il est <strong>pair</strong>, on prend les deux du milieu et on fait leur moyenne : <span class="formule-nom">médiane</span> = <span class="frac"><span>5e salaire + 6e salaire</span><span>2</span></span> = <span class="frac"><span>2 000 + 2 000</span><span>2</span></span> = <strong class="surligne">2 000 €</strong></p>
  </div>

  <p>Le salaire de 20 000 € ne compte que pour sa place, la dernière, et pas pour son montant. Il pourrait être de 20 000 € ou d'un million, la médiane ne bougerait pas.</p>

  {labo_moyenne()}

  <h3>Les vrais chiffres, sur 100 salariés</h3>

  <p>En 2025, dans le privé, l'Insee donne un salaire moyen de <strong>2 797 €</strong> net par mois et un salaire médian de <strong>2 238 €</strong>, soit 559 € de moins. Même mécanisme que dans l'exemple : les très hauts salaires tirent la moyenne vers le haut.</p>

  <figure class="figure">
    {cent_salaries()}
    <figcaption>Si l'on range 100 salariés du privé du plus petit au plus grand salaire, la moyenne tombe entre le 60e et le 70e. Entre 60 et 70 salariés sur 100 gagnent donc moins que le salaire « moyen ».<span class="src">[Insee Première n° 2132, octobre 2026, et son fichier de données : médiane, 6e et 7e déciles · salariés du privé, net, équivalent temps plein]</span></figcaption>
  </figure>

  <p>La prochaine fois qu'on vous parle du salaire « moyen », demandez lequel des deux on vous donne. Pour savoir où vous vous situez par rapport aux autres, c'est la médiane qu'il vous faut.</p>''',
     ("Ce qu'elle montre, ce qu'elle ne montre pas",
      ["Que la moyenne et la médiane des salaires sont deux chiffres différents, calculés différemment.", "Que la médiane est plus basse que la moyenne, parce que les très hauts salaires tirent la moyenne vers le haut.", "Que « gagner moins que la moyenne » ne veut pas dire « être dans la moitié basse »."],
      ["Ce que gagnent les fonctionnaires ou les indépendants : les chiffres portent sur les salariés du privé.", "Ce que gagnent les personnes à temps partiel : les salaires sont ramenés à un temps plein.", "Comment les salaires ont évolué : c'est une photographie d'une année."],
      "Elle montre", "Elle ne montre pas"),
     liste_sources([
       f'<strong>Insee</strong>, « Les salaires dans le secteur privé en 2025 », <em>Insee Première</em> n° 2132, 22 octobre 2026. Salaire net moyen (2 797 €) et médian (2 238 €) en équivalent temps plein. Accès libre. {a("insee_salaires")}',
     ]),
     f'''<h3>Les bases de données utilisées</h3>

  <ul>
    <li><strong>Insee, base Tous salariés</strong>, construite à partir des déclarations sociales des employeurs. C'est la base d'où viennent les deux chiffres. Champ : France, salariés du privé, y compris alternants, stagiaires et contrats aidés, hors agriculture et particuliers employeurs. {a("insee_salaires_xlsx", "Fichier des données de la publication")}.</li>
  </ul>

  <h3>Nos calculs, à télécharger</h3>

  <ul>
    <li><a href="../donnees/salaires-2025.csv" download>salaires-2025.csv</a> : les deux chiffres de l'Insee, leur champ, leur source, et l'écart calculé.</li>
  </ul>

  {tableau([
       ["Salaire net moyen, équivalent temps plein, secteur privé, 2025", "2 797 € / mois", verif("salaire_moyen")],
       ["Salaire net médian, équivalent temps plein, secteur privé, 2025", "2 238 € / mois", verif("salaire_median")],
       ["Écart entre la moyenne et la médiane", "559 €", "calcul : 2 797 − 2 238 ; l'Insee écrit que la médiane est inférieure de 20,0 % à la moyenne"],
       ["Part des salariés qui gagnent moins que la moyenne", "entre 60 % et 70 %", "notre calcul, d'après les déciles de l'Insee : 60 % gagnent moins de 2 497 €, 70 % moins de 2 850 €, et la moyenne (2 797 €) est entre les deux"],
     ])}''',
     REL_HANNA)

# =====================================================================================
# 7. Migrant ou réfugié (Marine)
fm = F["migr"]
cercles = svg("r1", "Un grand ensemble, les migrants, contient un ensemble plus petit, les réfugiés. L'étudiante espagnole, le jeune paysan chinois et la famille syrienne sont des migrants ; le journaliste menacé est un migrant et un réfugié.", 640, 330,
    f'<ellipse cx="320" cy="172" rx="300" ry="150" fill="{ENCRE}" fill-opacity="0.06" stroke="{ENCRE}" stroke-width="2.5"/>'
    f'<circle cx="470" cy="185" r="85" fill="{JAUNE}" fill-opacity="0.6" stroke="{ENCRE}" stroke-width="2.5"/>' +
    texte(320, 52, "MIGRANTS", 15, gras=True) + texte(320, 70, "toute personne qui part vivre ailleurs", 12, cls="gris") +
    texte(470, 150, "RÉFUGIÉS", 14, gras=True) + texte(470, 168, "un statut du", 12) + texte(470, 183, "droit international", 12) +
    texte(470, 215, "le journaliste", 12, gras=True) + texte(470, 230, "menacé", 12, gras=True) +
    texte(200, 115, "l'étudiante espagnole", 13, gras=True) + texte(200, 131, "venue étudier à Paris", 12, cls="gris") +
    texte(200, 180, "le jeune paysan chinois", 13, gras=True) + texte(200, 196, "parti travailler en ville", 12, cls="gris") +
    texte(200, 245, "la famille syrienne", 13, gras=True) + texte(200, 261, "qui fuit la guerre", 12, cls="gris"))

parcours = svg("r2", "Le parcours en France : on dépose une demande d'asile à l'Ofpra ; en attendant, on est demandeur d'asile ; si la réponse est oui, on est reconnu réfugié, ou on reçoit une autre protection.", 640, 170,
    boite(10, 45, 180, 70, [("Demande d'asile", True), ("déposée à l'Ofpra", False)], "noir") + fleche(194, 80, 226, 80) +
    boite(230, 45, 180, 70, [("Demandeur", True), ("d'asile, en attendant", False)], "noir") + fleche(414, 70, 446, 50) + fleche(414, 95, 446, 120) +
    boite(450, 20, 180, 55, [("Réfugié reconnu", True)], "jaune") +
    boite(450, 90, 180, 55, [("Autre protection", True), ("ou refus", False)], "clair") +
    texte(320, 165, "Ofpra : Office français de protection des réfugiés et apatrides", 12, cls="gris"))

page("migrant-ou-refugie.html", "Migrant ou réfugié : est-ce la même chose ?",
     "Migrant est un mot large, sans définition officielle ; réfugié est un statut défini par la Convention de Genève de 1951. Tous les migrants ne sont pas des réfugiés. Résumé, schémas et sources de la vidéo de Marine de Talancé.",
     "Immigration · épisode 2 · sortie le mercredi 9 décembre",
     "Crise des migrants ou crise des réfugiés ? Qui a raison ?",
     "sortie le mercredi 9 décembre 2026 · carrousel le jeudi 10 décembre",
     [("La question", "Migrant et réfugié, est-ce la même chose ?"),
      ("La réponse", "Non. « Migrant » est un mot large, sans définition officielle : toute personne qui part vivre ailleurs. « Réfugié » est un statut précis, défini par la Convention de Genève de 1951. Tous les réfugiés sont des migrants ; tous les migrants ne sont pas des réfugiés."),
      ("Résumé", f"En 2015, {fm['arrivees_2015_phrase']} sont arrivées en Europe, beaucoup fuyant la guerre en Syrie. On a parlé de crise des migrants, ou de crise des réfugiés. Qui a raison ? « Migrant » désigne toute personne qui part vivre ailleurs, quelle qu'en soit la raison : une étudiante espagnole venue étudier à Paris, une famille syrienne qui fuit la guerre, un jeune paysan chinois parti travailler en ville. « Réfugié », au contraire, est un statut défini par le droit international : une personne qui a fui son pays parce qu'elle risque d'y être persécutée pour l'un de cinq motifs, et que son pays ne peut pas la protéger. En France, c'est l'Ofpra qui le reconnaît ; en attendant, on est demandeur d'asile. Fuir la guerre ou une sécheresse ne suffit pas : d'autres protections existent. En France, environ un immigré sur dix est venu chercher une protection. Les deux expressions ne sont pas fausses : elles ne mettent pas l'accent sur la même chose."),
      ("Avec", MT),
      ("Source principale", f'<span class="crochet long">{a("convention_1951", "Convention de Genève, 1951, article 1 A(2)")}</span>'),
      ("La limite", "La vidéo explique les mots, pas les chiffres : combien de migrants ou de réfugiés vivent en France dépend de qui compte, et de comment."),
      ("Thème", '<a href="immigration.html">Immigration</a> · épisode 2 · avant : <a href="immigre-ou-etranger.html">immigré ou étranger</a>')],
     f'''<p class="chapeau">« Crise des migrants » ou « crise des réfugiés » : en 2015, les deux expressions ont circulé pour parler des mêmes arrivées en Europe. Elles ne sont pas fausses, mais elles ne disent pas la même chose.</p>

  <p><strong>Migrant</strong> est un mot large, sans définition juridique : il désigne toute personne qui part vivre ailleurs, dans son pays ou dans un autre, quelle qu'en soit la raison. <strong>Réfugié</strong> est un statut précis, défini par la Convention de Genève de 1951. Le second est donc un cas particulier du premier.</p>

  <figure class="figure">
    {cercles}
    <figcaption>Tous les réfugiés sont des migrants ; tous les migrants ne sont pas des réfugiés. Seul le journaliste menacé pour ses articles peut être reconnu réfugié.<span class="src">[schéma · exemples de la vidéo]</span></figcaption>
  </figure>

  <p>Pour être reconnu réfugié, il faut avoir fui son pays parce qu'on risque d'y être persécuté pour l'un de ces cinq motifs, et que son pays ne peut pas, ou ne veut pas, vous protéger :</p>

  <ul>
    <li>sa « race », que le Haut-Commissariat des Nations unies pour les réfugiés (HCR) entend au sens large, y compris l'origine ethnique ;</li>
    <li>sa religion ;</li>
    <li>sa nationalité ;</li>
    <li>son appartenance à un groupe social ;</li>
    <li>ses opinions politiques.</li>
  </ul>

  <p>Fuir la guerre ne suffit donc pas, à lui seul : il faut un risque de persécution pour l'un de ces motifs. Sinon, d'autres protections existent en France et dans l'Union européenne, dites subsidiaire ou temporaire. Le droit international ne reconnaît pas non plus de « réfugié climatique ».</p>

  <figure class="figure">
    {parcours}
    <figcaption>En France, c'est l'Ofpra qui reconnaît le statut de réfugié. En attendant sa réponse, la personne est demandeuse d'asile.<span class="src">[service-public.gouv.fr · schéma]</span></figcaption>
  </figure>

  <div class="tuiles">
    <div class="tuile jaune"><div class="chiffre">{fm['protection_txt']}</div><p class="quoi">des immigrés arrivés en France après 15 ans</p><p>sont venus en France pour chercher une protection. Les autres sont surtout venus pour travailler, étudier ou rejoindre leur famille.</p></div>
    <div class="tuile"><div class="chiffre">5</div><p class="quoi">motifs de persécution</p><p>ouvrent droit au statut de réfugié, selon la Convention de Genève de 1951.</p></div>
  </div>

  <p>Alors, crise des migrants ou crise des réfugiés ? Aucune des deux expressions n'est fausse. La première parle de tous ceux qui sont partis ; la seconde met l'accent sur ceux qui fuyaient une persécution.</p>''',
     ("Ce qu'elle montre, ce qu'elle ne montre pas",
      ["Que « migrant » est un mot large et que « réfugié » est un statut juridique précis.", "Les cinq motifs de persécution qui ouvrent droit au statut de réfugié.", "Que fuir la guerre ou le climat ne suffit pas à être reconnu réfugié, mais que d'autres protections existent."],
      ["Combien de migrants ou de réfugiés vivent en France : ça dépend de qui compte.", "Combien de demandes d'asile sont acceptées.", "Ce que les politiques d'asile devraient être."],
      "Elle montre", "Elle ne montre pas"),
     liste_sources([
       f'<strong>Convention relative au statut des réfugiés</strong>, Genève, 28 juillet 1951, article 1 A(2) : la définition du réfugié. {a("convention_1951")}',
       f'<strong>HCR</strong> (Haut-Commissariat des Nations unies pour les réfugiés), <em>Guide des procédures et critères à appliquer pour déterminer le statut de réfugié</em>, 1979, réédité, paragraphes 28, 34, 68 et 164-165. {a("hcr_guide")}',
       f'<strong>Organisation internationale pour les migrations (OIM)</strong>, « Termes clés de la migration » : la définition de « migrant ». {a("oim_termes")}',
       f'<strong>OIM</strong>, les arrivées en Europe en 2015. {a("oim_2015")}',
       f'<strong>Service-public.gouv.fr</strong>, « Statut de réfugié » : qui peut l\'obtenir en France. {a("service_public_refugie")}',
       f'<strong>Insee</strong>, les raisons de l\'arrivée en France des immigrés arrivés à 15 ans ou plus. {a("insee_motifs")}',
       f'<strong>Ofpra</strong>, rapport d\'activité : les personnes placées sous sa protection. {a("ofpra")}',
       f'<strong>Unesco</strong>, « Migrants, réfugiés ou déplacés ? ». {a("unesco")}',
     ]),
     f'''{tableau([
       ["Arrivées en Europe en 2015", fm["arrivees_2015_txt"], verif("oim_2015")],
       ["Part des immigrés arrivés à 15 ans ou plus venus chercher une protection", fm["protection_txt"], verif("protection")],
       ["Personnes protégées par l'Ofpra", fm["ofpra_txt"], verif("ofpra")],
     ])}''',
     rel_auteur("Marine de Talancé", "de la chercheuse"))

# =====================================================================================
# 8-10. Violences conjugales (Hanna) — scripts relus et validés par Daniel Pérez-Parra
DPP = f'<a href="{L["perez_parra"]}">Daniel Pérez-Parra</a>, chercheur postdoctoral en économie à l’Institut de recherche pour le développement (IRD), affilié au LEDa-DIAL (Université Paris-Dauphine) et au CES (Université Paris 1 Panthéon-Sorbonne)'
ECOUTE = f'''<div class="principe"><p>Victime ou témoin de violences : appelez le 3919, Violences Femmes Info. C'est gratuit, anonyme, et ouvert jour et nuit. En cas de danger immédiat : le 17.</p></div>

  <p>Le 3919 est géré par la {a("fnsf", "Fédération nationale Solidarité Femmes")}. Pour toutes les victimes, le 116 006 de {a("france_victimes", "France Victimes")} est aussi gratuit et ouvert tous les jours. La vidéo se termine par le 3919, dit à voix haute, et ces associations défilent au générique.</p>'''
def rel_violences():
    return [("Écriture du script", "Hanna Bony", "fait"), ("Relecture scientifique", "Daniel Pérez-Parra", "fait"),
            ("Relecture par le comité", "à compléter", "en cours"), ("Accord de la chercheuse sur la version montée", "Hanna Bony", "en cours")]


F_V = {
 "victimes": "vérifié dans la source le 30 novembre 2026 : SSMSI, 5 novembre 2026",
 "hausse": "vérifié dans la source le 30 novembre 2026 : « +9,6 % par an en moyenne » depuis 2016",
 "anterieurs": "vérifié dans la source le 30 novembre 2026",
 "plainte": "vérifié dans la source le 30 novembre 2026 : enquête Vécu et ressenti en matière de sécurité 2025, citée par le SSMSI",
 "plaintes": "vérifié dans l'article publié le 30 novembre 2026 (+ 22 % dans la version de 2021)",
 "delai": "vérifié le 30 novembre 2026 : − 61 % dans la version de 2021 ; l'article publié de 2024 donne une baisse de 38 à 66 %, soit 40 à 69 jours, selon le calcul",
 "protection": "vérifié dans l'article publié le 30 novembre 2026 ; pour les homicides, l'article dit ne pas trouver de résultat concluant, et ne peut pas exclure un effet",
 "periode": "vérifié dans l'article publié le 30 novembre 2026",
 "loi": "vérifié le 30 novembre 2026 : texte adopté n° 356, article 5 ; en première lecture au Sénat",
 "geddes": "vérifié le 30 novembre 2026 : résumé de l'article publié (− 10 % dans le code postal moyen) ; immeubles concernés et absence d'effet chez les hommes lus dans la version de 2022",
 "aizer": "vérifié le 30 novembre 2026 : Aizer (2010) écrit « trois quarts » ; Geddes et Holz, version de 2022, citent 80 % en l'attribuant à Aizer",
}
SOURCES_TRIB = [
  f'<strong>García-Hombrados J., Martínez-Matute M. et Villa C.</strong>, « Specialised courts and the reporting of intimate partner violence: Evidence from Spain », <em>Journal of Public Economics</em>, vol. 239, 105243, 2024. Les + 28 % de plaintes, la part d\'affaires classées inchangée, l\'absence d\'effet sur les ordonnances de protection et les violences graves. {a("garcia2024")} · version en accès libre : {a("garcia2024_libre", "wrap.warwick.ac.uk")}',
  f'<strong>García-Hombrados J. et Martínez-Matute M.</strong>, document de travail IZA n° 14936, décembre 2021 : la première version de l\'étude (+ 22 % de plaintes, − 61 % de délai). Accès libre. {a("garcia2021")}',
  f'<strong>Assemblée nationale</strong>, proposition de loi apportant une réponse intégrale au phénomène des violences sexuelles et sexistes contre les femmes et les enfants, texte adopté n° 356, 13 octobre 2026 ; l\'article 5 crée le « tribunal des violences sexuelles et intrafamiliales ». {a("loi_integrale", "Texte adopté")} · {a("senat_loi", "Dossier du Sénat")}',
]
SOURCES_LOYER = [
  f'<strong>Geddes E. et Holz N.</strong>, « Housing affordability and domestic violence: The case of San Francisco\'s rent control policies », <em>Journal of Health Economics</em>, vol. 106, 103101, 2026. Accès libre. {a("geddes_holz")} · version de 2022 : {a("geddes_holz_2022", "sites.northwestern.edu")}',
  f'<strong>Aizer A.</strong>, « The Gender Wage Gap and Domestic Violence », <em>American Economic Review</em>, vol. 100, n° 4, 2010 : les trois quarts des violences contre les femmes sont le fait d\'un partenaire. {a("aizer")}',
]
DIFF_TRIB = """<div class="adecider">
    <span class="etiquette">PRÉCISIONS SUR LA VIDÉO</span>
    <p>Deux phrases de la vidéo reprennent la première version de l'étude (2021), que l'article publié en 2024 nuance. « 61 % de délai en moins » : c'est le chiffre de 2021 ; l'article publié donne une baisse de 38 à 66 % selon le calcul, soit 40 à 69 jours de moins. « Pas moins d'homicides » : l'article publié ne trouve pas de résultat concluant sur les homicides, sans pouvoir exclure un effet. Le reste de la vidéo correspond à l'article publié.</p>
  </div>"""
DIFF_LOYER = """<div class="adecider">
    <span class="etiquette">À AJUSTER DANS LE SCRIPT</span>
    <p>« Huit agressions sur dix sont liées au conjoint » : ce chiffre vient de la version de 2022 de l'étude de San Francisco, qui l'attribue à Aizer (2010). Mais Aizer écrit « trois quarts ». On peut dire « trois agressions sur quatre ». Cet encadré disparaîtra quand la vidéo sera tournée dans sa version corrigée.</p>
  </div>"""

# ---- 8. 285 000 victimes
def grille(uid, titre, n_jaune, legende_j, legende_n):
    b = []
    for i in range(100):
        r, c = divmod(i, 10); x = 20 + c * 30; y = 20 + r * 30
        b.append(f'<rect x="{x}" y="{y}" width="24" height="24" fill="{JAUNE if i < n_jaune else ENCRE}"' + (f' stroke="{ENCRE}" stroke-width="1"' if i < n_jaune else ' fill-opacity="0.12"') + '/>')
    b.append(f'<rect x="350" y="40" width="24" height="24" fill="{JAUNE}" stroke="{ENCRE}"/>' + texte(384, 57, legende_j, 15, anchor="start", gras=True))
    b.append(f'<rect x="350" y="90" width="24" height="24" fill="{ENCRE}" fill-opacity="0.12"/>' + texte(384, 107, legende_n, 15, anchor="start"))
    b.append(texte(350, 170, "sur 100 victimes de violences", 13, anchor="start", cls="gris"))
    b.append(texte(350, 188, "par leur conjoint ou ex-conjoint", 13, anchor="start", cls="gris"))
    b.append(texte(350, 206, "(enquête de victimation VRS 2025)", 13, anchor="start", cls="gris"))
    return svg(uid, titre, 640, 330, "".join(b))
plainte = grille("v1", "Sur 100 victimes de violences conjugales interrogées dans l'enquête Vécu et ressenti en matière de sécurité, 13 disent avoir porté plainte, 87 non.", 13, "13 ont porté plainte", "87 n'ont pas porté plainte")
deux = svg("v2", "Quand le nombre de victimes enregistrées monte, deux explications sont possibles : plus de violences, ou plus de victimes qui parlent. Le chiffre seul ne permet pas de trancher.", 640, 210,
    boite(10, 70, 200, 70, [("Le chiffre monte", True), ("+ 5 % en un an", False)], "noir") +
    fleche(214, 95, 300, 50) + fleche(214, 115, 300, 160) +
    boite(305, 15, 325, 65, [("Plus de violences ?", True)], "clair") +
    boite(305, 130, 325, 65, [("Plus de victimes qui parlent ?", True)], "jaune"))

page("violences-conjugales-285000.html", "285 000 victimes : les violences augmentent-elles ?",
     "En 2025, 285 000 victimes de violences conjugales ont été enregistrées par la police et la gendarmerie, 5 % de plus qu'en 2024. Ce chiffre compte ce que la police voit, pas tout ce qui se passe. Résumé, graphiques et sources de la vidéo de Hanna Bony.",
     "Violences sexistes et sexuelles · bientôt",
     "",
     "bientôt · vidéo tournée et montée · script relu et validé par Daniel Pérez-Parra (IRD)",
     [("La question", "285 000 victimes de violences conjugales enregistrées en 2025, 5 % de plus en un an : est-ce qu'il y a plus de violences ?"),
      ("La réponse", "Ce chiffre ne permet pas de le dire. Il compte les victimes que la police et la gendarmerie ont enregistrées, pas toutes les victimes : la plupart ne portent jamais plainte."),
      ("Résumé", "Le ministère de l'Intérieur a publié en novembre 2026 le nombre de victimes de violences conjugales enregistrées par la police et la gendarmerie en 2025 : 285 000, 5 % de plus qu'en 2024. Plus de huit sur dix sont des femmes, et le chiffre monte de près de 10 % par an depuis 2016. Mais il ne compte que ce que la police voit. Quand le ministère interroge directement la population, seules 13 % des victimes disent avoir porté plainte. Et parmi les victimes enregistrées en 2025, près d'une sur trois signale des violences subies avant 2025 : elle vient seulement de les dire à la police. Quand le chiffre monte, il y a donc deux explications possibles : plus de violences, ou plus de victimes qui parlent. Ce chiffre seul ne peut pas trancher. La vidéo se termine par le 3919."),
      ("Avec", HB),
      ("Relecture scientifique", f'Script relu et validé par {DPP}'),
      ("Source principale", f'<span class="crochet long">{a("ssmsi", "SSMSI, Interstats Info rapide, 5 novembre 2026")}</span>'),
      ("La limite", "Ni le chiffre enregistré ni l'enquête ne disent à eux seuls si les violences augmentent : le premier dépend de qui porte plainte, la seconde n'interroge qu'un échantillon de la population."),
      ("Thème", '<a href="violences.html">Violences sexistes et sexuelles</a>'),
      ("Écoute", "3919, Violences Femmes Info : gratuit, anonyme, jour et nuit")],
     f'''<p class="chapeau">Chaque année, en novembre, le ministère de l'Intérieur publie le nombre de victimes de violences conjugales enregistrées. Chaque année, il monte. Ce chiffre est exact ; la question est de savoir ce qu'il compte.</p>

  <div class="tuiles">
    <div class="tuile jaune"><div class="chiffre">285 000</div><p class="quoi">victimes enregistrées en 2025</p><p>par la police et la gendarmerie, soit 5 % de plus qu'en 2024.</p></div>
    <div class="tuile"><div class="chiffre">84 %</div><p class="quoi">sont des femmes</p><p>Plus de huit victimes enregistrées sur dix.</p></div>
    <div class="tuile"><div class="chiffre">+ 9,6 %</div><p class="quoi">par an depuis 2016</p><p>en moyenne : le nombre de victimes enregistrées a plus que doublé en neuf ans.</p></div>
  </div>

  <p>Ce que le chiffre compte, ce sont les victimes <strong>enregistrées</strong> : celles qui sont allées voir la police ou la gendarmerie, ou dont le cas leur a été signalé. Pour savoir combien de victimes ne vont jamais jusque-là, le ministère interroge aussi directement un échantillon de la population, dans une enquête dite de victimation.</p>

  <figure class="figure">
    {plainte}
    <figcaption>Dans l'enquête, seules 13 % des victimes de violences conjugales disent avoir porté plainte. Les 285 000 victimes enregistrées ne sont donc qu'une partie de toutes les victimes.<span class="src">[SSMSI, 5 novembre 2026 · enquête Vécu et ressenti en matière de sécurité 2025]</span></figcaption>
  </figure>

  <p>Autre indice : parmi les victimes enregistrées en 2025, 31 % signalent des violences commises avant 2025. Elles ne viennent pas de les subir ; elles viennent de les dire. Une partie de la hausse vient donc de faits plus anciens qui arrivent enfin jusqu'à la police.</p>

  <figure class="figure">
    {deux}
    <figcaption>Quand le chiffre monte, il y a deux explications possibles, et elles ne s'excluent pas. Le chiffre des victimes enregistrées ne permet pas de les séparer.<span class="src">[schéma]</span></figcaption>
  </figure>

  {ECOUTE}''',
     ("Ce qu'elle montre, ce qu'elle ne montre pas",
      ["Ce que compte le chiffre de 285 000 : les victimes enregistrées par la police et la gendarmerie.", "Que la plupart des victimes ne portent pas plainte : 13 % seulement, selon l'enquête.", "Qu'une hausse du chiffre peut venir de plus de violences, ou de plus de victimes qui parlent."],
      ["Si les violences conjugales augmentent vraiment : le chiffre ne permet pas de le dire.", "Combien il y a de victimes en tout.", "Ce qui fait parler davantage les victimes."],
      "Elle montre", "Elle ne montre pas"),
     liste_sources([
       f'<strong>Ministère de l\'Intérieur, service statistique (SSMSI)</strong>, « Violences conjugales enregistrées par les services de sécurité : nouvelle hausse de 5 % en 2025 », <em>Interstats Info rapide</em>, 5 novembre 2026. Les 285 000 victimes, la hausse de 5 %, la part de femmes, la hausse moyenne depuis 2016, les faits antérieurs, et les 13 % de plaintes tirés de l\'enquête VRS 2025. Accès libre. {a("ssmsi")}',
     ]),
     f'''<h3>Les bases de données utilisées</h3>

  <ul>
    <li><strong>Les procédures enregistrées par la police et la gendarmerie</strong>, que le SSMSI compte chaque année. Elles ne voient que les faits portés à leur connaissance.</li>
    <li><strong>L'enquête Vécu et ressenti en matière de sécurité (VRS)</strong>, menée par le SSMSI auprès d'un échantillon de la population : elle compte aussi les victimes qui ne sont jamais allées voir la police.</li>
  </ul>

  ''' + tableau([
       ["Victimes de violences conjugales enregistrées, 2025", "285 000", F_V["victimes"]],
       ["Hausse en un an", "+ 5 %", F_V["victimes"]],
       ["Part de femmes", "84 %", F_V["victimes"]],
       ["Hausse moyenne par an depuis 2016", "+ 9,6 %", F_V["hausse"]],
       ["Victimes qui signalent des faits antérieurs à 2025", "31 %", F_V["anterieurs"]],
       ["Victimes qui disent avoir porté plainte (enquête VRS 2025)", "13 %", F_V["plainte"]],
     ]),
     rel_violences())

# ---- 9. Tribunaux spécialisés
# Chiffres : García-Hombrados, Martínez-Matute et Villa, Journal of Public Economics, 2024.
# Tableau 2 (districts en 2005) et tableau 4, colonne 2 (spécification préférée des auteurs : Sun et Abraham, pondération par score de propension).
TRIB = dict(
    plaintes=121.533, plaintes_se=47.361, plaintes_moy=426.807,
    delai_bas=-39.873, delai_bas_se=9.598, delai_haut=-69.189, delai_moy=104.804,
    homicides=0.014, homicides_se=0.049, homicides_moy=0.189,
)
def _ic(coef, se, moy):
    """Effet et intervalle de confiance à 95 %, en % de la moyenne des districts avec tribunal."""
    return 100 * coef / moy, 100 * (coef - 1.96 * se) / moy, 100 * (coef + 1.96 * se) / moy

def frise_trib():
    rows = [("2004", "Espagne : une loi contre les violences de genre", "crée des tribunaux spécialisés", False),
            ("2005", "Les 16 premiers tribunaux ouvrent", "surtout dans les grandes villes", False),
            ("ensuite", "60 autres districts en ouvrent un", "chacun à sa date : c'est ce que l'étude compare", False),
            ("2024", "76 districts sur 431 en ont un", "53 % des Espagnols vivent dans l'un d'eux", False),
            ("2026", "France : la loi intégrale, adoptée le 13 octobre", "crée un tribunal spécialisé, comme en Espagne", True)]
    b = [f'<line x1="150" y1="40" x2="150" y2="{40 + 64 * (len(rows) - 1)}" stroke="{ENCRE}" stroke-width="2"/>']
    for i, (an, l1, l2, jaune) in enumerate(rows):
        y = 40 + 64 * i
        b.append(texte(128, y + 6, an, 17, anchor="end", cls="mono", gras=True))
        b.append(f'<circle cx="150" cy="{y}" r="9" fill="{JAUNE if jaune else ENCRE}" stroke="{ENCRE}" stroke-width="2"/>')
        b.append(texte(174, y + 1, l1, 17, anchor="start", gras=True))
        b.append(texte(174, y + 22, l2, 15, anchor="start", cls="gris"))
    return svg("v3", "Frise : 2004, loi espagnole ; 2005, 16 premiers tribunaux spécialisés ; ensuite 60 autres districts ; en 2024, 76 districts sur 431, 53 % des Espagnols ; 13 octobre 2026, la loi intégrale française crée un tribunal spécialisé.",
               640, 40 + 64 * (len(rows) - 1) + 40, "".join(b))

def grille_trib():
    cols, cell, gap = 31, 14, 2
    x0 = (640 - cols * (cell + gap)) // 2
    b = []
    for i in range(431):
        r, c = divmod(i, cols)
        x, y = x0 + c * (cell + gap), 20 + r * (cell + gap)
        if i < 16:   b.append(f'<rect x="{x}" y="{y}" width="{cell}" height="{cell}" fill="{ENCRE}"/>')
        elif i < 76: b.append(f'<rect x="{x}" y="{y}" width="{cell}" height="{cell}" fill="{JAUNE}" stroke="{ENCRE}" stroke-width="1"/>')
        else:        b.append(f'<rect x="{x}" y="{y}" width="{cell}" height="{cell}" fill="{ENCRE}" fill-opacity="0.12"/>')
    yl = 20 + 14 * (cell + gap) + 30
    for k, (style, t1, t2) in enumerate([
            (f'fill="{JAUNE}" stroke="{ENCRE}"', "60 districts ouvrent un tribunal après 2005", "ceux que l'étude suit"),
            (f'fill="{ENCRE}" fill-opacity="0.12"', "355 districts n'en ont pas", "ceux auxquels on les compare"),
            (f'fill="{ENCRE}"', "16 districts dès 2005", "laissés de côté : pas de données avant l'ouverture")]):
        y = yl + k * 48
        b.append(f'<rect x="{x0}" y="{y - 15}" width="20" height="20" {style}/>')
        b.append(texte(x0 + 32, y, t1, 16, anchor="start", gras=True))
        b.append(texte(x0 + 32, y + 19, t2, 14, anchor="start", cls="gris"))
    return svg("v4", "Les 431 districts judiciaires espagnols, un carré chacun : 60 ouvrent un tribunal spécialisé après 2005 et sont suivis par l'étude ; 355 n'en ont pas et servent de comparaison ; 16 en ont un dès 2005 et sont laissés de côté.",
               640, yl + 2 * 48 + 36, "".join(b))

def plaintes_trib():
    moy, eff = TRIB["plaintes_moy"], TRIB["plaintes"]
    X = lambda v: 40 + v / 600 * 560
    b = []
    for t in (0, 100, 200, 300, 400, 500, 600):
        b.append(f'<line x1="{X(t):.1f}" y1="40" x2="{X(t):.1f}" y2="130" stroke="{GRISCLAIR}"/>' + texte(round(X(t), 1), 150, str(t), 13, cls="gris"))
    b.append(f'<rect x="{X(0):.1f}" y="60" width="{X(moy) - X(0):.1f}" height="54" fill="{ENCRE}"/>')
    b.append(f'<rect x="{X(moy):.1f}" y="60" width="{X(moy + eff) - X(moy):.1f}" height="54" fill="{JAUNE}" stroke="{ENCRE}"/>')
    b.append(texte(round((X(0) + X(moy)) / 2, 1), 93, f"{fr(moy)} en moyenne", 17, cls="blanc", gras=True))
    b.append(texte(round((X(moy) + X(moy + eff)) / 2, 1), 93, f"+ {fr(eff)}", 17, gras=True))
    b.append(texte(round((X(moy) + X(moy + eff)) / 2, 1), 40, "avec le tribunal : + 28 %", 15, gras=True))
    b.append(texte(320, 175, "violences conjugales signalées à la justice, par an, pour 100 000 habitants", 13, cls="gris"))
    return svg("v5", f"Dans les districts avec tribunal spécialisé, {fr(moy)} violences conjugales signalées à la justice par an pour 100 000 habitants en moyenne ; l'ouverture du tribunal en ajoute {fr(eff)}, soit 28 % de plus.", 640, 190, "".join(b))

def delai_trib():
    return barres_h("v6", "Délai moyen de traitement d'une affaire dans ces districts : 105 jours. Le tribunal spécialisé le réduit de 40 à 69 jours selon le calcul, soit 38 à 66 %.",
        [("Délai moyen", round(TRIB["delai_moy"]), f"{fr(TRIB['delai_moy'])} jours", False),
         ("Jours gagnés\n(calcul prudent)", -TRIB["delai_bas"], f"{fr(-TRIB['delai_bas'])} jours : − 38 %", True),
         ("Jours gagnés\n(autre calcul)", -TRIB["delai_haut"], f"{fr(-TRIB['delai_haut'])} jours : − 66 %", True)],
        120, [0, 30, 60, 90, 120], str, "jours", label_w=150)

def intervalles_trib():
    rows = [("Plaintes", *_ic(TRIB["plaintes"], TRIB["plaintes_se"], TRIB["plaintes_moy"]), "hausse nette"),
            ("Délai", *_ic(TRIB["delai_bas"], TRIB["delai_bas_se"], TRIB["delai_moy"]), "baisse nette"),
            ("Homicides", *_ic(TRIB["homicides"], TRIB["homicides_se"], TRIB["homicides_moy"]), "on ne peut pas conclure")]
    X = lambda v: 130 + (v + 60) / 120 * 340
    b = [f'<rect x="{X(-60):.1f}" y="30" width="{X(60) - X(-60):.1f}" height="200" fill="{BLANC}" fill-opacity="0.5"/>']
    for t in (-60, -30, 0, 30, 60):
        b.append(f'<line x1="{X(t):.1f}" y1="30" x2="{X(t):.1f}" y2="230" stroke="{ENCRE if t == 0 else GRISCLAIR}" stroke-width="{2 if t == 0 else 1}"/>')
        b.append(texte(round(X(t), 1), 250, ("+ " if t > 0 else "− " if t < 0 else "") + f"{abs(t)} %", 13, cls="gris"))
    b.append(texte(round(X(0), 1), 20, "aucun effet", 13, cls="gris", gras=True))
    for i, (lab, p, lo, hi, verdict) in enumerate(rows):
        y = 70 + i * 62
        net = lo > 0 or hi < 0
        b.append(texte(118, y + 6, lab, 16, anchor="end", gras=True))
        b.append(f'<line x1="{X(lo):.1f}" y1="{y}" x2="{X(hi):.1f}" y2="{y}" stroke="{ENCRE}" stroke-width="10" stroke-opacity="{1 if net else 0.25}"/>')
        b.append(f'<circle cx="{X(p):.1f}" cy="{y}" r="9" fill="{JAUNE if net else BLANC}" stroke="{ENCRE}" stroke-width="2"/>')
        b.append(texte(482, y + 6, verdict, 14, anchor="start", gras=net))
    b.append(texte(300, 272, "effet du tribunal, avec sa marge d'erreur (intervalle de confiance à 95 %)", 13, cls="gris"))
    return svg("v7", "Effet du tribunal spécialisé et marge d'erreur : plaintes + 28 % (de + 7 à + 50 %), délai − 38 % (de − 56 à − 20 %), homicides + 7 % (de − 43 à + 58 %). Les deux premières marges ne touchent pas le zéro : l'effet est net. Celle des homicides le traverse : on ne peut pas conclure.",
               640, 285, "".join(b))

page("tribunaux-specialises.html", "Tribunaux spécialisés dans les violences intrafamiliales : ce que l'Espagne a vu",
     "La loi intégrale crée un tribunal des violences sexuelles et intrafamiliales. En Espagne, les tribunaux spécialisés ont fait monter les plaintes et accéléré les jugements, sans mieux protéger des violences les plus graves. Résumé, schémas et sources de la vidéo de Hanna Bony.",
     "Violences sexistes et sexuelles · sortie le lundi 7 décembre",
     "",
     "sortie le lundi 7 décembre 2026 · carrousel le mardi 8 décembre · script relu et validé par Daniel Pérez-Parra (IRD)",
     [("La question", "La loi intégrale crée un tribunal spécialisé pour les violences sexuelles et intrafamiliales. L'Espagne en a depuis vingt ans : qu'est-ce que ça a changé ?"),
      ("La réponse", "Plus de plaintes, jugées plus vite. Pas plus de protection, du moins en Espagne."),
      ("Résumé", "La loi intégrale, adoptée par l'Assemblée nationale le 13 octobre 2026 et en cours d'examen au Sénat, crée un tribunal des violences sexuelles et intrafamiliales. L'Espagne a des tribunaux spécialisés depuis vingt ans, ouverts petit à petit, district par district. Des économistes ont comparé les districts qui en avaient un à ceux qui n'en avaient pas encore. Là où le tribunal ouvre, les plaintes augmentent de 28 %, sans que la justice en abandonne davantage : ce ne sont pas de fausses plaintes. Les affaires sont aussi jugées beaucoup plus vite : de 38 à 66 % de délai en moins selon l'article publié. Mais sur la protection des victimes, l'étude ne voit pas de changement : pas plus d'ordonnances de protection, pas moins de violences graves, et pas d'effet net sur les homicides. La vidéo se termine par le 3919."),
      ("Avec", HB),
      ("Relecture scientifique", f'Script relu et validé par {DPP}'),
      ("Source principale", f'<span class="crochet long">{a("garcia2024", "García-Hombrados, Martínez-Matute et Villa, Journal of Public Economics, 2024")}</span>'),
      ("La limite", "Une seule étude, dans un seul pays. Elle ne mesure pas les condamnations, faute de données affaire par affaire. Et la justice française n'est pas la justice espagnole."),
      ("Thème", '<a href="violences.html">Violences sexistes et sexuelles</a>'),
      ("Écoute", "3919, Violences Femmes Info : gratuit, anonyme, jour et nuit")],
     f'''<p class="chapeau">Le texte adopté par l'Assemblée nationale le 13 octobre 2026 crée un « tribunal des violences sexuelles et intrafamiliales ». Pour savoir ce qu'on peut en attendre, on peut regarder un pays qui l'a fait avant nous : l'Espagne.</p>

  <figure class="figure">
    {frise_trib()}
    <figcaption>Vingt ans d'avance : l'Espagne a créé ses tribunaux spécialisés en 2004.<span class="src">[García-Hombrados, Martínez-Matute et Villa, 2024, section 2 · Assemblée nationale, texte adopté n° 356]</span></figcaption>
  </figure>

  <h3>Une expérience grandeur nature</h3>

  <p>Les tribunaux n'ont pas ouvert partout le même jour. Ce calendrier permet une comparaison : à un moment donné, certains districts ont déjà leur tribunal, d'autres pas encore. Si les plaintes montent là où le tribunal ouvre, et pas ailleurs, c'est le tribunal qui fait la différence.</p>

  <figure class="figure">
    {grille_trib()}
    <figcaption>Les 431 districts judiciaires d'Espagne, un carré chacun. L'étude suit les 60 jaunes avant et après l'ouverture de leur tribunal, et les compare aux 355 qui n'en ont pas.<span class="src">[García-Hombrados, Martínez-Matute et Villa, 2024, section 4 et tableau 2]</span></figcaption>
  </figure>

  <h3>Plus de plaintes, jugées plus vite</h3>

  <figure class="figure">
    {plaintes_trib()}
    <figcaption>Là où le tribunal ouvre, la justice enregistre 122 violences conjugales de plus par an pour 100 000 habitants : 28 % de plus que la moyenne de ces districts. La hausse vient surtout des violences « modérées », sans doute celles qu'on signale le moins.<span class="src">[García-Hombrados, Martínez-Matute et Villa, 2024, tableau 4, colonne 2, et tableau 3]</span></figcaption>
  </figure>

  <p>Ce ne sont pas de fausses plaintes : la part des affaires classées sans suite ne bouge pas. Ce n'est pas non plus qu'il y a plus de violences : les enquêtes auprès des femmes ne montrent pas de hausse. Ce sont des victimes qui parlent davantage.</p>

  <figure class="figure">
    {delai_trib()}
    <figcaption>Les affaires sont traitées en moyenne en 105 jours dans ces districts. Le tribunal fait gagner 40 à 69 jours selon le calcul, soit 38 à 66 % du délai.<span class="src">[García-Hombrados, Martínez-Matute et Villa, 2024, tableau 4, colonnes 1 et 2]</span></figcaption>
  </figure>

  <h3>Et la protection des victimes ?</h3>

  <p>C'est là que l'étude ne voit rien. Pas plus d'ordonnances de protection, pas moins de femmes hospitalisées après des violences. Pour les homicides, c'est plus subtil : ils sont heureusement rares, et l'estimation est trop imprécise pour conclure dans un sens ou dans l'autre.</p>

  <figure class="figure">
    {intervalles_trib()}
    <figcaption>Chaque barre montre la marge d'erreur de l'estimation. Pour les plaintes et le délai, elle reste d'un seul côté du zéro : l'effet est net. Pour les homicides, elle va de − 43 % à + 58 % : le tribunal peut les avoir fait baisser, monter, ou rien du tout.<span class="src">[García-Hombrados, Martínez-Matute et Villa, 2024, tableau 4, colonne 2 · nos calculs : estimation ± 1,96 écart-type, en % de la moyenne]</span></figcaption>
  </figure>

  <p>Un tribunal spécialisé change la façon dont la justice traite les affaires ; il ne suffit pas, à lui seul, à mieux protéger. Du moins en Espagne, et dans les années étudiées.</p>

  {DIFF_TRIB}

  {ECOUTE}''',
     ("Ce qu'elle montre, ce qu'elle ne montre pas",
      ["Qu'en Espagne, les tribunaux spécialisés ont fait monter les plaintes de 28 %.", "Qu'ils ont réduit fortement le délai de jugement, de 38 à 66 %.", "Qu'ils n'ont changé ni les ordonnances de protection, ni les violences graves ; pour les homicides, pas d'effet net."],
      ["Ce que fera le tribunal français : il n'existe pas encore, et le système judiciaire est différent.", "Si les auteurs sont plus souvent condamnés : l'étude ne le mesure pas.", "S'il faut voter la loi intégrale."],
      "Elle montre", "Elle ne montre pas"),
     liste_sources(SOURCES_TRIB),
     '<p>Tous les chiffres des graphiques, et le calcul des marges d\'erreur : <a href="../donnees/tribunaux-espagne.csv">tribunaux-espagne.csv</a>.</p>\n\n  ' + tableau([
       ["Districts judiciaires en Espagne / avec un tribunal spécialisé", "431 / 76", "article publié, section 2"],
       ["Districts suivis / districts de comparaison", "60 / 355", "article publié, tableau 2"],
       ["Violences conjugales signalées, pour 100 000 habitants par an (moyenne des districts avec tribunal)", "427", "article publié, tableau 4"],
       ["Hausse des plaintes là où le tribunal ouvre", "+ 28 %", F_V["plaintes"]],
       ["Baisse du délai de jugement", "− 38 à − 66 %", F_V["delai"]],
       ["Ordonnances de protection, violences graves, homicides", "pas de changement", F_V["protection"]],
       ["Période étudiée", "2005-2018", F_V["periode"]],
       ["Adoption de la loi intégrale par l'Assemblée nationale", "13 octobre 2026", F_V["loi"]],
     ]),
     rel_violences())

# ---- 10. Le loyer et les violences
chaine = svg("v5", "Le mécanisme décrit par l'étude : l'encadrement des loyers fait baisser le loyer, donc les tensions d'argent dans le couple, donc les violences.", 640, 150,
    boite(10, 35, 190, 80, [("Loyer encadré", True), ("San Francisco, 1994", False)], "noir") + fleche(204, 75, 226, 75) +
    boite(230, 35, 190, 80, [("Moins de tensions", True), ("d'argent dans le couple", False)], "noir") + fleche(424, 75, 446, 75) +
    boite(450, 35, 180, 80, [("Moins de", True), ("violences", True)], "jaune") +
    texte(320, 142, "le mécanisme avancé par l'étude", 13, cls="gris"))
hosp = barres_h("v6", "Effet de l'encadrement des loyers à San Francisco, dans le quartier moyen : environ 10 % de femmes hospitalisées après une agression en moins ; pas d'effet chez les hommes.",
    [("Femmes", 10, "environ − 10 %", True), ("Hommes", 0.25, "pas d'effet", False)],
    15, [0, 5, 10, 15], lambda v: "0" if v == 0 else f"− {v} %", "baisse des hospitalisations après une agression, quartier moyen", label_w=120)

page("loyer-et-violences.html", "Le loyer protège-t-il des violences conjugales ?",
     "À San Francisco, l'encadrement des loyers de 1994 a été suivi d'une baisse d'environ 10 % des hospitalisations de femmes après une agression : quand le loyer pèse moins, il y a moins de tensions d'argent dans le couple, et moins de violences. Résumé, graphiques et sources de la vidéo de Hanna Bony.",
     "Violences sexistes et sexuelles · bientôt",
     "",
     "bientôt · script relu et validé par Daniel Pérez-Parra (IRD) · pas encore tournée",
     [("La question", "Est-ce qu'un loyer moins cher peut faire reculer les violences conjugales ?"),
      ("La réponse", "À San Francisco, oui : quand le loyer pèse moins, il y a moins de tensions d'argent dans le couple, et moins de violences. C'est une seule ville, et une seule étude."),
      ("Résumé", "En 1994, les habitants de San Francisco votent pour encadrer les loyers des petits immeubles anciens : le propriétaire ne peut plus augmenter le loyer comme il veut. Une étude publiée en 2026 compare les quartiers où beaucoup de logements sont concernés à ceux où il y en a peu, et compte les femmes hospitalisées après une agression. Dans les quartiers concernés, ce nombre baisse d'environ 10 % en moyenne ; chez les hommes, rien ne bouge. L'hôpital ne dit pas qui a frappé, mais pour les femmes, d'autres travaux montrent que la grande majorité des agressions sont le fait du conjoint. Protéger les victimes, c'est les aider à partir ; mais pas seulement. D'après l'étude, quand le loyer pèse moins, il y a moins de tensions d'argent dans le couple, et moins de violences. C'est une seule ville, et une seule étude : il reste du travail à faire. La vidéo se termine par le 3919."),
      ("Avec", HB),
      ("Relecture scientifique", f'Script relu et validé par {DPP}'),
      ("Source principale", f'<span class="crochet long">{a("geddes_holz", "Geddes et Holz, Journal of Health Economics, 2026")}</span>'),
      ("La limite", "Une seule ville et une seule étude. Les hospitalisations ne comptent que les agressions les plus graves, et ne disent pas qui est l'agresseur. Et l'encadrement de San Francisco n'est pas celui des villes françaises."),
      ("Thème", '<a href="violences.html">Violences sexistes et sexuelles</a>'),
      ("Écoute", "3919, Violences Femmes Info : gratuit, anonyme, jour et nuit")],
     f'''<p class="chapeau">Le lien entre un loyer et des violences conjugales ne saute pas aux yeux. Une étude a pourtant trouvé que, dans une ville, une règle sur les loyers a été suivie d'une baisse des agressions contre les femmes.</p>

  <p><strong>San Francisco, 1994.</strong> Par un vote, les habitants étendent l'encadrement des loyers aux petits immeubles anciens, de deux à quatre logements construits avant 1980. Pour les locataires de ces immeubles, le loyer ne peut plus grimper comme le propriétaire le veut. Certains quartiers comptent beaucoup de ces immeubles, d'autres très peu : l'étude compare les uns aux autres, avant et après 1994.</p>

  <figure class="figure">
    {hosp}
    <figcaption>Dans un quartier (l'étude raisonne par code postal) qui compte le nombre moyen de logements nouvellement encadrés, les hospitalisations de femmes après une agression baissent d'environ 10 %. Chez les hommes, aucun effet.<span class="src">[Geddes et Holz, Journal of Health Economics, 2026]</span></figcaption>
  </figure>

  <p>L'hôpital enregistre l'agression, pas l'agresseur. Mais pour les femmes, une autre étude, celle d'Anna Aizer (2010), estime que les trois quarts des violences contre les femmes sont le fait d'un partenaire ; et l'absence d'effet chez les hommes va dans le même sens.</p>

  <figure class="figure">
    {chaine}
    <figcaption>Ce que l'étude avance : un loyer qui pèse moins, c'est moins de problèmes d'argent dans le couple, et moins de violences.<span class="src">[Geddes et Holz · schéma]</span></figcaption>
  </figure>

  <p>Ce n'est pas l'explication qui vient d'abord à l'esprit. On pourrait penser qu'un loyer plus bas aide une victime à partir. L'étude dit autre chose : les violences baissent parce que le couple a moins de difficultés d'argent. Elle note même qu'un loyer encadré peut retenir une victime, qui perdrait son loyer bas en partant. D'où la phrase de la vidéo : protéger les victimes, c'est les aider à partir, mais pas seulement.</p>

  {DIFF_LOYER}

  {ECOUTE}''',
     ("Ce qu'elle montre, ce qu'elle ne montre pas",
      ["Qu'à San Francisco, l'encadrement des loyers de 1994 a été suivi de moins d'hospitalisations de femmes après une agression.", "Qu'il n'y a pas eu d'effet chez les hommes.", "Que l'étude l'explique par moins de tensions d'argent dans le couple."],
      ["Que l'encadrement des loyers en France aurait le même effet : la règle n'est pas la même.", "Que les victimes partent plus tôt : ce n'est pas ce que l'étude trouve.", "Ce qui se passe pour les violences qui ne mènent pas à l'hôpital."],
      "Elle montre", "Elle ne montre pas"),
     liste_sources(SOURCES_LOYER),
     tableau([
       ["Mécanisme : moins de tensions d'argent dans le couple", "plutôt que : partir plus facilement", "lu dans la version de 2022, qui conclut que ses résultats vont plutôt dans ce sens ; le résumé de l'article publié présente les deux hypothèses"],
       ["Immeubles concernés par l'encadrement de 1994", "2 à 4 logements, construits avant 1980", F_V["geddes"]],
       ["Femmes hospitalisées après une agression, quartier moyen", "environ − 10 %", F_V["geddes"]],
       ["Hommes hospitalisés après une agression", "pas d'effet", F_V["geddes"]],
       ["Part des violences contre les femmes commises par un partenaire", "3 sur 4", F_V["aizer"]],
     ]),
     rel_violences())

# =====================================================================================
# 11-12. Vidéos prêtes ajoutées le 1er décembre 2026 : million/milliard, graphique (Hanna).
# La page de l'épisode 1 sur la corruption (videos/corruption-definition.html) est écrite à la main par Andrea : ne pas la générer ici.
AR = '<span class="cartouche">Andrea Rouchon · Doctorant en économie · Université Gustave Eiffel</span>'
def rel_simple(nom, chercheur="du chercheur"):
    return [("Écriture du script", nom, "fait"), ("Tournage et montage", "comité", "fait"),
            (f"Accord {chercheur} sur la version montée", nom, "fait")]
PRETE = "bientôt · vidéo tournée et montée"

# ---- 11. Un million, un milliard
cote = 316  # un carré de 316 de côté a une surface environ mille fois celle d'un carré de 10
carres = svg("mm1", "Un petit carré et un grand carré dont la surface est mille fois plus grande : un million à côté d'un milliard.", 640, 360,
    f'<rect x="40" y="{20+cote-10}" width="10" height="10" fill="{ENCRE}"/>' +
    texte(45, 20 + cote + 22, "un million", 14, gras=True) +
    f'<rect x="290" y="20" width="{cote}" height="{cote}" fill="{JAUNE}" stroke="{ENCRE}" stroke-width="2"/>' +
    texte(290 + cote / 2, 20 + cote / 2, "un milliard", 20, gras=True) +
    texte(290 + cote / 2, 20 + cote / 2 + 24, "mille fois plus", 14) +
    texte(150, 120, "même surface", 13, cls="gris") + texte(150, 138, "que mille petits carrés", 13, cls="gris") +
    fleche(150, 150, 60, 300, 2))
mm_tuiles = '''<div class="tuiles">
    <div class="tuile"><div class="chiffre">1 000 km</div><p class="quoi">un million de mètres</p><p>À peu près la France du nord au sud : 973 km à vol d'oiseau.</p></div>
    <div class="tuile jaune"><div class="chiffre">1 million de km</div><p class="quoi">un milliard de mètres</p><p>2,6 fois la distance moyenne entre la Terre et la Lune.</p></div>
    <div class="tuile"><div class="chiffre">2,7 ans</div><p class="quoi">pour un million</p><p>à mille euros par jour : mille jours.</p></div>
    <div class="tuile jaune"><div class="chiffre">2 738 ans</div><p class="quoi">pour un milliard</p><p>à mille euros par jour : un million de jours.</p></div>
  </div>'''
par_hab = barres_h("mm2", "Ramenés aux 69,1 millions d'habitants : 54 milliards d'euros font 781 euros par habitant, 54 millions d'euros font 78 centimes.",
    [("54 milliards €", 781, "781 € par habitant", True), ("54 millions €", 0.78, "0,78 €", False)],
    1000, [0, 250, 500, 750, 1000], lambda v: f"{v} €", "euros par habitant, population au 1er janvier 2026", label_w=150)

page("un-million-un-milliard.html", "Un million, un milliard",
     "Entre un million et un milliard, tout est multiplié par mille : de la France à la Lune, de trois ans à 2 700 ans, et les 54 milliards du budget 2027 ramenés à 780 euros par habitant. Résumé, graphiques et calculs de la vidéo de Hanna Bony.",
     "Comprendre les chiffres · bientôt",
     "",
     PRETE,
     [("La question", "Budget 2027 : le gouvernement cherche 54 milliards. C'est beaucoup ?"),
      ("La réponse", "Pour le savoir, il faut d'abord voir ce qu'est un milliard : mille fois un million. Ramenés à chaque habitant, 54 milliards font 780 euros ; 54 millions feraient 78 centimes."),
      ("Résumé", "Un million et un milliard, ça sonne pareil, mais ça n'a rien à voir. Un million de mètres, c'est la France du nord au sud ; un milliard de mètres, plus de deux fois la distance de la Terre à la Lune. À mille euros par jour, on est millionnaire en moins de trois ans ; pour être milliardaire, il faut 2 700 ans. Le budget 2027 cherche 54 milliards : divisés par les 69 millions d'habitants, ça fait 780 euros chacun. 54 millions, ce serait 78 centimes. La prochaine fois, écoutez bien duquel des deux on vous parle."),
      ("Avec", HB),
      ("Source principale", f'<span class="crochet long">{a("plf2027", "Projet de loi de finances pour 2027")}</span> <span class="crochet long">{a("insee_bilan_2025", "Insee, bilan démographique 2025")}</span>'),
      ("La limite", "Diviser par le nombre d'habitants donne un ordre de grandeur, pas ce que chacun paiera : les économies ne pèsent pas de la même façon sur tout le monde."),
      ("Thème", '<a href="comprendre-les-chiffres.html">Comprendre les chiffres</a>')],
     f'''<p class="chapeau">Un million, un milliard : une lettre de différence à l'oral, et un facteur mille dans la réalité. Quand un chiffre de budget passe à la radio, c'est la première chose à écouter.</p>

  <figure class="figure">
    {carres}
    <figcaption>Le grand carré a une surface mille fois plus grande que le petit : c'est l'écart entre un million et un milliard.<span class="src">[schéma]</span></figcaption>
  </figure>

  <p>Pour le sentir, la vidéo met le million et le milliard côte à côte, trois fois : en mètres, en jours, puis en euros.</p>

  {mm_tuiles}

  <figure class="figure">
    {par_hab}
    <figcaption>Ramenés à chaque habitant, 54 milliards d'euros font 781 euros ; 54 millions d'euros, 78 centimes. La barre des 54 millions est trop petite pour se voir.<span class="src">[Projet de loi de finances pour 2027 · Insee, 69,1 millions d'habitants au 1er janvier 2026 · notre calcul]</span></figcaption>
  </figure>

  <p>Ce calcul ne dit pas si 54 milliards, c'est trop ou pas assez, ni qui les paiera : il donne un ordre de grandeur, pour savoir de quoi on parle.</p>''',
     ("Ce qu'elle montre, ce qu'elle ne montre pas",
      ["Qu'un milliard, c'est mille millions.", "Ce que ça donne en distance, en temps et en euros par habitant.", "Que 54 milliards, c'est environ 780 euros par habitant."],
      ["Si ces économies sont justifiées, ni où elles seront faites.", "Ce que chacun paiera vraiment : le partage n'est pas le même pour tous.", "Comment se compare le budget 2027 aux budgets précédents."],
      "Elle montre", "Elle ne montre pas"),
     liste_sources([
       f'<strong>Ministère de l\'Économie et des Finances</strong>, présentation du projet de loi de finances pour 2027 : 54 milliards d\'euros d\'économies. {a("plf2027")}',
       f'<strong>Insee</strong>, « Bilan démographique 2025 », <em>Insee Première</em> n° 2087, janvier 2026 : 69,1 millions d\'habitants au 1er janvier 2026. Accès libre. {a("insee_bilan_2025")}',
     ]),
     f'''<p>Tous les calculs de la vidéo tiennent en quelques divisions. Les voici, avec leur source.</p>

  <ul>
    <li><a href="../donnees/million-milliard.csv" download>million-milliard.csv</a> : chaque calcul, ses données et sa source.</li>
  </ul>

  {tableau([
       ["Économies cherchées par le budget 2027", "54 milliards €", verif("budget")],
       ["Population de la France au 1er janvier 2026", "69,1 millions", "vérifié dans la source le 1er décembre 2026 : Insee Première n° 2087"],
       ["54 milliards par habitant", "781 €", "calcul : 54 000 000 000 ÷ 69 100 000 ; la vidéo arrondit à 780 €"],
       ["54 millions par habitant", "0,78 €", "calcul : 54 000 000 ÷ 69 100 000"],
       ["France métropolitaine du nord au sud", "973 km", "notre calcul, à vol d'oiseau, entre Bray-Dunes (Nord) et le Puig de Comanegra à Lamanère (Pyrénées-Orientales), Corse exclue"],
       ["Distance moyenne de la Terre à la Lune", "384 400 km", "valeur de référence ; un milliard de mètres (un million de km) en fait 2,6 fois"],
       ["Mille euros par jour : temps pour un million", "1 000 jours, 2,7 ans", "calcul"],
       ["Mille euros par jour : temps pour un milliard", "1 000 000 de jours, 2 738 ans", "calcul : 1 000 000 ÷ 365,25"],
     ])}''',
     rel_simple("Hanna Bony", "de la chercheuse"))

# ---- 12. Ce graphique dit-il la vérité ?
def deux_barres(uid, titre, bas, haut, lab):
    """Deux barres verticales, 7,8 % et 8,2 %, avec un axe qui part de `bas`."""
    x0, y0, y1 = 70, 230, 40      # axe : y0 = valeur bas, y1 = valeur haut
    Y = lambda v: y0 - (v - bas) / (haut - bas) * (y0 - y1)
    b = []
    ticks = [7.6, 7.8, 8.0, 8.2] if bas else [0, 2, 4, 6, 8]
    for t in ticks:
        b.append(f'<line x1="{x0}" y1="{Y(t):.1f}" x2="290" y2="{Y(t):.1f}" stroke="{GRISCLAIR}"/>')
        b.append(texte(x0 - 8, Y(t) + 5, (fr(t, 1) if bas else str(t)) + " %", 13, anchor="end", cls="gris"))
    for i, (v, an, j) in enumerate([(7.8, "2025", False), (8.2, "2026", True)]):
        x = 110 + i * 100
        b.append(f'<rect x="{x}" y="{Y(v):.1f}" width="60" height="{y0 - Y(v):.1f}" fill="{JAUNE if j else ENCRE}" stroke="{ENCRE}"/>')
        b.append(texte(x + 30, Y(v) - 8, fr(v, 1) + " %", 15, gras=True))
        b.append(texte(x + 30, y0 + 20, an, 13))
    b.append(texte(180, 280, lab, 13, cls="gris"))
    return svg(uid, titre, 320, 295, "".join(b))
g_coupe = deux_barres("g1", "Axe qui part de 7,6 % : la barre de 2026 paraît trois fois plus haute que celle de 2025.", 7.6, 8.3, "l'échelle part de 7,6 %")
g_zero = deux_barres("g2", "Axe qui part de 0 : les deux barres, 7,8 % et 8,2 %, font presque la même taille.", 0, 9, "l'échelle part de 0")
dix_ans = svg("g3", "Taux de chômage au troisième trimestre : environ 10 % en 2016, 7,8 % en 2025, 8,2 % en 2026. Sur un an il monte, sur dix ans il baisse.", 640, 230,
    "".join(f'<line x1="70" y1="{190 - (t - 6) * 35}" x2="610" y2="{190 - (t - 6) * 35}" stroke="{GRISCLAIR}"/>' + texte(62, 195 - (t - 6) * 35, f"{t} %", 13, anchor="end", cls="gris") for t in (6, 8, 10)) +
    "".join(f'<circle cx="{x}" cy="{190 - (v - 6) * 35:.1f}" r="8" fill="{JAUNE if j else ENCRE}" stroke="{ENCRE}"/>' + texte(x, 190 - (v - 6) * 35 - 16, lab, 14, gras=True) + texte(x, 215, an, 13)
            for x, v, lab, an, j in [(110, 10.0, "10,0 %", "2016", False), (520, 7.8, "7,8 %", "2025", False), (580, 8.2, "8,2 %", "2026", True)]) +
    texte(315, 40, "les années entre les deux ne sont pas montrées", 13, cls="gris"))

page("ce-graphique-dit-il-la-verite.html", "Ce graphique dit-il la vérité ?",
     "Avec les deux mêmes chiffres du chômage, 7,8 % et 8,2 %, on peut dessiner un graphique où il explose et un autre où il bouge à peine. Deux choses à regarder : d'où part l'échelle, et quelle durée il montre. Résumé, graphiques et sources de la vidéo de Hanna Bony.",
     "Comprendre les chiffres · bientôt",
     "",
     PRETE,
     [("La question", "Le chômage passe de 7,8 % à 8,2 % en un an. Est-ce qu'il explose ?"),
      ("La réponse", "Ça dépend du graphique qu'on vous montre. Avant de le croire, regardez deux choses : d'où part l'échelle, et quelle durée il montre."),
      ("Résumé", "Au troisième trimestre 2026, le chômage est à 8,2 % ; un an plus tôt, il était à 7,8 %. Avec ces deux chiffres, on peut dessiner deux graphiques. Sur le premier, la barre de 2026 est trois fois plus haute que celle de 2025 : on dirait que le chômage a triplé. Sur le second, les deux barres font presque la même taille. La seule différence, c'est l'échelle : sur le premier, elle part de 7,6 ; sur le second, de 0. Le vrai écart, c'est 0,4 point, soit 150 000 chômeurs de plus en un an : ce n'est pas rien, mais ce n'est pas trois fois plus. Autre piège, la durée : sur un an, le chômage monte ; dix ans plus tôt, il était autour de 10 %. Sur dix ans, il a baissé."),
      ("Avec", HB),
      ("Source principale", f'<span class="crochet long">{a("insee_chomage", "Insee, Informations rapides n° 270, 10 novembre 2026")}</span>'),
      ("La limite", "La vidéo ne dit pas si la hausse récente va durer, ni pourquoi le chômage monte : elle apprend à lire un graphique, pas à prévoir."),
      ("Thème", '<a href="comprendre-les-chiffres.html">Comprendre les chiffres</a> · voir aussi <a href="presentation-du-media.html">Présentation du média</a>, qui part de « le chômage explose »')],
     f'''<p class="chapeau">« Le chômage explose. » Avant de le croire, on peut regarder le graphique qui l'accompagne. Les deux graphiques ci-dessous montrent exactement les mêmes chiffres.</p>

  <div class="duo">
  <figure class="figure">
    {g_coupe}
    <figcaption>L'échelle part de 7,6 % : on ne voit que le sommet des barres, et 0,4 point paraît énorme.</figcaption>
  </figure>
  <figure class="figure">
    {g_zero}
    <figcaption>Mêmes chiffres, échelle à partir de 0 : les deux barres font presque la même taille.<span class="src">[Insee, Informations rapides n° 270]</span></figcaption>
  </figure>
  </div>

  <p>Un axe qui ne part pas de zéro n'est pas toujours un mensonge : il sert à voir de petites variations. Mais il faut le savoir en lisant. Ici, le vrai écart est de <strong>0,4 point</strong>, soit <strong>150 000 chômeurs de plus</strong> en un an, d'après l'Insee.</p>

  <figure class="figure">
    {dix_ans}
    <figcaption>Le deuxième piège, c'est la durée. Sur un an, le chômage monte ; sur dix ans, il baisse : il était à 10,0 % au troisième trimestre 2016.<span class="src">[Insee, Informations rapides du 17 novembre 2016 et du 10 novembre 2026]</span></figcaption>
  </figure>''',
     ("Ce qu'elle montre, ce qu'elle ne montre pas",
      ["Que les mêmes chiffres peuvent donner deux graphiques très différents.", "Qu'il faut regarder d'où part l'échelle, et quelle durée le graphique montre.", "Que le chômage a monté de 0,4 point en un an, et baissé sur dix ans."],
      ["Pourquoi le chômage monte depuis un an.", "S'il va continuer de monter.", "Qu'un axe qui ne part pas de zéro est toujours trompeur : il peut être utile, à condition de le voir."],
      "Elle montre", "Elle ne montre pas"),
     liste_sources([
       f'<strong>Insee</strong>, « Au troisième trimestre 2026, le taux de chômage s\'établit à 8,2 %, en hausse de 0,4 point sur un an », <em>Informations rapides</em> n° 270, 10 novembre 2026 : 8,2 %, + 0,4 point et + 150 000 chômeurs sur un an. Accès libre. {a("insee_chomage")}',
       f'<strong>Insee</strong>, « Le taux de chômage augmente de 0,1 point au troisième trimestre 2016 », <em>Informations rapides</em> n° 300, 17 novembre 2016 : 10,0 % en France. Accès libre. {a("insee_chomage_2016")}',
     ]),
     f'''{tableau([
       ["Taux de chômage, troisième trimestre 2026", "8,2 %", verif("chomage")],
       ["Taux de chômage, troisième trimestre 2025", "7,8 %", "vérifié dans la source le 1er décembre 2026 : 8,2 % − 0,4 point"],
       ["Chômeurs de plus en un an", "150 000", "vérifié dans la source le 1er décembre 2026 : Informations rapides n° 270"],
       ["Taux de chômage, troisième trimestre 2016", "10,0 %", "vérifié dans la source le 1er décembre 2026 : Informations rapides n° 300, France ; 9,7 % en France métropolitaine"],
       ["Hauteur des barres sur le premier graphique", "0,2 et 0,6 : trois fois plus", "calcul : 7,8 − 7,6 et 8,2 − 7,6"],
     ])}''',
     rel_simple("Hanna Bony", "de la chercheuse"))

# =====================================================================================
# 13. Peut-on mesurer la corruption ? (Andrea, corruption épisode 2)
# Tout vient du dossier Andrea/Video-2 (script, sources) et du montage Andrea/montage/corruption2-v1.
# Chiffres vérifiés le 13 décembre 2026 dans les PDF du dossier Sources.
AR_L = '<span class="cartouche"><a class="chercheur" href="https://www.linkedin.com/in/andrearouchon/">Andrea Rouchon</a> · Doctorant en économie · Université Gustave Eiffel</span>'

def echelle_ipc():
    """L'échelle de l'Indice de perception de la corruption, de 0 à 100, avec la France à 66."""
    x0, x1, y = 40, 600, 70
    X = lambda v: x0 + v / 100 * (x1 - x0)
    b = [f'<rect x="{x0}" y="{y}" width="{x1-x0}" height="22" fill="none" stroke="{ENCRE}" stroke-width="1.5"/>',
         f'<rect x="{x0}" y="{y}" width="{X(66)-x0:.1f}" height="22" fill="{JAUNE}" stroke="{ENCRE}" stroke-width="1.5"/>']
    for v in (0, 25, 50, 75, 100):
        b.append(f'<line x1="{X(v):.1f}" y1="{y+22}" x2="{X(v):.1f}" y2="{y+30}" stroke="{ENCRE}"/>' + texte(X(v), y + 46, str(v), 13, cls="gris"))
    b.append(fleche(X(66), 30, X(66), y - 4, 2))
    b.append(texte(X(66), 22, "France : 66", 16, gras=True))
    b.append(texte(x0, y + 72, "très corrompu", 14, anchor="start", gras=True))
    b.append(texte(x1, y + 72, "très propre", 14, anchor="end", gras=True))
    return svg("k1", "L'Indice de perception de la corruption va de 0, très corrompu, à 100, très propre. La France obtient 66 dans l'édition 2025.", 640, 160, "".join(b))

entreprises = barres_h("k2", "Ouganda, 1998 : sur 243 entreprises interrogées, 143 déclarent devoir verser des pots-de-vin, 33 disent que non, 67 ne répondent pas.",
    [("Doivent payer", 143, "143", True), ("Ne paient pas", 33, "33", False), ("Pas de réponse", 67, "67", False)],
    150, [0, 50, 100, 150], lambda v: str(v), "nombre d'entreprises, sur 243 interrogées", label_w=170)

ecoles = barres_h("k3", "Ouganda, 1991 à 1995 : sur 100 shillings de subvention envoyés par l'État, les écoles primaires en ont reçu 13 en moyenne.",
    [("Envoyé par l'État", 100, "100", False), ("Reçu par les écoles\nen moyenne", 13, "13", True)],
    100, [0, 25, 50, 75, 100], lambda v: str(v), "pour 100 shillings de subvention, 1991 à 1995", label_w=190)

routes = barres_h("k4", "Indonésie : sur 100 roupies de dépenses déclarées pour une route de village, environ 76 correspondent au coût estimé par les ingénieurs ; 24 restent inexpliquées.",
    [("Dépenses déclarées", 100, "100", False), ("Coût estimé\npar les ingénieurs", 76, "76", True)],
    100, [0, 25, 50, 75, 100], lambda v: str(v), "pour 100 roupies déclarées, moyenne des 608 villages", label_w=190)

panoplie = '''<div class="tuiles">
    <div class="tuile"><p class="quoi">1. Ce que les gens pensent</p><p>On demande à des experts et à des chefs d'entreprise <strong>à quel point la corruption leur paraît répandue</strong>. C'est l'Indice de perception de la corruption.</p></div>
    <div class="tuile"><p class="quoi">2. Ce que les gens ont vécu</p><p>On demande à des entreprises <strong>si elles ont dû verser des pots-de-vin</strong>, et combien.</p></div>
    <div class="tuile jaune"><p class="quoi">3. Deux comptes qui ne collent pas</p><p>On compare <strong>ce qui devait arriver</strong> avec <strong>ce qui est vraiment arrivé</strong> : l'argent envoyé et l'argent reçu.</p></div>
    <div class="tuile jaune"><p class="quoi">4. Mesurer soi-même</p><p>Quand il n'existe qu'un compte, on va <strong>estimer le coût réel sur le terrain</strong>, et on le compare à ce qui a été déclaré.</p></div>
  </div>'''

page("peut-on-mesurer-la-corruption.html", "Peut-on mesurer la corruption ?",
     "On ne mesure jamais la corruption en entier, mais on en mesure des traces : des avis, des pots-de-vin déclarés, de l'argent qui n'arrive pas, des routes qui coûtent moins que prévu. Résumé, explication en images et sources de la vidéo d'Andrea Rouchon.",
     "Corruption · épisode 2 · à paraître le dimanche 13 décembre",
     "",
     "à paraître le dimanche 13 décembre 2026",
     [("La question", "Comment peut-on noter quelque chose que ceux qui sont au courant cherchent à cacher ?"),
      ("La réponse", "On ne mesure jamais la corruption en entier : on en mesure des traces, avec des méthodes aussi variées que la corruption elle-même. Chaque méthode a ses limites."),
      ("Résumé", "La France obtient 66 sur 100 dans le classement mondial de la corruption de Transparency International. Mais la corruption se cache, et elle prend des formes très différentes : un pot-de-vin, une subvention qui n'arrive jamais, un chantier facturé plus cher qu'il n'a coûté. Pour en suivre les traces, les chercheurs ont toute une panoplie. Le classement, l'Indice de perception de la corruption, combine 13 sources où des experts et des chefs d'entreprise donnent leur avis : il compare 182 pays et territoires, mais ce sont des opinions, et une opinion peut changer pour d'autres raisons que la corruption. D'où des mesures plus directes : interroger des entreprises sur les pots-de-vin qu'elles versent (en Ouganda, 81 % de celles qui répondent disent devoir payer, mais plus d'une sur quatre ne répond pas) ; comparer l'argent envoyé par l'État à l'argent reçu par les écoles (13 % en moyenne) ; ou envoyer des ingénieurs mesurer ce qu'une route a vraiment coûté (24 % des dépenses restent inexpliquées)."),
      ("Avec", AR_L),
      ("Sources principales", f'<span class="crochet long"><a href="https://www.transparency.org/en/cpi/2025">Transparency International, Indice de perception de la corruption 2025</a></span> <span class="crochet long"><a href="https://doi.org/10.1146/annurev-economics-080511-110917">Olken et Pande, 2012, Annual Review of Economics</a></span>'),
      ("La limite", "Chaque exemple de la vidéo mesure une forme précise de corruption, dans un pays et à une époque donnés : aucun ne donne un chiffre global. La vidéo ne dit pas non plus pourquoi la corruption varie d'un pays à l'autre : c'est l'épisode 3."),
      ("Thème", '<a href="corruption.html">Corruption</a> · épisode 2 · avant : <a href="corruption-definition.html">la corruption, c\'est quoi ?</a>')],
     f'''<p class="chapeau">66 sur 100 : c'est la note de la France dans l'Indice de perception de la corruption 2025, publié par Transparency International <span class="crochet">Transparency International, février 2026</span>. Mais la corruption se fait en cachette. Comment peut-on noter quelque chose que ceux qui sont au courant cherchent à cacher ?</p>

  <figure class="figure">
    {echelle_ipc()}
    <figcaption>L'échelle du classement : 0 pour un secteur public perçu comme très corrompu, 100 pour un secteur public perçu comme très propre.<span class="src">[Transparency International, Indice de perception de la corruption 2025]</span></figcaption>
  </figure>

  <p>La difficulté, c'est aussi que la corruption prend des formes très variées : un pot-de-vin versé à un fonctionnaire, une subvention qui n'arrive jamais, un chantier facturé plus cher qu'il n'a coûté. Chacune laisse des traces différentes. Pour les suivre, les chercheurs n'ont pas une méthode, mais toute une panoplie. La vidéo en montre quatre.</p>

  {panoplie}

  <h3>1. Les avis : l'Indice de perception de la corruption</h3>

  <p>Le classement de Transparency International ne mesure pas la corruption elle-même, mais la façon dont elle est perçue. Il combine <strong>13 sources de 12 institutions</strong> : des enquêtes où des experts et des chefs d'entreprise disent à quel point le secteur public de chaque pays leur paraît corrompu. Un pays n'est classé que s'il apparaît dans au moins trois de ces sources.</p>

  <div class="tuiles">
    <div class="tuile jaune"><div class="chiffre">182</div><p class="quoi">pays et territoires</p><p>Sa force : on peut tous les comparer, avec la même échelle.</p></div>
    <div class="tuile"><div class="chiffre">2,0 → 1,7</div><p class="quoi">l'Indonésie, de 1998 à 1999</p><p>Sa limite : ce sont des opinions. Après la chute de la dictature de Soeharto en 1998, la note du pays baisse (sur une échelle de 0 à 10, à l'époque). Peut-être parce que la corruption a augmenté. Mais peut-être aussi parce que la presse, devenue libre, en parle davantage.</p></div>
  </div>

  <p>Olken et Pande, qui rapportent cet exemple, en tirent la conclusion de la vidéo : c'est pour ce genre de raisons que les économistes cherchent, quand c'est possible, des mesures plus directes.</p>

  <h3>2. Le vécu : demander aux entreprises</h3>

  <p>En 1998, une enquête lancée par la Banque mondiale et une fondation du secteur privé ougandais interroge des entreprises du pays. On ne leur demande plus ce qu'elles pensent de la corruption, mais si elles doivent verser des pots-de-vin.</p>

  <figure class="figure">
    {entreprises}
    <figcaption>143 entreprises sur les 176 qui ont répondu, soit 81 %, disent devoir verser des pots-de-vin. Mais 67 entreprises sur 243, plus d'une sur quatre, n'ont pas répondu à la question.<span class="src">[Svensson, 2003, Quarterly Journal of Economics · enquête ougandaise auprès des entreprises, 1998]</span></figcaption>
  </figure>

  <p>Celles qui se taisent sont peut-être celles qui paient le plus, ou celles qui ne paient pas : on ne le sait pas. Et ces enquêtes ne mesurent que les pots-de-vin, pas l'argent public détourné.</p>

  <h3>3. Deux comptes qui ne collent pas : la subvention des écoles</h3>

  <p>L'argent détourné laisse une autre trace : un écart entre ce qui devait arriver et ce qui est vraiment arrivé. En Ouganda, l'État verse aux écoles primaires une subvention par élève, pour leurs dépenses hors salaires. Deux économistes comparent ce que l'État a envoyé avec ce que les écoles ont reçu, d'après leurs propres comptes.</p>

  <figure class="figure">
    {ecoles}
    <figcaption>Entre 1991 et 1995, les écoles n'ont reçu en moyenne que 13 % de la subvention. La plupart n'ont rien reçu du tout.<span class="src">[Reinikka et Svensson, 2004, Quarterly Journal of Economics]</span></figcaption>
  </figure>

  <h3>4. Mesurer soi-même : les routes de village</h3>

  <p>Encore faut-il avoir deux comptes à comparer. Quand il n'y en a qu'un, il faut aller mesurer soi-même. Dans 608 villages indonésiens, l'économiste Benjamin Olken envoie des ingénieurs creuser des trous dans les routes qui viennent d'être construites, pour mesurer la quantité de matériaux vraiment utilisés. Avec les prix et les salaires relevés sur place, il estime ce que chaque route a réellement coûté, et le compare avec ce que le village a déclaré.</p>

  <figure class="figure">
    {routes}
    <figcaption>En moyenne, environ 24 % des dépenses déclarées ne correspondent à rien de ce que les ingénieurs ont trouvé.<span class="src">[Olken, 2007, Journal of Political Economy]</span></figcaption>
  </figure>

  <p>Alors, peut-on mesurer la corruption ? Oui, mais jamais en entier. On en mesure des traces, avec des méthodes aussi variées que la corruption elle-même, et chacune a des limites qu'il faut garder en tête. Reste une autre question : pourquoi la corruption semble-t-elle varier autant d'un pays à l'autre ? C'est le sujet de l'épisode 3.</p>''',
     ("Ce qu'elle montre, ce qu'elle ne montre pas",
      ["Que la corruption ne se mesure qu'à travers ses traces, avec des méthodes différentes selon sa forme.", "Que le classement de Transparency International mesure des perceptions, pas la corruption elle-même.", "Trois mesures plus directes, chacune avec sa limite : ce que déclarent les entreprises, l'argent qui n'arrive pas, le coût réel d'une route."],
      ["Combien il y a de corruption en France, ni dans le monde : aucun de ces exemples ne donne un chiffre global.", "Que les pays mal notés sont forcément plus corrompus que les autres.", "Pourquoi la corruption varie d'un pays à l'autre : c'est l'épisode 3."],
      "Elle montre", "Elle ne montre pas"),
     liste_sources([
       '<strong>Transparency International</strong>, <em>Corruption Perceptions Index 2025</em>, février 2026 : la note de la France (66), les 182 pays et territoires, les 13 sources de 12 institutions, et la méthode. Accès libre. <a href="https://www.transparency.org/en/cpi/2025">transparency.org/en/cpi/2025</a>',
       '<strong>Olken B. A. et Pande R.</strong>, « Corruption in Developing Countries », <em>Annual Review of Economics</em>, vol. 4, 2012, p. 479-509. Le panorama des façons de mesurer la corruption, et l\'exemple de l\'Indonésie après 1998 (note de 2,0 en 1998, 1,7 en 1999). <a href="https://doi.org/10.1146/annurev-economics-080511-110917">doi.org/10.1146/annurev-economics-080511-110917</a>',
       '<strong>Svensson J.</strong>, « Who Must Pay Bribes and How Much? Evidence from a Cross Section of Firms », <em>Quarterly Journal of Economics</em>, vol. 118, n° 1, 2003, p. 207-230. L\'enquête ougandaise de 1998 : 143 entreprises sur 176 disent payer, 67 sur 243 ne répondent pas. <a href="https://doi.org/10.1162/00335530360535180">doi.org/10.1162/00335530360535180</a>',
       '<strong>Reinikka R. et Svensson J.</strong>, « Local Capture: Evidence from a Central Government Transfer Program in Uganda », <em>Quarterly Journal of Economics</em>, vol. 119, n° 2, 2004, p. 679-705. Les 13 % de la subvention reçus par les écoles entre 1991 et 1995. <a href="https://doi.org/10.1162/0033553041382120">doi.org/10.1162/0033553041382120</a>',
       '<strong>Olken B. A.</strong>, « Monitoring Corruption: Evidence from a Field Experiment in Indonesia », <em>Journal of Political Economy</em>, vol. 115, n° 2, 2007, p. 200-249. Les routes de 608 villages et les 24 % de dépenses inexpliquées. <a href="https://doi.org/10.1086/517935">doi.org/10.1086/517935</a>',
       '<strong>Svensson J.</strong>, « Eight Questions about Corruption », <em>Journal of Economic Perspectives</em>, vol. 19, n° 3, 2005, p. 19-42. Accès libre. <a href="https://doi.org/10.1257/089533005774357860">doi.org/10.1257/089533005774357860</a>',
       '<strong>Jain A. K.</strong>, « Corruption: A Review », <em>Journal of Economic Surveys</em>, vol. 15, n° 1, 2001. <a href="https://doi.org/10.1111/1467-6419.00133">doi.org/10.1111/1467-6419.00133</a>',
     ]),
     tableau([
       ["Note de la France, Indice de perception de la corruption 2025", "66 sur 100", "vérifié dans la source le 13 décembre 2026 : rapport CPI 2025, Transparency International"],
       ["Pays et territoires classés", "182", "idem"],
       ["Sources combinées par l'indice", "13 sources, 12 institutions", "vérifié dans la source le 13 décembre 2026 : CPI 2025, questions fréquentes ; au moins 3 sources par pays"],
       ["Note de l'Indonésie, 1998 puis 1999", "2,0 puis 1,7 sur 10", "vérifié dans la source le 13 décembre 2026 : Olken et Pande, 2012, p. 482 ; échelle de 0 à 10 à l'époque, de 0 à 100 depuis 2012"],
       ["Entreprises ougandaises qui disent devoir payer des pots-de-vin, 1998", "143 sur 176, soit 81 %", "vérifié dans la source le 13 décembre 2026 : Svensson, 2003, partie V"],
       ["Entreprises qui n'ont pas répondu", "67 sur 243, soit 28 %", "idem, partie III ; la vidéo dit « plus d'une sur quatre »"],
       ["Part de la subvention reçue par les écoles, 1991-1995", "13 % en moyenne", "vérifié dans la source le 13 décembre 2026 : Reinikka et Svensson, 2004, résumé et introduction"],
       ["Dépenses inexpliquées dans les routes de village", "environ 24 % en moyenne", "vérifié dans la source le 13 décembre 2026 : Olken, 2007, introduction ; 608 villages"],
     ]),
     [("Écriture du script", "Andrea Rouchon", "fait"), ("Tournage et montage", "comité", "fait")])
