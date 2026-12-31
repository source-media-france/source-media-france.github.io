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
 "pourquoi-la-corruption-varie.html": "La richesse compte, mais pas seulement : à revenu égal, les écarts restent grands. L'État de droit, l'éducation ou une démocratie ancienne reviennent souvent, mais ce sont surtout des corrélations.",
 "ce-graphique-dit-il-la-verite.html": "Avant de croire un graphique, deux questions : d'où part l'échelle, et quelle durée il montre. Avec le chômage, sur un an puis sur dix ans.",
 "penalite-de-l-enfant.html": "Après une naissance, le salaire des mères décroche et celui des pères ne bouge pas : c'est la pénalité de l'enfant, mesurée en France et dans 134 pays.",
 "depenses-d-education.html": "En part du PIB, un peu plus que la moyenne de l'OCDE ; par élève, à peine plus ; et un peu moins une fois corrigée la façon de compter les retraites des fonctionnaires.",
 "points-ou-pourcentage.html": "Le taux de la taxe foncière à Paris est passé de 13,5 % à 20,5 % : 7 points de plus, ou 52 % de plus. La même hausse, dite de deux façons.",
 "aide-au-developpement-c-est-quoi.html": "De l'argent public, donné ou prêté par des pays riches à des pays plus pauvres : d'où il vient, par où il passe, et ce qu'il pèse dans le budget.",
 "aide-au-developpement-est-elle-inefficace.html": "Cinquante ans de recherche en trois périodes : pas de consensus d'abord, des effets sous conditions ensuite, puis des études projet par projet qui montrent que l'aide compte.",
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

# Corrections publiées, par page (à reporter aussi dans corrections.html, écrit à la main)
CORRECTIONS = {
 "ce-graphique-dit-il-la-verite.html": "<p><strong>Précision du 28 décembre 2026.</strong> Dans la vidéo, on dit que « l'échelle ne part pas de zéro ». Le terme exact est « axe tronqué » : c'est l'origine de l'axe qui change. L'échelle, c'est la correspondance entre les distances sur le graphique et les valeurs. La conclusion de la vidéo ne change pas. Merci à l'abonné, professeur de mathématiques, qui nous l'a signalé en commentaire sous la vidéo, sur YouTube.</p>",
}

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
    sections.append(("Corrections", CORRECTIONS.get(fname, "<p>Aucune correction pour l'instant.</p>").replace("</p>", ' Une erreur ? <a href="../corrections.html">Signalez-la</a>.</p>')))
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
    # une valeur longue (une phrase) prendrait toute la largeur : colonnes fixes et retour à la ligne
    longue = any(len(re.sub("<[^>]+>", "", l[1])) > 30 for l in lignes)
    s = '<div class="table-scroll"><table' + (' class="valeurs-longues"' if longue else '') + '>\n    <tr>' + "".join(f"<th>{h}</th>" for h in entetes) + "</tr>\n"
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
     "sortie le dimanche 6 décembre 2026 · carrousel le mardi 8 décembre",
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
# 8-10. Violences conjugales (Hanna) — scripts des tribunaux et du loyer relus et validés par Daniel Pérez-Parra (pas celui des 285 000)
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
DIFF_LOYER = """<p class="gris">Note : la vidéo dit qu'environ huit agressions sur dix sont liées au conjoint. Ce chiffre vient de la version de 2022 de l'étude de San Francisco, qui l'attribue à Anna Aizer (2010) ; Aizer, elle, écrit « les trois quarts ». L'ordre de grandeur reste le même.</p>"""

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
     "bientôt · vidéo tournée et montée",
     [("La question", "285 000 victimes de violences conjugales enregistrées en 2025, 5 % de plus en un an : est-ce qu'il y a plus de violences ?"),
      ("La réponse", "Ce chiffre ne permet pas de le dire. Il compte les victimes que la police et la gendarmerie ont enregistrées, pas toutes les victimes : la plupart ne portent jamais plainte."),
      ("Résumé", "Le ministère de l'Intérieur a publié en novembre 2026 le nombre de victimes de violences conjugales enregistrées par la police et la gendarmerie en 2025 : 285 000, 5 % de plus qu'en 2024. Plus de huit sur dix sont des femmes, et le chiffre monte de près de 10 % par an depuis 2016. Mais il ne compte que ce que la police voit. Quand le ministère interroge directement la population, seules 13 % des victimes disent avoir porté plainte. Et parmi les victimes enregistrées en 2025, près d'une sur trois signale des violences subies avant 2025 : elle vient seulement de les dire à la police. Quand le chiffre monte, il y a donc deux explications possibles : plus de violences, ou plus de victimes qui parlent. Ce chiffre seul ne peut pas trancher. La vidéo se termine par le 3919."),
      ("Avec", HB),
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
     "sortie le lundi 7 décembre 2026 · carrousel le mercredi 9 décembre · script relu et validé par Daniel Pérez-Parra (IRD)",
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
     "Violences sexistes et sexuelles · sortie le lundi 21 décembre",
     "",
     "sortie le lundi 21 décembre 2026 · script relu et validé par Daniel Pérez-Parra (IRD)",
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
     "Comprendre les chiffres · sortie le mardi 15 décembre",
     "",
     "sortie le mardi 15 décembre 2026",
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
     "Comprendre les chiffres · sortie le dimanche 27 décembre",
     "",
     "sortie le dimanche 27 décembre 2026",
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
     "Corruption · épisode 2 · sortie le dimanche 13 décembre",
     "",
     "sortie le dimanche 13 décembre 2026",
     [("La question", "Comment peut-on noter quelque chose que ceux qui sont au courant cherchent à cacher ?"),
      ("La réponse", "On ne mesure jamais la corruption en entier : on en mesure des traces, avec des méthodes aussi variées que la corruption elle-même. Chaque méthode a ses limites."),
      ("Résumé", "La France obtient 66 sur 100 dans le classement mondial de la corruption de Transparency International. Mais la corruption se cache, et elle prend des formes très différentes : un pot-de-vin, une subvention qui n'arrive jamais, un chantier facturé plus cher qu'il n'a coûté. Pour en suivre les traces, les chercheurs ont toute une panoplie. Le classement, l'Indice de perception de la corruption, combine 13 sources où des experts et des chefs d'entreprise donnent leur avis : il compare 182 pays et territoires, mais ce sont des opinions, et une opinion peut changer pour d'autres raisons que la corruption. D'où des mesures plus directes : interroger des entreprises sur les pots-de-vin qu'elles versent (en Ouganda, 81 % de celles qui répondent disent devoir payer, mais plus d'une sur quatre ne répond pas) ; comparer l'argent envoyé par l'État à l'argent reçu par les écoles (13 % en moyenne) ; ou envoyer des ingénieurs mesurer ce qu'une route a vraiment coûté (24 % des dépenses restent inexpliquées)."),
      ("Avec", AR_L),
      ("Sources principales", f'<span class="crochet long"><a href="https://www.transparency.org/en/cpi/2025">Transparency International, Indice de perception de la corruption 2025</a></span> <span class="crochet long"><a href="https://doi.org/10.1146/annurev-economics-080511-110917">Olken et Pande, 2012, Annual Review of Economics</a></span>'),
      ("La limite", "Chaque exemple de la vidéo mesure une forme précise de corruption, dans un pays et à une époque donnés : aucun ne donne un chiffre global. La vidéo ne dit pas non plus pourquoi la corruption varie d'un pays à l'autre : c'est l'épisode 3."),
      ("Thème", '<a href="corruption.html">Corruption</a> · épisode 2 · avant : <a href="corruption-definition.html">la corruption, c\'est quoi ?</a> · après : <a href="pourquoi-la-corruption-varie.html">pourquoi varie-t-elle d\'un pays à l\'autre ?</a>')],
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

  <p>Alors, peut-on mesurer la corruption ? Oui, mais jamais en entier. On en mesure des traces, avec des méthodes aussi variées que la corruption elle-même, et chacune a des limites qu'il faut garder en tête. Reste une autre question : pourquoi la corruption semble-t-elle varier autant d'un pays à l'autre ? C'est le sujet de <a href="pourquoi-la-corruption-varie.html">l'épisode 3</a>.</p>''',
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

# =====================================================================================
# 14-17. Pages ajoutées le 15 décembre 2026, avec le calendrier voté à la réunion du 14 décembre :
# pénalité de l'enfant et points ou pourcentage (Marine), aide au développement 1 et 2 (Marin).
# Tout vient de ce qui est dit dans les vidéos (montage/marine-06-penalite.json, marine-07-points.json,
# marin-07-apd1.json, marin-06-apd2.json), des scripts et des fichiers des chercheurs (Marine/, Marin/)
# et des références de gabarits/make-miniatures.py. Chiffres de l'Insee relus sur insee.fr le 15 décembre 2026.
V15 = "vérifié dans la source le 15 décembre 2026"

def courbes(uid, titre, series, x0v, x1v, ymax, yticks, xticks, fmt_y, w=640, h=320, droite=40, unite=None):
    """Des courbes sur un axe qui part de 0. series = [(nom, {année: valeur}, fort, année de fin des données observées ou None, étiquette de fin)].
    Après l'année indiquée, le trait est en tirets (estimation). Les étiquettes de fin sont écartées pour ne pas se chevaucher."""
    gx0, gx1, gy0, gy1 = 56, w - droite, h - 46, 22
    X = lambda a: gx0 + (a - x0v) / (x1v - x0v) * (gx1 - gx0)
    Y = lambda v: gy0 - v / ymax * (gy0 - gy1)
    b = []
    for t in yticks:
        b.append(f'<line x1="{gx0}" y1="{Y(t):.1f}" x2="{gx1}" y2="{Y(t):.1f}" stroke="{GRISCLAIR if t else ENCRE}"/>')
        b.append(texte(gx0 - 8, Y(t) + 5, fmt_y(t), 13, anchor="end", cls="gris"))
    for a in xticks:
        b.append(f'<line x1="{X(a):.1f}" y1="{gy0}" x2="{X(a):.1f}" y2="{gy0 + 6}" stroke="{ENCRE}"/>' + texte(X(a), gy0 + 22, str(a), 13, cls="gris"))
    if unite: b.append(texte((gx0 + gx1) / 2, h - 6, unite, 13, cls="gris"))
    fins = []
    for nom, pts, fort, obs, etiq in series:
        ans = sorted(pts); col = ENCRE if fort else GRIS; ep = 4 if fort else 2
        plein = [a for a in ans if obs is None or a <= obs]; tirets = [a for a in ans if obs is not None and a >= obs]
        chemin = lambda l: " ".join(f"{X(a):.1f},{Y(pts[a]):.1f}" for a in l)
        b.append(f'<polyline points="{chemin(plein)}" fill="none" stroke="{col}" stroke-width="{ep}" stroke-linejoin="round"><title>{esc(nom)}</title></polyline>')
        if len(tirets) > 1:
            b.append(f'<polyline points="{chemin(tirets)}" fill="none" stroke="{col}" stroke-width="{ep}" stroke-dasharray="7 5" stroke-linejoin="round"><title>{esc(nom)}, estimation</title></polyline>')
        b.append(f'<circle cx="{X(ans[-1]):.1f}" cy="{Y(pts[ans[-1]]):.1f}" r="{6 if fort else 4}" fill="{JAUNE if fort else col}" stroke="{ENCRE}" stroke-width="1.5"/>')
        if etiq: fins.append([Y(pts[ans[-1]]), etiq, fort])
    fins.sort(key=lambda f: f[0])
    for i in range(1, len(fins)):                      # au moins 19 px entre deux étiquettes
        if fins[i][0] - fins[i - 1][0] < 19: fins[i][0] = fins[i - 1][0] + 19
    for y, etiq, fort in fins:
        if fort: b.append(f'<rect x="{gx1 + 10}" y="{y - 12:.1f}" width="{len(etiq) * 7.6 + 10:.0f}" height="20" fill="{JAUNE}"/>')
        b.append(texte(gx1 + 15, y + 4, etiq, 13, anchor="start", gras=True, cls="" if fort else "gris"))
    return svg(uid, titre, w, h, "".join(b))

def barres_fines(uid, titre, rows, vmax, fmt, unite, w=640, label_w=250):
    """Des barres couchées serrées, pour une longue liste. rows = [(étiquette, valeur, jaune?)]."""
    bar_h, gap, top = 20, 9, 10; x0, x1 = label_w, w - 70
    h = top + len(rows) * (bar_h + gap) + 30
    X = lambda v: x0 + v / vmax * (x1 - x0)
    b = []
    for i, (lab, v, j) in enumerate(rows):
        y = top + i * (bar_h + gap)
        b.append(texte(label_w - 10, y + bar_h / 2 + 5, lab, 14, anchor="end", gras=j))
        b.append(f'<rect x="{x0}" y="{y}" width="{max(X(v) - x0, 2):.1f}" height="{bar_h}" fill="{JAUNE if j else ENCRE}" stroke="{ENCRE}"><title>{esc(lab)} : {esc(fmt(v))}</title></rect>')
        b.append(texte(X(v) + 8, y + bar_h / 2 + 5, fmt(v), 14, anchor="start", gras=True))
    b.append(texte((x0 + x1) / 2, h - 6, unite, 13, cls="gris"))
    return svg(uid, titre, w, h, "".join(b))

# ---- 14. Avoir un enfant, ça change votre salaire ? (Marine, la pénalité de l'enfant)
# Écart de revenu salarial entre les femmes et les hommes, salariés du privé : Insee Focus n° 377, figure 1a
# (ancienne série jusqu'en 2011, nouvelle série à partir de 2012). Fichier de Marine : Marine/Child_penalty_data.xlsx.
ECART = {1995: 33.7, 1996: 34.2, 1997: 34.0, 1998: 34.0, 1999: 34.3, 2000: 34.5, 2001: 34.1, 2002: 33.8, 2003: 33.4, 2004: 32.9, 2005: 32.5, 2006: 32.0, 2007: 31.7,
         2008: 31.9, 2009: 30.5, 2010: 29.8, 2011: 29.9, 2012: 29.7, 2013: 28.9, 2014: 28.4, 2015: 27.8, 2016: 27.2, 2017: 27.0, 2018: 26.5, 2019: 25.7, 2020: 24.5,
         2021: 24.4, 2022: 23.2, 2023: 22.2, 2024: 21.8}
pe_courbe = courbes("pe1", "Écart de revenu salarial entre les femmes et les hommes, salariés du privé : 33,7 % en 1995, 21,8 % en 2024.",
    [("Écart de revenu salarial", ECART, True, None, "21,8 % en 2024")], 1995, 2024, 40, [0, 10, 20, 30, 40], [1995, 2000, 2005, 2010, 2015, 2020, 2024],
    lambda v: f"{v} %", droite=150, unite="ce que les femmes gagnent de moins que les hommes, en moyenne, sur l'année")
pe_escalier = barres_h("pe2", "En 2024, dans le privé : 21,8 % d'écart tout compris, 14,0 % à temps de travail égal, 3,6 % pour le même emploi dans le même établissement.",
    [("Tout compris", 21.8, "21,8 %", False), ("À temps de travail\négal", 14.0, "14,0 %", False), ("Même emploi,\nmême établissement", 3.6, "3,6 %", True)],
    25, [0, 5, 10, 15, 20, 25], lambda v: f"{v} %", "écart de salaire entre les femmes et les hommes, salariés du privé, 2024", label_w=190)
pe_cinq = barres_h("pe3", "Cinq ans après la naissance : les mères les moins bien payées avant la naissance gagnent 39 % de moins que sans enfant, les mieux payées 17 % de moins.",
    [("Mères les moins\nbien payées", 39, "− 39 %", True), ("Mères les mieux\npayées", 17, "− 17 %", False)],
    50, [0, 10, 20, 30, 40, 50], lambda v: "0" if v == 0 else f"− {v} %", "salaire annuel, cinq ans après la naissance, par rapport à une femme sans enfant", label_w=170)
pe_pourquoi = '''<div class="tuiles">
    <div class="tuile jaune"><p class="quoi">Surtout : elles travaillent moins</p><p>Les mères font <strong>moins d'heures</strong>, et certaines <strong>quittent leur emploi</strong>.</p></div>
    <div class="tuile"><p class="quoi">Pas vraiment : le salaire horaire</p><p>La perte ne vient pas vraiment d'une baisse de ce qu'elles gagnent <strong>pour une heure de travail</strong>.</p></div>
  </div>'''
pe_monde = '''<div class="tuiles">
    <div class="tuile"><div class="chiffre">134 pays</div><p class="quoi">comparés par d'autres chercheurs</p><p>Dans la plupart, l'emploi des femmes et celui des hommes évoluent de la même façon <strong>jusqu'au premier enfant</strong>. Puis l'emploi des femmes décroche.</p></div>
    <div class="tuile jaune"><div class="chiffre">26 %</div><p class="quoi">en France</p><p>C'est la baisse de l'emploi des mères par rapport aux pères, en moyenne sur les dix ans qui suivent le premier enfant, d'après la carte montrée dans la vidéo.</p></div>
  </div>'''

page("penalite-de-l-enfant.html", "Avoir un enfant, ça change votre salaire ?",
     "Si vous êtes le père, non. Si vous êtes la mère, oui : cinq ans après la naissance de leur enfant, les mères gagnent environ un tiers de moins que si elles n'en avaient pas eu. Résumé, explication en images et sources de la vidéo de Marine de Talancé.",
     "Inégalités femmes-hommes · sortie le jeudi 17 décembre",
     "",
     "sortie le jeudi 17 décembre 2026",
     [("La question", "Avoir un enfant, est-ce que ça change votre salaire ?"),
      ("La réponse", "Si vous êtes le père, non. Si vous êtes la mère, oui : cinq ans après la naissance de leur enfant, les mères gagnent environ un tiers de moins que ce qu'elles auraient gagné sans enfant. Les économistes appellent ça la pénalité de l'enfant."),
      ("Résumé", "En France, l'écart de salaire entre les femmes et les hommes a baissé : de 34 % en 1995 à 22 % aujourd'hui. L'essentiel de cet écart vient de ce que les femmes travaillent moins, et souvent dans des métiers et des secteurs moins bien rémunérés. Pourquoi travaillent-elles moins ? Une partie de la réponse se joue à la naissance d'un enfant. Des chercheurs ont suivi les mêmes salariés pendant des années, grâce aux déclarations de salaire des entreprises : cinq ans après la naissance, les mères gagnent environ un tiers de moins que des femmes sans enfant qui gagnaient à peu près la même chose avant. Dix ans après, l'écart s'est réduit, mais il est toujours là. Les mères les moins bien payées perdent le plus ; les pères, eux, ne perdent rien. Et ce n'est pas qu'en France : dans la plupart des 134 pays étudiés par d'autres chercheurs, l'emploi des femmes décroche à la naissance du premier enfant."),
      ("Avec", MT),
      ("Relecture scientifique", 'Script relu et validé par <a class="chercheur" href="https://sites.google.com/site/emmanuelvalat/">Emmanuel Valat</a>, maître de conférences en économie, Université Gustave Eiffel (ERUDITE)'),
      ("Sources principales", '<span class="crochet long"><a href="https://doi.org/10.1177/00197939251342494">Pora et Wilner, 2025, ILR Review</a></span> <span class="crochet long"><a href="https://doi.org/10.1093/restud/rdae104">Kleven, Landais et Leite-Mariante, 2025, Review of Economic Studies</a></span> <span class="crochet long"><a href="https://www.insee.fr/fr/statistiques/8743657">Insee Focus n° 377, février 2026</a></span>'),
      ("La limite", "L'étude française suit des salariés du privé, de 1998 à 2015. Et pour comparer 134 pays, les chercheurs n'ont pu suivre les mêmes personnes dans le temps que dans quelques pays : ailleurs, ils comparent des femmes aux caractéristiques proches, avant et après une naissance."),
      ("Thème", '<a href="inegalites.html">Inégalités femmes-hommes</a>')],
     f'''<p class="chapeau">En France, dans le secteur privé, les femmes gagnent en moyenne 22 % de moins que les hommes <span class="crochet">Insee, février 2026</span>. L'écart a baissé depuis trente ans, mais il reste important. Une partie de l'explication se joue à un moment précis : la naissance d'un enfant.</p>

  <figure class="figure">
    {pe_courbe}
    <figcaption>L'écart de revenu salarial entre les femmes et les hommes est passé de 33,7 % en 1995 à 21,8 % en 2024. Le revenu salarial, c'est tout ce qu'une personne a gagné comme salariée dans l'année.<span class="src">[Insee Focus n° 377, figure 1a · salariés du secteur privé · la série change de méthode en 2012]</span></figcaption>
  </figure>

  <h3>D'où vient cet écart ?</h3>

  <p>L'essentiel vient de ce que les femmes travaillent moins sur l'année, et souvent dans des métiers et des secteurs moins bien rémunérés. Quand on compare à temps de travail égal, puis pour le même emploi dans le même établissement, l'écart fond.</p>

  <figure class="figure">
    {pe_escalier}
    <figcaption>Tout compris, 21,8 %. À temps de travail égal, 14,0 %. Pour le même emploi dans le même établissement, 3,6 % : la vidéo arrondit à 22 %, 14 % et 4 %.<span class="src">[Insee Focus n° 377 · salariés du secteur privé, 2024 · le dernier chiffre est estimé sur une partie des établissements]</span></figcaption>
  </figure>

  <h3>Ce qui change à la naissance d'un enfant</h3>

  <p>Mais pourquoi les femmes travaillent-elles moins ? Pour le voir, deux chercheurs, Pierre Pora et Lionel Wilner, ont utilisé les déclarations de salaire que les entreprises envoient chaque année. Elles permettent de suivre les mêmes personnes pendant des années : 155 000 salariés du privé, entre 1998 et 2015. Ils comparent ce que gagnent les mères à ce que gagnent des femmes sans enfant, qui gagnaient à peu près la même chose avant la naissance.</p>

  <p>Le résultat est clair : <strong>cinq ans après la naissance de leur enfant, les mères gagnent environ un tiers de moins</strong> que ce qu'elles auraient gagné si elles n'avaient pas eu d'enfant. Dix ans après, l'écart s'est réduit, mais il est toujours là. Et ce sont les mères qui étaient les moins bien payées qui perdent le plus.</p>

  <figure class="figure">
    {pe_cinq}
    <figcaption>Cinq ans après la naissance, les mères les moins bien payées avant la naissance gagnent 39 % de moins que si elles n'avaient pas eu d'enfant ; les mieux payées, 17 % de moins.<span class="src">[Pora et Wilner, 2025, ILR Review · chiffres du graphique montré dans la vidéo]</span></figcaption>
  </figure>

  <div class="principe"><p>Les pères, eux, ne perdent rien.<br>C'est ce que les économistes appellent la pénalité de l'enfant, ou <em>child penalty</em>.</p></div>

  <h3>Pourquoi les mères perdent-elles autant ?</h3>

  {pe_pourquoi}

  <h3>Et ailleurs ?</h3>

  <p>Ce n'est pas qu'en France. Trois autres chercheurs, Henrik Kleven, Camille Landais et Gabriel Leite-Mariante, ont regardé ce qui se passe dans 134 pays.</p>

  {pe_monde}

  <p>Dans les pays les plus riches, l'arrivée du premier enfant explique l'essentiel de l'écart d'emploi entre les hommes et les femmes. Alors, avoir un enfant, ça change votre salaire ? Si vous êtes le père, non. Si vous êtes la mère, oui.</p>''',
     ("Ce qu'elle montre, ce qu'elle ne montre pas",
      ["Que l'écart de salaire entre les femmes et les hommes a baissé depuis 1995, et qu'il reste de 22 % dans le privé.", "Qu'après la naissance d'un enfant, le salaire des mères décroche, pas celui des pères.", "Que les mères perdent surtout parce qu'elles travaillent moins, et que ce décrochage se retrouve dans la plupart des pays."],
      ["Pourquoi ce sont les mères qui réduisent leur travail, et pas les pères.", "Ce qui se passe dans la fonction publique ou chez les indépendants : l'étude française porte sur les salariés du privé.", "Quelles politiques réduisent cette pénalité."],
      "Elle montre", "Elle ne montre pas"),
     liste_sources([
       '<strong>Gerardin M. (Insee)</strong>, « Écart de salaire entre femmes et hommes en 2024 », <em>Insee Focus</em> n° 377, février 2026 : les écarts de 21,8 %, 14,0 % et 3,6 % en 2024, et leur évolution depuis 1995. Accès libre. <a href="https://www.insee.fr/fr/statistiques/8743657">insee.fr/fr/statistiques/8743657</a>',
       '<strong>Pora P. et Wilner L.</strong>, « Dissecting Child Penalties », <em>ILR Review</em>, vol. 78, n° 5, 2025, p. 859-884. Les salaires des mères et des pères autour de la naissance, en France, de 1998 à 2015. <a href="https://doi.org/10.1177/00197939251342494">doi.org/10.1177/00197939251342494</a>',
       '<strong>Kleven H., Landais C. et Leite-Mariante G.</strong>, « The Child Penalty Atlas », <em>Review of Economic Studies</em>, vol. 92, n° 5, 2025, p. 3174-3207. L\'emploi des mères et des pères autour de la première naissance, dans 134 pays. <a href="https://doi.org/10.1093/restud/rdae104">doi.org/10.1093/restud/rdae104</a>',
     ]),
     f'''<p>Les chiffres de l'Insee sont ceux de la figure 1a de la publication ; la série complète est dans le fichier ci-dessous.</p>

  <ul>
    <li><a href="../donnees/ecart-salaire-femmes-hommes.csv" download>ecart-salaire-femmes-hommes.csv</a> : l'écart de revenu salarial, l'écart de salaire à temps de travail égal et l'écart de volume de travail, de 1995 à 2024.</li>
  </ul>

  {tableau([
       ["Écart de revenu salarial entre femmes et hommes, privé, 1995", "33,7 %", V15 + " : Insee Focus n° 377, figure 1a ; la vidéo dit 34 %"],
       ["Écart de revenu salarial entre femmes et hommes, privé, 2024", "21,8 %", V15 + " : Insee Focus n° 377 ; la vidéo dit 22 %"],
       ["Écart à temps de travail égal (équivalent temps plein), 2024", "14,0 %", V15 + " : Insee Focus n° 377"],
       ["Écart pour le même emploi dans le même établissement, 2024", "3,6 %", V15 + " : Insee Focus n° 377 ; estimé sur 25 % des établissements, qui représentent 40 % des emplois en équivalent temps plein ; le graphique de la vidéo arrondit à 4 %"],
       ["Salariés suivis par l'étude française", "155 000, de 1998 à 2015", "d'après le script de Marine de Talancé ; Pora et Wilner, 2025 ; non relu par nos soins dans l'article"],
       ["Perte de salaire des mères, cinq ans après la naissance", "environ un tiers en moyenne", "d'après le script de Marine de Talancé ; Pora et Wilner, 2025 ; non relu par nos soins dans l'article"],
       ["Idem, mères les moins bien et les mieux payées avant la naissance", "− 39 % et − 17 %", "graphique fourni par Marine de Talancé, d'après Pora et Wilner, 2025 ; non relu par nos soins dans l'article"],
       ["Pays comparés", "134", "d'après le script de Marine de Talancé ; Kleven, Landais et Leite-Mariante, 2025"],
       ["Baisse de l'emploi des mères par rapport aux pères, France", "26 %", "carte fournie par Marine de Talancé, d'après Kleven, Landais et Leite-Mariante, 2025 : moyenne sur les dix ans qui suivent le premier enfant ; non relu par nos soins dans l'article"],
     ])}''',
     [("Écriture du script", "Marine de Talancé", "fait"), ("Relecture scientifique", "Emmanuel Valat", "fait"), ("Tournage et montage", "comité", "fait"),
      ("Accord de la chercheuse sur la version montée", "Marine de Talancé", "fait")])

# ---- 15. Taxe foncière à Paris : + 7 points ou + 52 % ? (Marine)
T0, T1 = 13.5, 20.5          # taux communal de la taxe foncière à Paris, 2022 et 2023 (Insee Analyses n° 91)
def pp_barres():
    """Les deux taux, sur un axe qui part de 0 : la hausse de 7 points est la partie jaune."""
    x0, y0, y1 = 70, 250, 30
    Y = lambda v: y0 - v / 25 * (y0 - y1)
    b = []
    for t in (0, 5, 10, 15, 20, 25):
        b.append(f'<line x1="{x0}" y1="{Y(t):.1f}" x2="470" y2="{Y(t):.1f}" stroke="{GRISCLAIR if t else ENCRE}"/>' + texte(x0 - 8, Y(t) + 5, f"{t} %", 13, anchor="end", cls="gris"))
    b.append(f'<rect x="130" y="{Y(T0):.1f}" width="90" height="{y0 - Y(T0):.1f}" fill="{ENCRE}"/>' + texte(175, Y(T0) - 8, "13,5 %", 16, gras=True) + texte(175, y0 + 20, "2022", 14))
    b.append(f'<rect x="300" y="{Y(T0):.1f}" width="90" height="{y0 - Y(T0):.1f}" fill="{ENCRE}"/>')
    b.append(f'<rect x="300" y="{Y(T1):.1f}" width="90" height="{Y(T0) - Y(T1):.1f}" fill="{JAUNE}" stroke="{ENCRE}" stroke-width="1.5"/>' + texte(345, Y(T1) - 8, "20,5 %", 16, gras=True) + texte(345, y0 + 20, "2023", 14))
    b.append(f'<line x1="410" y1="{Y(T0):.1f}" x2="410" y2="{Y(T1):.1f}" stroke="{ENCRE}" stroke-width="2"/><line x1="402" y1="{Y(T0):.1f}" x2="418" y2="{Y(T0):.1f}" stroke="{ENCRE}" stroke-width="2"/><line x1="402" y1="{Y(T1):.1f}" x2="418" y2="{Y(T1):.1f}" stroke="{ENCRE}" stroke-width="2"/>')
    b.append(texte(428, (Y(T0) + Y(T1)) / 2 - 4, "+ 7 points", 18, anchor="start", gras=True) + texte(428, (Y(T0) + Y(T1)) / 2 + 16, "20,5 − 13,5 = 7", 13, anchor="start", cls="gris"))
    return svg("pp1", "Le taux de la taxe foncière à Paris : 13,5 % en 2022, 20,5 % en 2023. L'écart entre les deux est de 7 points de pourcentage.", 640, 285, "".join(b))
def pp_relatif():
    """La même hausse rapportée au taux de départ : 7 sur 13,5, un peu plus de la moitié."""
    x0, k = 40, 28
    b = [texte(x0, 26, "le taux de départ", 14, anchor="start", cls="gris"),
         f'<rect x="{x0}" y="36" width="{T0 * k:.0f}" height="40" fill="{ENCRE}"/>' + texte(x0 + T0 * k + 10, 62, "13,5", 17, anchor="start", gras=True),
         texte(x0, 112, "la hausse", 14, anchor="start", cls="gris"),
         f'<rect x="{x0}" y="122" width="{(T1 - T0) * k:.0f}" height="40" fill="{JAUNE}" stroke="{ENCRE}" stroke-width="1.5"/>' + texte(x0 + (T1 - T0) * k + 10, 148, "7", 17, anchor="start", gras=True),
         f'<line x1="{x0 + T0 * k / 2:.0f}" y1="30" x2="{x0 + T0 * k / 2:.0f}" y2="170" stroke="{GRIS}" stroke-dasharray="4 4"/>' + texte(x0 + T0 * k / 2, 188, "la moitié du taux de départ", 12, cls="gris"),
         texte(470, 138, "7 ÷ 13,5 = 0,52", 16, anchor="start", gras=True), texte(470, 160, "soit + 52 %", 16, anchor="start", gras=True)]
    return svg("pp2", "La hausse de 7 rapportée au taux de départ de 13,5 : un peu plus de la moitié, soit 52 %.", 640, 200, "".join(b))
pp_deux = '''<div class="tuiles">
    <div class="tuile"><div class="chiffre">+ 7 points</div><p class="quoi">l'écart brut</p><p>Une simple soustraction : 20,5 − 13,5. On dit « points de pourcentage ».</p></div>
    <div class="tuile jaune"><div class="chiffre">+ 52 %</div><p class="quoi">l'évolution relative</p><p>La hausse comparée au niveau de départ : 7 ÷ 13,5.</p></div>
  </div>'''
pp_qui = '''<div class="tuiles">
    <div class="tuile"><p class="quoi">« + 7 points »</p><p>Ça paraît modeste. Celui qui veut que la hausse paraisse petite, par exemple parce qu'il est pour le changement, dira peut-être ce chiffre-là.</p></div>
    <div class="tuile jaune"><p class="quoi">« + 52 % »</p><p>Ça paraît énorme. Celui qui veut que la hausse paraisse grande, par exemple parce qu'il est contre, dira peut-être celui-là.</p></div>
  </div>'''

page("points-ou-pourcentage.html", "Taxe foncière à Paris : + 7 points ou + 52 % ?",
     "Les deux. Le taux de la taxe foncière à Paris passe de 13,5 % à 20,5 % : 7 points de pourcentage de plus, ou 52 % de plus par rapport au taux de départ. Résumé, explication en images et source de la vidéo de Marine de Talancé.",
     "Comprendre les chiffres · sortie le mercredi 23 décembre",
     "",
     "sortie le mercredi 23 décembre 2026",
     [("La question", "En 2023, la taxe foncière à Paris a augmenté de 7 points, ou de 52 % : laquelle des deux affirmations est vraie ?"),
      ("La réponse", "Les deux. Le taux est passé de 13,5 % à 20,5 % : ça fait 7 points de pourcentage de plus (20,5 − 13,5), ou 52 % de plus par rapport au taux de départ (7 ÷ 13,5). C'est la même hausse, dite de deux façons."),
      ("Résumé", "En 2023, le taux de la taxe foncière à Paris est passé de 13,5 % à 20,5 %. Il y a deux façons de dire de combien il a augmenté. La première : la simple différence, 20,5 moins 13,5, soit 7 points de pourcentage. C'est un écart brut. La deuxième : on regarde comment le taux a évolué par rapport à son niveau de départ. 7 divisé par 13,5, ça fait à peu près la moitié : 52 %. C'est une évolution relative. Les deux sont justes, mais ne donnent pas du tout la même impression : 52 % paraît énorme, 7 points paraît modeste. Celui qui veut que la hausse paraisse petite dira peut-être 7 points ; celui qui veut qu'elle paraisse énorme dira peut-être 52 %. Aucun des deux ne ment. Alors, quand un taux bouge, demandez : en points, ou en pourcentage ?"),
      ("Avec", MT),
      ("Source principale", '<span class="crochet long"><a href="https://www.insee.fr/fr/statistiques/7735076">Insee Analyses n° 91, décembre 2023</a></span>'),
      ("La limite", "Ces chiffres portent sur le taux de la taxe, pas sur le montant payé par chaque propriétaire. Et plus le taux de départ est bas, plus l'écart entre les deux chiffres est grand."),
      ("Thème", '<a href="comprendre-les-chiffres.html">Comprendre les chiffres</a>')],
     f'''<p class="chapeau">« La taxe foncière a augmenté de 7 points. » « La taxe foncière a augmenté de 52 %. » Vous avez peut-être entendu les deux. Elles parlent de la même hausse : à Paris, le taux est passé de 13,5 % en 2022 à 20,5 % en 2023 <span class="crochet">Insee, décembre 2023</span>.</p>

  <h3>Première façon : la différence</h3>

  <figure class="figure">
    {pp_barres()}
    <figcaption>20,5 moins 13,5, ça fait 7. Le taux a augmenté de 7 points de pourcentage : c'est un écart brut, une simple soustraction.<span class="src">[Insee Analyses n° 91 · taux communal de la taxe foncière à Paris]</span></figcaption>
  </figure>

  <h3>Deuxième façon : par rapport au départ</h3>

  <figure class="figure">
    {pp_relatif()}
    <figcaption>On compare la hausse au niveau de départ : 7 divisé par 13,5, ça fait à peu près la moitié, 0,52. Le taux a augmenté de 52 % par rapport à son niveau initial : c'est une évolution relative.<span class="src">[notre calcul, d'après Insee Analyses n° 91]</span></figcaption>
  </figure>

  {pp_deux}

  <h3>Les deux sont justes, mais pas la même impression</h3>

  <p>C'est la même hausse. Pourtant, 52 %, ça paraît énorme, alors que 7 points de pourcentage, ça paraît beaucoup plus modeste.</p>

  {pp_qui}

  <div class="principe"><p>Aucun des deux ne ment.<br>Quand un taux bouge, demandez : en points, ou en pourcentage ?</p></div>''',
     ("Ce qu'elle montre, ce qu'elle ne montre pas",
      ["Qu'une même hausse peut se dire en points de pourcentage ou en pourcentage.", "Comment on passe de l'un à l'autre : une soustraction pour les points, une division par le taux de départ pour le pourcentage.", "Que le choix du chiffre change l'impression, sans que personne ne mente."],
      ["De combien la taxe payée par chaque propriétaire a augmenté : les chiffres portent sur le taux.", "Si cette hausse était justifiée.", "Lequel des deux chiffres est « le vrai » : ils sont justes tous les deux."],
      "Elle montre", "Elle ne montre pas"),
     liste_sources([
       '<strong>Insee</strong>, « Les ménages au patrimoine immobilier le plus élevé paient relativement moins de taxe foncière que les ménages les moins dotés », <em>Insee Analyses</em> n° 91, décembre 2023 : « dans la ville de Paris, le taux communal est passé de 13,5 % en 2022 à 20,5 % en 2023 ». Accès libre. <a href="https://www.insee.fr/fr/statistiques/7735076">insee.fr/fr/statistiques/7735076</a>',
     ]),
     tableau([
       ["Taux communal de la taxe foncière à Paris, 2022", "13,5 %", V15 + " : Insee Analyses n° 91"],
       ["Taux communal de la taxe foncière à Paris, 2023", "20,5 %", V15 + " : Insee Analyses n° 91"],
       ["Hausse en points de pourcentage", "7 points", "calcul : 20,5 − 13,5"],
       ["Hausse en pourcentage", "51,9 %", "calcul : 7 ÷ 13,5 = 0,519 ; la vidéo arrondit à 52 %"],
     ]),
     rel_simple("Marine de Talancé", "de la chercheuse"))

# ---- 16. L'aide publique au développement, c'est quoi ? (Marin, épisode 1)
# Versements d'aide des cinq plus grands donateurs, en milliards de dollars, prix constants 2022. 2015-2022 : OCDE, CAD2a.
# 2023-2025 : estimations de Marin Ferry (Marin/Ressources_video_apd_1/APD_projections_format_long.xlsx), qui prolonge
# la série avec les taux d'évolution réels de l'aide totale publiés par l'OCDE.
APD = {"États-Unis": {2015: 32.31, 2016: 34.28, 2017: 35.4, 2018: 34.52, 2019: 32.68, 2020: 33.22, 2021: 40.92, 2022: 52.0, 2023: 54.71, 2024: 52.3, 2025: 22.54},
       "Allemagne": {2015: 15.84, 2016: 21.82, 2017: 21.28, 2018: 19.56, 2019: 19.21, 2020: 22.75, 2021: 22.43, 2022: 29.12, 2023: 27.43, 2024: 22.72, 2025: 18.76},
       "Japon": {2015: 5.79, 2016: 5.93, 2017: 7.01, 2018: 5.21, 2019: 6.27, 2020: 8.33, 2021: 9.73, 2022: 14.12, 2023: 16.34, 2024: 14.66, 2025: 13.84},
       "Royaume-Uni": {2015: 11.28, 2016: 12.31, 2017: 12.45, 2018: 12.81, 2019: 14.13, 2020: 12.33, 2021: 9.26, 2022: 11.88, 2023: 13.32, 2024: 11.88, 2025: 10.6},
       "France": {2015: 5.42, 2016: 5.92, 2017: 6.81, 2018: 7.14, 2019: 7.51, 2020: 10.28, 2021: 9.44, 2022: 10.53, 2023: 9.37, 2024: 9.37, 2025: 8.35}}
def _depuis_2023(p): return f"{p} − {round((1 - APD[p][2025] / APD[p][2023]) * 100)} %"
apd_baisse = courbes("ap3", "L'aide versée par les cinq plus grands donateurs de l'OCDE, de 2015 à 2025 : elle recule partout depuis 2023, de 59 % aux États-Unis et de 11 % en France.",
    [(p, APD[p], p == "France", 2022, _depuis_2023(p)) for p in ("États-Unis", "Allemagne", "Japon", "Royaume-Uni", "France")],
    2015, 2025, 60, [0, 10, 20, 30, 40, 50, 60], [2015, 2017, 2019, 2021, 2023, 2025], lambda v: str(v), h=400, droite=170,
    unite="milliards de dollars, prix constants · en tirets : estimations 2023-2025")
apd_budget = barres_fines("ap2", "Crédits du budget de l'État en 2026, par mission, en pourcentage du total : l'aide publique au développement en représente 0,8 %, l'enseignement scolaire 20 %.",
    [("Enseignement scolaire", 20.0, False), ("Défense", 14.8, False), ("Charge de la dette", 13.5, False), ("Recherche, enseignement supérieur", 7.1, False), ("Solidarité", 7.0, False),
     ("Sécurités", 5.8, False), ("Écologie", 5.1, False), ("Logement, territoires", 5.0, False), ("Travail, emploi", 4.6, False), ("Aide publique au développement", 0.8, True)],
    22, lambda v: fr(v, 1) + " %", "part des crédits de paiement du budget de l'État, 2026")
def apd_circuit():
    """D'où vient l'argent de l'aide et par où il passe : l'État, l'AFD et les marchés, les ministères et les organisations internationales."""
    b = [boite(250, 12, 330, 50, [("L'État", True), ("le budget de l'aide, financé par nos impôts", False)], "clair"),
         boite(10, 132, 160, 58, [("Marchés financiers", True)], "clair"),
         boite(240, 132, 150, 58, [("AFD", True), ("banque publique", False)], "jaune"),
         boite(436, 132, 198, 58, [("Ministères,", True), ("organisations internationales", False)], "clair"),
         boite(40, 288, 200, 64, [("Pays émergents", True), ("prêts à un taux plus élevé,", False), ("mais moins cher que le marché", False)], "noir", fs=14),
         boite(256, 288, 180, 64, [("Pays les plus pauvres", True), ("prêts à taux très bas,", False), ("ou dons", False)], "noir", fs=14),
         boite(452, 288, 178, 64, [("Pays en développement", True)], "noir", fs=14),
         fleche(172, 161, 236, 161), texte(205, 124, "elle emprunte", 12, cls="gris"), texte(205, 208, "à taux bas", 12, cls="gris"),
         fleche(315, 64, 315, 128), texte(307, 100, "subventions", 12, anchor="end", cls="gris"),
         fleche(535, 64, 535, 128),
         fleche(285, 192, 160, 284), fleche(335, 192, 345, 284), texte(283, 246, "elle prête", 12, cls="gris"),
         fleche(538, 192, 540, 284)]
    return svg("ap1", "Le circuit de l'aide : l'État finance l'aide par l'impôt ; l'Agence française de développement emprunte sur les marchés financiers à taux bas et reprête aux pays émergents et aux pays les plus pauvres, avec des subventions de l'État ; le reste passe par les ministères et les organisations internationales.", 640, 366, "".join(b))
apd_quoi = '''<div class="tuiles">
    <div class="tuile jaune"><p class="quoi">De l'argent public</p><p><strong>Donné</strong>, gratuitement donc, <strong>ou prêté</strong>, par des pays riches comme la France ou les États-Unis à des pays plus pauvres.</p></div>
    <div class="tuile"><p class="quoi">Pour financer leur développement</p><p>Des routes, des ports, l'électrification, des écoles, des centres de santé ou des campagnes de vaccination : tout ce qui permet d'améliorer la vie des populations.</p></div>
  </div>'''

page("aide-au-developpement-c-est-quoi.html", "L'aide publique au développement, c'est quoi ?",
     "De l'argent public, donné ou prêté par des pays riches à des pays plus pauvres pour financer leur développement. D'où il vient, par où il passe, ce qu'il coûte. Résumé, explication en images et sources de la vidéo de Marin Ferry.",
     "Aide au développement · épisode 1 · sortie le samedi 19 décembre",
     "",
     "sortie le samedi 19 décembre 2026",
     [("La question", "L'aide publique au développement est très décriée, en France comme à l'international. Mais c'est quoi, au juste ?"),
      ("La réponse", "C'est de l'argent public, donné ou prêté par des pays riches à des pays plus pauvres pour financer leur développement. Une partie vient des impôts ; une autre est empruntée sur les marchés financiers par une banque publique, en France l'Agence française de développement."),
      ("Résumé", "L'aide publique au développement, c'est de l'argent public, donné ou prêté par des pays riches à des pays plus pauvres. Il finance des routes, des ports, l'électrification, des écoles, des centres de santé, des campagnes de vaccination. D'où vient-il ? En partie de nos impôts. Une autre partie est empruntée sur les marchés financiers par les banques publiques de développement : en France, l'Agence française de développement (AFD). Adossée à l'État, elle emprunte à taux bas, puis reprête : aux pays émergents, à un taux plus élevé, mais plus avantageux que s'ils empruntaient eux-mêmes ; aux pays les plus pauvres, à taux très bas, ou sous forme de dons, grâce aux subventions de l'État. Le reste de l'aide passe par les ministères et par les contributions aux organisations internationales. C'est un effort de solidarité internationale, qui coûte peu aux contribuables : en France, moins de 1 % de la dépense publique. Pourtant, depuis deux ans, les budgets de l'aide diminuent fortement, en France comme ailleurs."),
      ("Avec", MF),
      ("Sources principales", '<span class="crochet long">OCDE, base CAD2a, versements d\'aide publique au développement</span> <span class="crochet long">Loi de finances initiale pour 2026</span>'),
      ("La limite", "La vidéo explique ce qu'est l'aide et comment elle est financée, pas si elle est efficace : c'est l'objet de l'épisode 2."),
      ("Thème", '<a href="aide-au-developpement.html">Aide au développement</a> · épisode 1 · ensuite : <a href="aide-au-developpement-est-elle-inefficace.html">l\'aide au développement est-elle inefficace ?</a>')],
     f'''<p class="chapeau">« Gâchis d'argent public », « scandale » : l'aide publique au développement est depuis quelque temps très décriée, en France comme à l'international. Avant de dire si elle sert à quelque chose, il faut savoir ce que c'est.</p>

  {apd_quoi}

  <h3>D'où vient cet argent, et par où passe-t-il ?</h3>

  <p>En partie de nos impôts. Une autre partie est empruntée sur les marchés financiers par les banques publiques de développement. En France, cette banque, c'est l'Agence française de développement, l'AFD.</p>

  <figure class="figure">
    {apd_circuit()}
    <figcaption>Comme l'AFD est adossée à l'État, elle emprunte à taux bas, puis reprête cet argent. Aux pays les plus pauvres, elle prête à taux très bas ou donne, grâce aux subventions de l'État. Le reste de l'aide passe par les ministères et par les contributions aux organisations internationales, comme la Banque mondiale ou les Nations unies.<span class="src">[schéma, d'après l'animation de Marin Ferry]</span></figcaption>
  </figure>

  <p>L'AFD joue donc un rôle d'intermédiaire : elle fait baisser le coût de l'emprunt pour les pays en développement, tout en restant bénéficiaire. Les intérêts qu'elle reçoit sur ses prêts sont supérieurs à ceux qu'elle verse aux marchés financiers pour rembourser ses propres emprunts.</p>

  <h3>Combien ça coûte ?</h3>

  <p>L'aide publique au développement est un effort de solidarité internationale pour lutter contre la pauvreté. Il coûte aux contribuables, mais peu : en France, moins de 1 % de la dépense publique.</p>

  <figure class="figure">
    {apd_budget}
    <figcaption>Dans le budget de l'État pour 2026, la mission « Aide publique au développement » représente 0,8 % des crédits. Les 21 autres missions, non représentées ici, en font ensemble 16,4 %.<span class="src">[Loi de finances initiale pour 2026, crédits de paiement par mission, hors remboursements et dégrèvements d'impôts · graphique de Marin Ferry · « Charge de la dette » : mission Engagements financiers de l'État]</span></figcaption>
  </figure>

  <h3>Et pourtant, l'aide recule</h3>

  <p>Depuis deux ans, les budgets de l'aide publique au développement diminuent fortement, en France comme ailleurs.</p>

  <figure class="figure">
    {apd_baisse}
    <figcaption>L'aide versée par les cinq plus grands donateurs de l'OCDE. À droite, le recul entre 2023 et 2025. Pour 2025, l'OCDE annonce une baisse de 56,9 % aux États-Unis et de 10,9 % en France.<span class="src">[OCDE, base CAD2a, 2015-2022 · 2023-2025 : estimations de Marin Ferry à partir des évolutions de l'aide totale publiées par l'OCDE]</span></figcaption>
  </figure>

  <p>La cause ? La pression budgétaire dans les pays qui donnent de l'aide, mais aussi un argument souvent répété : l'aide serait inefficace. Est-ce vrai ? La recherche a beaucoup étudié le sujet : c'est <a href="aide-au-developpement-est-elle-inefficace.html">l'épisode 2</a>.</p>''',
     ("Ce qu'elle montre, ce qu'elle ne montre pas",
      ["Ce qu'est l'aide publique au développement : de l'argent public, donné ou prêté.", "D'où vient cet argent et par où il passe : les impôts, l'emprunt de l'AFD, les ministères, les organisations internationales.", "Qu'elle pèse peu dans le budget, et qu'elle recule depuis deux ans."],
      ["Si l'aide est efficace : c'est l'épisode 2.", "Quels pays reçoivent l'aide de la France, et pour quels projets.", "S'il faut augmenter ou réduire ce budget : c'est un choix politique."],
      "Elle montre", "Elle ne montre pas"),
     liste_sources([
       '<strong>OCDE</strong>, base de données CAD2a, « Versements d\'aide (APD) vers les pays et régions » : les versements de 2015 à 2022, en dollars constants de 2022. Accès libre. <a href="https://data-explorer.oecd.org/">data-explorer.oecd.org</a>',
       '<strong>OCDE</strong>, Direction de la coopération pour le développement, « Preliminary official development assistance levels in 2025 », DCD(2026)8, avril 2026 : en 2025, l\'aide recule de 56,9 % aux États-Unis, 17,4 % en Allemagne, 10,9 % en France, 10,8 % au Royaume-Uni et 5,6 % au Japon.',
       '<strong>Loi de finances initiale pour 2026</strong>, crédits de paiement par mission : la part de la mission « Aide publique au développement ».',
       '<strong>Agence française de développement</strong>, émission obligataire de janvier 2026 : le taux auquel l\'AFD emprunte sur les marchés, affiché dans l\'animation de la vidéo.',
     ]),
     f'''<p>Les séries du dernier graphique sont dans le fichier ci-dessous, avec, pour chaque ligne, sa source et son statut : observé, ou estimé.</p>

  <ul>
    <li><a href="../donnees/aide-publique-au-developpement.csv" download>aide-publique-au-developpement.csv</a> : l'aide versée par les cinq plus grands donateurs de l'OCDE, de 2015 à 2025.</li>
  </ul>

  {tableau([
       ["Part de la mission « Aide publique au développement » dans les crédits du budget de l'État, 2026", "0,8 %", "graphique de Marin Ferry, d'après la loi de finances initiale pour 2026 ; non relu par nos soins dans la loi de finances"],
       ["Aide versée par la France en 2022", "10,5 milliards de dollars", "OCDE, base CAD2a ; fichier de données de Marin Ferry"],
       ["Recul de l'aide en 2025 : États-Unis, Allemagne, France, Royaume-Uni, Japon", "− 56,9 %, − 17,4 %, − 10,9 %, − 10,8 %, − 5,6 %", V15 + " : OCDE, DCD(2026)8, données préliminaires, en termes réels"],
       ["Recul de l'aide entre 2023 et 2025 : États-Unis, Allemagne, Royaume-Uni, Japon, France", "− 59 %, − 32 %, − 20 %, − 15 %, − 11 %", "estimations de Marin Ferry : la série CAD2a prolongée avec les évolutions de l'aide totale publiées par l'OCDE ; le taux de 2023 est repris d'une source secondaire"],
     ])}''',
     rel_simple("Marin Ferry"))

# ---- 17. L'aide au développement est-elle inefficace ? (Marin, épisode 2)
def apd_frise():
    """Les trois périodes de la recherche sur l'efficacité de l'aide."""
    X = lambda a: 40 + (a - 1970) * 10
    b = [f'<rect x="{X(1970)}" y="70" width="{X(2000) - X(1970)}" height="44" fill="{BLANC}" stroke="{ENCRE}" stroke-width="1.5"/>',
         f'<rect x="{X(2000)}" y="70" width="{X(2015) - X(2000)}" height="44" fill="{BLANC}" stroke="{ENCRE}" stroke-width="1.5"/>',
         f'<rect x="{X(2015)}" y="70" width="{X(2026) - X(2015)}" height="44" fill="{JAUNE}" stroke="{ENCRE}" stroke-width="1.5"/>']
    for n, a0, a1 in (("1", 1970, 2000), ("2", 2000, 2015), ("3", 2015, 2026)):
        b.append(texte((X(a0) + X(a1)) / 2, 99, n, 20, gras=True))
    for a in (1970, 1980, 1990, 2000, 2010, 2020):
        b.append(f'<line x1="{X(a)}" y1="114" x2="{X(a)}" y2="121" stroke="{ENCRE}"/>' + texte(X(a), 136, str(a), 12, cls="gris"))
    b += [texte(X(1985), 40, "L'aide et la croissance", 14, gras=True), texte(X(1985), 58, "pas de consensus", 13, cls="gris"),
          texte(X(2007.5), 164, "Un effet positif,", 14, gras=True), texte(X(2007.5), 182, "sous conditions", 14, gras=True),
          texte(X(2020.5) - 20, 40, "Des données projet par projet", 14, gras=True), texte(X(2020.5) - 20, 58, "l'aide compte, en moyenne", 13, cls="gris")]
    return svg("ae1", "Trois périodes de recherche : des années 1970 au début des années 2000, l'effet de l'aide sur la croissance, sans consensus ; des années 2000 au milieu des années 2010, un effet positif sous conditions ; depuis dix ans, des données projet par projet.", 640, 196, "".join(b))
def apd_methode():
    """La comparaison que permettent les données localisées."""
    b = [boite(30, 30, 250, 86, [("Près d'un projet d'aide", True), ("des habitants qui vivent", False), ("à proximité", False)], "jaune"),
         boite(360, 30, 250, 86, [("Plus loin", True), ("des habitants qui auront", False), ("un projet plus tard", False)], "clair"),
         f'<line x1="290" y1="73" x2="350" y2="73" stroke="{ENCRE}" stroke-width="3" marker-end="url(#fl)" marker-start="url(#fl)"/>',
         texte(320, 62, "on compare", 13, cls="gris"),
         texte(320, 150, "Si les premiers vont mieux que les seconds, c'est l'effet du projet.", 14, gras=True)]
    return svg("ae2", "La méthode des études récentes : comparer des habitants proches d'un projet d'aide à d'autres, plus éloignés, qui bénéficieront d'un projet plus tard.", 640, 170, "".join(b))
apd_conditions = '''<div class="tuiles">
    <div class="tuile"><p class="quoi">Des pays mieux gouvernés</p><p>L'aide semble plus efficace quand elle va là où elle est mieux utilisée. <span class="crochet long">Burnside et Dollar, 2000</span> <span class="crochet long">Angeles et Neanidis, 2009</span></p></div>
    <div class="tuile"><p class="quoi">Des pays plus vulnérables</p><p>Au changement climatique et aux conflits : l'aide finance la reconstruction et sert de filet de sécurité. <span class="crochet long">Guillaumont et Chauvet, 2001</span> <span class="crochet long">Collier et Hoeffler, 2004</span></p></div>
    <div class="tuile"><p class="quoi">Des donateurs coordonnés</p><p>Quand les donateurs se coordonnent, on évite les doublons et le gaspillage. <span class="crochet long">Djankov, Montalvo et Reynal-Querol, 2009</span></p></div>
  </div>'''
apd_resultats = '''<div class="tuiles">
    <div class="tuile jaune"><p class="quoi">Santé</p><p>L'aide <strong>réduit la mortalité infantile</strong> et <strong>la dénutrition</strong>.</p></div>
    <div class="tuile jaune"><p class="quoi">Éducation</p><p>Elle <strong>améliore l'accès à l'éducation</strong>.</p></div>
    <div class="tuile jaune"><p class="quoi">Services publics</p><p>Elle <strong>réduit les inégalités d'accès</strong> aux services publics, notamment pour les plus vulnérables.</p></div>
    <div class="tuile jaune"><p class="quoi">Économie locale</p><p>Elle <strong>favorise l'activité des entreprises</strong> proches des projets, notamment grâce à de meilleures infrastructures.</p></div>
  </div>'''

page("aide-au-developpement-est-elle-inefficace.html", "L'aide au développement est-elle inefficace ?",
     "Ce n'est pas ce que disent les études récentes : en moyenne, les projets d'aide comptent pour les populations locales. Trois périodes de recherche, expliquées en images, avec les sources de la vidéo de Marin Ferry.",
     "Aide au développement · épisode 2 · sortie le mardi 29 décembre",
     "",
     "sortie le mardi 29 décembre 2026",
     [("La question", "L'aide publique au développement est accusée d'être inutile. Ces accusations sont-elles fondées ?"),
      ("La réponse", "Ce n'est pas ce que disent les études récentes. Depuis une dizaine d'années, des données localisées projet par projet montrent qu'en moyenne l'aide réduit la mortalité infantile et la dénutrition, améliore l'accès à l'éducation et favorise l'activité des entreprises proches des projets."),
      ("Résumé", "« Dépenses inutiles », « gaspillage » : l'aide publique au développement est très fortement remise en cause depuis près d'un an. Or son efficacité est un des thèmes les plus étudiés en économie du développement. Ces travaux s'analysent en trois périodes. Des années 1970 au début des années 2000, la recherche étudie l'effet de l'aide sur la croissance, sans parvenir à un consensus : selon les études, l'effet est nul ou positif. Des années 2000 au milieu des années 2010, avec de meilleures données et de meilleures méthodes, les études trouvent des effets positifs, mais sous conditions : des pays mieux gouvernés, des pays plus vulnérables, des donateurs qui se coordonnent. Depuis dix ans, on dispose de données localisées pour chaque projet : en moyenne, l'aide réduit la mortalité infantile et la dénutrition, améliore l'accès à l'éducation, réduit les inégalités d'accès aux services publics et favorise l'activité des entreprises. Réduire l'aide est donc un choix politique : l'argument de son inefficacité ne correspond pas à ce que disent les études récentes."),
      ("Avec", MF),
      ("Relecture scientifique", 'Script relu et validé par <a class="chercheur" href="https://sites.google.com/site/lisachauvetdial/home">Lisa Chauvet</a>, Professeure des Universités, Université Paris 1 Panthéon-Sorbonne'),
      ("Sources principales", '<span class="crochet long"><a href="https://doi.org/10.1257/aer.90.4.847">Burnside et Dollar, 2000, American Economic Review</a></span> <span class="crochet long"><a href="https://doi.org/10.1016/j.worlddev.2017.12.022">Kotsadam et al., 2018, World Development</a></span>'),
      ("La limite", "Ce sont des effets moyens. Les travaux plus anciens, qui cherchaient un effet sur la croissance des pays, n'ont pas trouvé de consensus, puis des effets positifs sous conditions : pays mieux gouvernés, pays plus vulnérables, donateurs coordonnés."),
      ("Thème", '<a href="aide-au-developpement.html">Aide au développement</a> · épisode 2 · avant : <a href="aide-au-developpement-c-est-quoi.html">l\'aide publique au développement, c\'est quoi ?</a>')],
     f'''<p class="chapeau">« Dépenses inutiles », « gaspillage » : l'aide publique au développement est, depuis près d'un an, très fortement remise en cause, à commencer par sa supposée inefficacité. Ça tombe bien : l'efficacité de l'aide est un des thèmes les plus étudiés en économie du développement.</p>

  <figure class="figure">
    {apd_frise()}
    <figcaption>Les travaux sur l'efficacité de l'aide s'analysent en trois grandes périodes.<span class="src">[frise, d'après l'animation de Marin Ferry]</span></figcaption>
  </figure>

  <h3>1. Des années 1970 au début des années 2000 : pas de consensus</h3>

  <p>Peu après les indépendances, la recherche étudie l'effet de l'aide sur la croissance des pays qui la reçoivent, sans parvenir à un consensus : selon les études, l'effet est soit nul, soit positif.</p>

  <h3>2. Des années 2000 au milieu des années 2010 : un effet positif, sous conditions</h3>

  <p>Avec de meilleures données et de meilleures méthodes, les études trouvent des effets positifs, mais pas partout ni toujours.</p>

  {apd_conditions}

  <h3>3. Les dix dernières années : des données projet par projet</h3>

  <p>On dispose désormais de données localisées pour chaque projet d'aide. Elles permettent de comparer des personnes qui vivent près d'un projet à d'autres, plus éloignées, qui bénéficieront d'un projet plus tard.</p>

  <figure class="figure">
    {apd_methode()}
    <figcaption>C'est par exemple ce que fait une étude sur les projets d'aide et la mortalité infantile au Nigeria.<span class="src">[illustration de la méthode · exemple : Kotsadam et al., 2018, World Development]</span></figcaption>
  </figure>

  <p>Résultat : en moyenne, l'aide publique au développement change la vie des personnes qui vivent près des projets.</p>

  {apd_resultats}

  <div class="principe"><p>C'est ce que montre aujourd'hui l'essentiel de la recherche : les projets d'aide comptent pour les populations locales.</p></div>

  <p>Réduire l'aide est donc un choix politique, car l'argument de son inefficacité ne correspond pas à ce que disent les études récentes. Pour rappel, l'aide publique au développement représente moins de 1 % de la dépense publique en France : c'est peu pour nous, mais d'après la recherche, cela fait une vraie différence pour les pays qui la reçoivent. Ce qu'est l'aide et comment elle est financée, c'est <a href="aide-au-developpement-c-est-quoi.html">l'épisode 1</a>.</p>''',
     ("Ce qu'elle montre, ce qu'elle ne montre pas",
      ["Que la recherche sur l'efficacité de l'aide a changé de question et de méthode en cinquante ans.", "Que les études récentes, projet par projet, trouvent en moyenne des effets sur la santé, l'éducation et l'activité locale.", "Que l'argument de l'inefficacité ne correspond pas à ces études."],
      ["Que chaque projet d'aide fonctionne : ce sont des effets moyens.", "Que l'aide fait croître l'économie des pays qui la reçoivent : là-dessus, les travaux anciens ne s'accordent pas.", "S'il faut augmenter ou réduire l'aide : c'est un choix politique."],
      "Elle montre", "Elle ne montre pas"),
     liste_sources([
       '<strong>Burnside C. et Dollar D.</strong>, « Aid, Policies, and Growth », <em>American Economic Review</em>, vol. 90, n° 4, 2000. <a href="https://doi.org/10.1257/aer.90.4.847">doi.org/10.1257/aer.90.4.847</a>',
       '<strong>Guillaumont P. et Chauvet L.</strong>, « Aid and Performance: A Reassessment », <em>Journal of Development Studies</em>, vol. 37, n° 6, 2001. <a href="https://doi.org/10.1080/713601083">doi.org/10.1080/713601083</a>',
       '<strong>Collier P. et Hoeffler A.</strong>, « Aid, policy and growth in post-conflict societies », <em>European Economic Review</em>, vol. 48, n° 5, 2004. <a href="https://doi.org/10.1016/j.euroecorev.2003.11.005">doi.org/10.1016/j.euroecorev.2003.11.005</a>',
       '<strong>Angeles L. et Neanidis K.</strong>, « Aid effectiveness: the role of the local elite », <em>Journal of Development Economics</em>, vol. 90, n° 1, 2009. <a href="https://doi.org/10.1016/j.jdeveco.2008.05.002">doi.org/10.1016/j.jdeveco.2008.05.002</a>',
       '<strong>Djankov S., Montalvo J. et Reynal-Querol M.</strong>, « Aid with multiple personalities », <em>Journal of Comparative Economics</em>, vol. 37, n° 2, 2009. <a href="https://doi.org/10.1016/j.jce.2008.09.005">doi.org/10.1016/j.jce.2008.09.005</a>',
       '<strong>Kotsadam A. et al.</strong>, « Development aid and infant mortality. Micro-level evidence from Nigeria », <em>World Development</em>, vol. 105, 2018. <a href="https://doi.org/10.1016/j.worlddev.2017.12.022">doi.org/10.1016/j.worlddev.2017.12.022</a>',
     ]),
     None,
     [("Écriture du script", "Marin Ferry", "fait"), ("Relecture scientifique", "Lisa Chauvet", "fait"), ("Tournage et montage", "comité", "fait"),
      ("Accord du chercheur sur la version montée", "Marin Ferry", "fait")])


# =====================================================================================
# 15. Pourquoi la corruption varie-t-elle d'un pays à l'autre ? (Andrea, corruption épisode 3)
# Tout vient du dossier Andrea/Video-3 (script-tournage.tex, sources) et du montage Andrea/montage/corruption3-v1.
# Chiffres vérifiés le 26 décembre 2026 dans les PDF du dossier Sources. Les points du nuage sont relevés
# sur la figure 1 de Svensson (2005) : PIB réel par habitant en 1995, indice Control of Corruption 2002.
C3_PTS = [(277, 2.27), (326, 2.39), (540, 2.85), (737, 2.36), (737, 2.5), (786, 4.41), (901, 3.84), (1131, 2.39), (1263, 2.24), (1296, 2.64), (1329, 4.39), (1361, 3.74), (1394, 2.53), (1723, 3.91), (1723, 4.2), (1756, 4.41), (1789, 2.39), (1789, 2.53), (1937, 2.27), (2117, 2.75), (2167, 2.64), (2183, 2.39), (2610, 1.62), (2692, 3.08), (2807, 3.52), (2972, 2.91), (3037, 2.27), (3070, 3.35), (3202, 2.17), (3530, 3.4), (3810, 2.95), (3826, 3.2), (3859, 3.51), (3925, 2.88), (4220, 3.03), (4352, 2.28), (4401, 3.45), (4418, 2.7), (4746, 4.41), (4943, 2.84), (5026, 1.79), (5141, 1.62), (5173, 2.76), (5239, 2.63), (5239, 3.58), (5321, 2.87), (5519, 2.97), (5666, 2.73), (5666, 3.28), (5831, 2.15), (5896, 2.67), (6061, 1.74), (6192, 2.4), (6192, 2.75), (6258, 3.75), (6357, 3.82), (6422, 2.87), (6882, 2.54), (6915, 1.98), (6915, 3.44), (7063, 3.58), (7112, 3.31), (7425, 2.26), (7507, 1.84), (7802, 3.47), (7868, 3.35), (8427, 3.47), (8460, 3.07), (8723, 1.9), (8854, 3.05), (8953, 0.95), (9150, 2.11), (9281, 1.71), (9446, 1.98), (9478, 2.54), (9758, 1.3), (10004, 2.22), (10662, 3.27), (11664, 2.1), (11812, 1.96), (12255, 1.93), (12255, 3.3), (12748, 1.92), (13455, 2.11), (13521, 1.17), (14309, 2.17), (14605, 1.21), (15525, 1.04), (15591, 1.69), (16150, 0.25), (16511, 1.09), (18154, 0.25), (18499, 0.83), (18762, 0.25), (18795, 1.21), (19074, 0.14), (19732, 0.14), (19830, 1.58), (20060, 0.53), (20225, 1.05), (20487, 1.7), (21112, 0.93), (21868, 0.28), (22837, 0.59), (23084, 0.47), (23347, 2.57), (23379, 1.44), (23807, 2.6), (24201, 2.6), (24464, 0.33), (24940, 0.5), (25713, 0.23), (26008, 0.98), (26468, 0.23), (29196, 0.73), (35144, 0.5)]
C3_NOMMES = (("Argentine", 10662, 3.27, 11, 5, "start"), ("Russie", 7112, 3.31, -11, 5, "end"), ("Venezuela", 6915, 3.44, 0, -12, "middle"))

def echelle_ipc3():
    """L'échelle de l'Indice de perception de la corruption, avec les deux bouts du classement 2025."""
    x0, x1, y = 40, 600, 70
    X = lambda v: x0 + v / 100 * (x1 - x0)
    b = [f'<rect x="{x0}" y="{y}" width="{x1-x0}" height="22" fill="none" stroke="{ENCRE}" stroke-width="1.5"/>',
         f'<rect x="{X(9):.1f}" y="{y}" width="{X(89)-X(9):.1f}" height="22" fill="{JAUNE}" stroke="{ENCRE}" stroke-width="1.5"/>']
    for v in (0, 25, 50, 75, 100):
        b.append(f'<line x1="{X(v):.1f}" y1="{y+22}" x2="{X(v):.1f}" y2="{y+30}" stroke="{ENCRE}"/>' + texte(X(v), y + 46, str(v), 13, cls="gris"))
    b.append(fleche(X(9), 30, X(9), y - 4, 2)); b.append(texte(X(9) - 10, 22, "Somalie, Soudan du Sud : 9", 15, anchor="start", gras=True))
    b.append(fleche(X(89), 30, X(89), y - 4, 2)); b.append(texte(X(89) + 10, 22, "Danemark : 89", 15, anchor="end", gras=True))
    b.append(texte(x0, y + 72, "très corrompu", 14, anchor="start", gras=True))
    b.append(texte(x1, y + 72, "très propre", 14, anchor="end", gras=True))
    return svg("v1", "Indice de perception de la corruption 2025 : 89 sur 100 pour le Danemark, premier du classement, 9 pour la Somalie et le Soudan du Sud, derniers.", 640, 160, "".join(b))

def nuage_c3(uid, titre, nommes=False):
    """Le nuage de la figure 1 de Svensson (2005) : un point par pays, le revenu en abscisse (échelle
    logarithmique, pour que la courbe de l'article devienne une droite), la corruption en ordonnée."""
    import math
    x0, x1, y0, y1 = 70, 600, 330, 40
    X = lambda g: x0 + (math.log(g) - math.log(230)) / (math.log(38000) - math.log(230)) * (x1 - x0)
    Y = lambda c: y0 - c / 4.6 * (y0 - y1)
    reg = lambda g: 7.852 - 0.638 * math.log(g)
    b = [f'<line x1="{x0}" y1="{y0}" x2="{x1+18}" y2="{y0}" stroke="{ENCRE}" stroke-width="2" marker-end="url(#fl)"/>',
         f'<line x1="{x0}" y1="{y0}" x2="{x0}" y2="{y1-16}" stroke="{ENCRE}" stroke-width="2" marker-end="url(#fl)"/>']
    for g, lab in ((300, "300 $"), (1000, "1 000 $"), (3000, "3 000 $"), (10000, "10 000 $"), (30000, "30 000 $")):
        b.append(f'<line x1="{X(g):.1f}" y1="{y0}" x2="{X(g):.1f}" y2="{y0+6}" stroke="{ENCRE}"/>' + texte(round(X(g), 1), y0 + 22, lab, 12, cls="gris"))
    b.append(f'<line x1="{X(300):.1f}" y1="{Y(reg(300)):.1f}" x2="{X(35000):.1f}" y2="{Y(reg(35000)):.1f}" stroke="{JAUNE}" stroke-width="8"/>')
    b.append(f'<line x1="{X(300):.1f}" y1="{Y(reg(300)):.1f}" x2="{X(35000):.1f}" y2="{Y(reg(35000)):.1f}" stroke="{ENCRE}" stroke-width="1.5"/>')
    for g, c in C3_PTS:
        b.append(f'<circle cx="{X(g):.1f}" cy="{Y(c):.1f}" r="3.6" fill="{ENCRE}"/>')
    if nommes:
        for nom, g, c, dx, dy, anc in C3_NOMMES:
            b.append(f'<circle cx="{X(g):.1f}" cy="{Y(c):.1f}" r="6" fill="{JAUNE}" stroke="{ENCRE}" stroke-width="2"/>')
        for nom, g, c, dx, dy, anc in C3_NOMMES:
            w = 8.4 * len(nom) + 10; xt = X(g) + dx; xr = xt if anc == "start" else xt - w if anc == "end" else xt - w / 2
            b.append(f'<rect x="{xr - 5 if anc == "start" else xr + 5 if anc == "end" else xr:.1f}" y="{Y(c) + dy - 15:.1f}" width="{w:.1f}" height="20" fill="{JAUNE}"/>')
            b.append(texte(round(xt, 1), round(Y(c) + dy, 1), nom, 14, anchor=anc, gras=True))
    b.append(texte(x0 + 10, y1 - 14, "plus corrompu", 13, anchor="start", gras=True))
    b.append(texte(x1 + 18, y0 + 46, "revenu par habitant : plus riche →", 13, anchor="end", gras=True))
    return svg(uid, titre, 640, 388, "".join(b))

suspects_c3 = '''<div class="tuiles">
    <div class="tuile"><p class="quoi">L'histoire</p><p>Une étude de 2000 trouve <strong>moins de corruption perçue</strong> dans les pays de tradition protestante et dans les anciennes colonies britanniques. <span class="crochet">Treisman, 2000</span></p></div>
    <div class="tuile"><p class="quoi">Les institutions</p><p>Le fait que la démocratie soit <strong>installée depuis plusieurs décennies</strong>, ou même la façon d'élire les députés. <span class="crochet">Treisman, 2000</span> <span class="crochet long">Persson, Tabellini et Trebbi, 2003</span></p></div>
    <div class="tuile"><p class="quoi">L'éducation</p><p>Là où on va le plus à l'école, on observe moins de corruption. Même entre États américains : <strong>les plus diplômés ont moins d'agents publics condamnés</strong> pour des faits de corruption. <span class="crochet">Svensson, 2005</span> <span class="crochet">Glaeser et Saks, 2006</span></p></div>
    <div class="tuile"><p class="quoi">La presse</p><p>Là où elle est plus libre, <strong>la corruption paraît plus faible</strong>. <span class="crochet">Brunetti et Weder, 2003</span></p></div>
  </div>'''

tri_c3 = '''<div class="tuiles">
    <div class="tuile jaune"><p class="quoi">Ce qui résiste le mieux</p><p><strong>L'État de droit</strong> : des règles qui s'appliquent vraiment à tous. Ressortent aussi, entre autres, <strong>l'éducation</strong> et <strong>la part de femmes au Parlement</strong>.</p></div>
    <div class="tuile"><p class="quoi">Ce qui ne résiste pas</p><p><strong>La religion</strong> et <strong>le passé colonial</strong> ne ressortent plus nettement. Même <strong>la liberté de la presse</strong> ne résiste pas à ce tri.</p></div>
  </div>'''

page("pourquoi-la-corruption-varie.html", "Pourquoi la corruption varie-t-elle d'un pays à l'autre ?",
     "La richesse compte, mais pas seulement : à revenu égal, les écarts restent grands. L'État de droit, l'éducation ou une démocratie ancienne reviennent souvent, mais ce sont surtout des corrélations. Résumé, explication en images et sources de la vidéo d'Andrea Rouchon.",
     "Corruption · épisode 3 · à paraître le vendredi 1<sup>er</sup> janvier",
     "",
     "à paraître le vendredi 1<sup>er</sup> janvier 2027",
     [("La question", "89 sur 100 pour le Danemark, 9 pour la Somalie et le Soudan du Sud : pourquoi la corruption semble-t-elle varier autant d'un pays à l'autre ?"),
      ("La réponse", "La richesse compte, mais pas seulement. L'État de droit, l'éducation ou une démocratie ancienne reviennent souvent dans les études, avec un poids qui change selon le niveau de corruption du pays. Mais qui pèse le plus, et dans quel sens ? On ne sait pas encore le dire."),
      ("Résumé", "Dans le dernier classement mondial de Transparency International, les écarts entre les pays sont immenses. Premier suspect : la richesse. Plus un pays est riche, moins il est jugé corrompu, mais ce lien ne dit pas qui entraîne qui, et à revenu égal les pays restent très dispersés. Les chercheurs ont donc d'autres suspects : l'histoire, les institutions, l'éducation, la presse. Problème : la liste change d'une étude à l'autre. Deux économistes ont fait le tri entre 36 explications possibles, sur 123 pays : ce qui résiste le mieux, c'est l'État de droit ; la religion, le passé colonial et même la liberté de la presse ne résistent pas. Avec une autre mesure, des affaires de pots-de-vin poursuivies en justice plutôt que des opinions, l'effet de la presse libre revient. Et la culture ? Dans un jeu de laboratoire à Oxford, les étudiants de licence venus de pays jugés plus corrompus versaient ou acceptaient plus souvent un pot-de-vin, mais pas ceux de master ou de doctorat : les normes du pays d'origine peuvent peser en partie, et changer avec le contexte."),
      ("Avec", AR_L),
      ("Sources principales", '<span class="crochet long"><a href="https://www.transparency.org/en/cpi/2025">Transparency International, Indice de perception de la corruption 2025</a></span> <span class="crochet long"><a href="https://doi.org/10.1257/089533005774357860">Svensson, 2005, Journal of Economic Perspectives</a></span> <span class="crochet long"><a href="https://doi.org/10.1016/j.worlddev.2018.05.013">Jetter et Parmeter, 2018, World Development</a></span>'),
      ("La limite", "Il s'agit surtout de corrélations : un suspect n'est pas un coupable. Une presse plus libre fait-elle reculer la corruption, ou les pays les moins corrompus laissent-ils la presse plus libre ? Difficile à trancher. Et la plupart de ces études mesurent la corruption perçue, pas la corruption elle-même : c'était le sujet de l'épisode 2."),
      ("Thème", '<a href="corruption.html">Corruption</a> · épisode 3 · avant : <a href="peut-on-mesurer-la-corruption.html">peut-on mesurer la corruption ?</a>')],
     f'''<p class="chapeau">89 sur 100 pour le Danemark, 9 pour la Somalie et le Soudan du Sud : dans l'Indice de perception de la corruption 2025, les écarts entre les pays sont immenses <span class="crochet long">Transparency International, février 2026</span>. Pourquoi la corruption semble-t-elle varier autant d'un pays à l'autre ?</p>

  <figure class="figure">
    {echelle_ipc3()}
    <figcaption>Les deux bouts du classement 2025, sur 182 pays et territoires : 0 pour un secteur public perçu comme très corrompu, 100 pour un secteur public perçu comme très propre.<span class="src">[Transparency International, Indice de perception de la corruption 2025]</span></figcaption>
  </figure>

  <h3>Premier suspect : la richesse</h3>

  <p>Sur ce graphique, chaque point est un pays. Plus un pays est riche, moins il est jugé corrompu.</p>

  <figure class="figure">
    {nuage_c3("v2", "Nuage de points : chaque point est un pays. Plus le revenu par habitant est élevé, plus la corruption mesurée est faible.")}
    <figcaption>En abscisse, le revenu par habitant (PIB réel par habitant en 1995) ; en ordonnée, la corruption (indice Control of Corruption de la Banque mondiale, 2002). Les points sont relevés sur la figure de l'article, à la précision du dessin. L'axe du revenu est gradué de façon à ce que chaque graduation multiplie le revenu par trois environ.<span class="src">[D'après Svensson, 2005, figure 1]</span></figcaption>
  </figure>

  <p>Mais attention : ce lien ne dit pas qui entraîne qui. La richesse aide peut-être à combattre la corruption. Mais la corruption, elle aussi, freine l'économie, et peut empêcher un pays de s'enrichir <span class="crochet">Olken et Pande, 2012</span>.</p>

  <h3>À revenu égal, les points s'étalent</h3>

  <p>Et le revenu n'explique pas tout. À revenu égal, les pays restent dispersés de part et d'autre de la droite.</p>

  <figure class="figure">
    {nuage_c3("v3", "Le même nuage de points, avec trois pays entourés : l'Argentine, la Russie et le Venezuela sont au-dessus de la droite, plus corrompus que ce que leur revenu laisserait prévoir.", True)}
    <figcaption>L'Argentine, la Russie ou le Venezuela sont plus corrompus que ce que leur revenu laisserait prévoir. La plupart des pays d'Afrique subsaharienne, eux, sont proches de la droite : au niveau attendu.<span class="src">[D'après Svensson, 2005, figure 1]</span></figcaption>
  </figure>

  <h3>D'autres suspects</h3>

  <p>Alors, à revenu égal, qu'est-ce qui joue ? Les chercheurs ont d'autres suspects. Mais un suspect n'est pas un coupable : ces études repèrent des liens, pas des preuves.</p>

  {suspects_c3}

  <h3>Le tri de deux économistes</h3>

  <p>Problème : la liste des explications possibles change d'une étude à l'autre. Deux économistes ont donc fait le tri <span class="crochet">Jetter et Parmeter, 2018</span>.</p>

  <div class="tuiles">
    <div class="tuile jaune"><div class="chiffre">36</div><p class="quoi">explications possibles</p><p>Celles que les études précédentes avaient avancées.</p></div>
    <div class="tuile"><div class="chiffre">123</div><p class="quoi">pays</p><p>Comparés avec la même mesure de la corruption.</p></div>
    <div class="tuile"><div class="chiffre">69 milliards</div><p class="quoi">de combinaisons, à peu près</p><p>Chaque explication peut être gardée ou écartée : 2 multiplié 36 fois par lui-même.</p></div>
  </div>

  {tri_c3}

  <p>Mais avec une autre mesure, des affaires de pots-de-vin poursuivies en justice plutôt que des opinions, l'effet de la presse libre revient, avec à ses côtés celui d'une démocratie ancienne et de la place des femmes au Parlement. Et le pétrole va avec plus de corruption <span class="crochet">Escresa et Picci, 2020</span>.</p>

  <h3>Et la culture ?</h3>

  <p>À Oxford, dans un jeu de laboratoire, des étudiants de 34 pays pouvaient verser ou accepter un pot-de-vin. En licence, en moyenne, ceux qui venaient d'un pays jugé plus corrompu le faisaient plus souvent. Pas en master ou en doctorat. Et ces pratiques sont moins fréquentes quand le nombre d'années passées au Royaume-Uni est plus élevé. Les auteurs en concluent que les normes du pays d'origine peuvent peser en partie, mais qu'elles peuvent changer avec le contexte <span class="crochet">Barr et Serra, 2010</span>.</p>

  <h3>Surtout des corrélations</h3>

  <p>Une presse plus libre fait-elle reculer la corruption, ou les pays les moins corrompus laissent-ils la presse plus libre ? Difficile à trancher.</p>

  <p>Alors, pourquoi de tels écarts ? La richesse compte, mais pas seulement. L'État de droit, l'éducation ou une démocratie ancienne reviennent souvent, avec un poids qui change en fonction du niveau de corruption du pays <span class="crochet">Billger et Goel, 2009</span>. Mais qui pèse le plus, et dans quel sens ? On ne sait pas encore le dire. Reste à savoir ce que la corruption coûte à l'économie : c'est le sujet de l'épisode 4.</p>''',
     ("Ce qu'elle montre, ce qu'elle ne montre pas",
      ["Que les pays plus riches sont, en moyenne, jugés moins corrompus, mais qu'à revenu égal les écarts restent grands.", "Que la liste des explications change d'une étude à l'autre, et que l'État de droit est ce qui résiste le mieux quand on les confronte toutes.", "Que les normes du pays d'origine peuvent peser en partie, et changer avec le contexte."],
      ["Ce qui cause la corruption : ces études repèrent des liens, pas des preuves.", "Quel facteur pèse le plus, ni dans quel sens : on ne sait pas encore le dire.", "Ce que la corruption coûte à l'économie : c'est l'épisode 4."],
      "Elle montre", "Elle ne montre pas"),
     liste_sources([
       '<strong>Transparency International</strong>, <em>Corruption Perceptions Index 2025</em>, février 2026 : les notes du Danemark (89), de la Somalie et du Soudan du Sud (9). Accès libre. <a href="https://www.transparency.org/en/cpi/2025">transparency.org/en/cpi/2025</a>',
       '<strong>Svensson J.</strong>, « Eight Questions about Corruption », <em>Journal of Economic Perspectives</em>, vol. 19, n° 3, 2005, p. 19-42. Le nuage de points (figure 1), l\'Argentine, la Russie, le Venezuela et l\'Afrique subsaharienne. Accès libre. <a href="https://doi.org/10.1257/089533005774357860">doi.org/10.1257/089533005774357860</a>',
       '<strong>Olken B. A. et Pande R.</strong>, « Corruption in Developing Countries », <em>Annual Review of Economics</em>, vol. 4, 2012, p. 479-509. Le lien entre richesse et corruption peut aller dans les deux sens. <a href="https://doi.org/10.1146/annurev-economics-080511-110917">doi.org/10.1146/annurev-economics-080511-110917</a>',
       '<strong>Treisman D.</strong>, « The causes of corruption: a cross-national study », <em>Journal of Public Economics</em>, vol. 76, 2000, p. 399-457. Tradition protestante, anciennes colonies britanniques, démocratie ancienne. <a href="https://doi.org/10.1016/S0047-2727(99)00092-4">doi.org/10.1016/S0047-2727(99)00092-4</a>',
       '<strong>Persson T., Tabellini G. et Trebbi F.</strong>, « Electoral Rules and Corruption », <em>Journal of the European Economic Association</em>, vol. 1, n° 4, 2003, p. 958-989. La façon d\'élire les députés. <a href="https://doi.org/10.1162/154247603322493203">doi.org/10.1162/154247603322493203</a>',
       '<strong>Glaeser E. L. et Saks R. E.</strong>, « Corruption in America », <em>Journal of Public Economics</em>, vol. 90, 2006, p. 1053-1072. Les agents publics condamnés pour corruption, par État américain. <a href="https://doi.org/10.1016/j.jpubeco.2005.08.007">doi.org/10.1016/j.jpubeco.2005.08.007</a>',
       '<strong>Brunetti A. et Weder B.</strong>, « A free press is bad news for corruption », <em>Journal of Public Economics</em>, vol. 87, 2003, p. 1801-1824. <a href="https://doi.org/10.1016/S0047-2727(01)00186-4">doi.org/10.1016/S0047-2727(01)00186-4</a>',
       '<strong>Jetter M. et Parmeter C. F.</strong>, « Sorting through global corruption determinants: Institutions and education matter – Not culture », <em>World Development</em>, vol. 109, 2018, p. 279-294. Le tri entre 36 explications, sur 123 pays. <a href="https://doi.org/10.1016/j.worlddev.2018.05.013">doi.org/10.1016/j.worlddev.2018.05.013</a>',
       '<strong>Escresa L. et Picci L.</strong>, « The determinants of cross-border corruption », <em>Public Choice</em>, vol. 184, 2020, p. 351-378. La mesure par les affaires poursuivies en justice. <a href="https://doi.org/10.1007/s11127-019-00764-7">doi.org/10.1007/s11127-019-00764-7</a>',
       '<strong>Barr A. et Serra D.</strong>, « Corruption and culture: An experimental analysis », <em>Journal of Public Economics</em>, vol. 94, 2010, p. 862-869. Le jeu de laboratoire d\'Oxford. <a href="https://doi.org/10.1016/j.jpubeco.2010.07.006">doi.org/10.1016/j.jpubeco.2010.07.006</a>',
       '<strong>Billger S. M. et Goel R. K.</strong>, « Do existing corruption levels matter in controlling corruption? Cross-country quantile regression estimates », <em>Journal of Development Economics</em>, vol. 90, 2009, p. 299-305. Un poids qui change selon le niveau de corruption du pays. <a href="https://doi.org/10.1016/j.jdeveco.2008.07.006">doi.org/10.1016/j.jdeveco.2008.07.006</a>',
       '<strong>Jain A. K.</strong>, « Corruption: A Review », <em>Journal of Economic Surveys</em>, vol. 15, n° 1, 2001, p. 71-121. <a href="https://doi.org/10.1111/1467-6419.00133">doi.org/10.1111/1467-6419.00133</a>',
     ]),
     tableau([
       ["Note du Danemark, Indice de perception de la corruption 2025", "89 sur 100", "vérifié dans la source le 26 décembre 2026 : rapport CPI 2025, Transparency International ; premier du classement"],
       ["Note de la Somalie et du Soudan du Sud", "9 sur 100", "idem ; derniers du classement, sur 182 pays et territoires"],
       ["Le nuage de points", "un point par pays", "vérifié dans la source le 26 décembre 2026 : Svensson, 2005, figure 1 ; PIB réel par habitant en 1995, indice Control of Corruption 2002 ; les points de la vidéo et de cette page sont relevés sur la figure"],
       ["Argentine, Russie, Venezuela", "plus corrompus que leur revenu ne le laisserait prévoir", "idem ; l'article dit « relativement corrompus compte tenu de leur niveau de revenu »"],
       ["Explications passées au tri", "36, sur 123 pays", "vérifié dans la source le 26 décembre 2026 : Jetter et Parmeter, 2018"],
       ["Combinaisons possibles", "68 719 476 736, soit près de 69 milliards", "idem ; les auteurs ne les estiment pas toutes une à une : leur méthode en parcourt un grand nombre"],
       ["Ce qui ressort du tri", "État de droit, efficacité du gouvernement, urbanisation, part de femmes au Parlement, durée de l'école primaire", "idem ; la vidéo cite l'État de droit, l'éducation et les femmes au Parlement, « entre autres »"],
       ["Affaires de pots-de-vin poursuivies en justice", "corruption entre pays, 2000 à 2014", "vérifié dans la source le 26 décembre 2026 : Escresa et Picci, 2020 ; des trois liens cités, celui avec la part de femmes au Parlement est le moins solide"],
       ["Agents publics condamnés aux États-Unis", "par État, 1976 à 2002", "vérifié dans la source le 26 décembre 2026 : Glaeser et Saks, 2006 ; condamnations fédérales rapportées à la population"],
       ["Le jeu d'Oxford", "195 participants, 34 pays", "vérifié dans la source le 26 décembre 2026 : Barr et Serra, 2010, expérience de 2005 ; le résultat sur les années passées au Royaume-Uni réunit les expériences de 2005 et de 2007 et porte sur les étudiants non britanniques"],
     ]),
     [("Écriture du script", "Andrea Rouchon", "fait"), ("Tournage et montage", "comité", "fait"),
      ("Accord du chercheur sur la version montée", "Andrea Rouchon", "en cours")])

# =====================================================================================
# 16. La France dépense-t-elle plus que les autres pour l'école ? (Marine, dépenses d'éducation 1)
# Tout vient du dossier Marine (Depense_educ.docx, Dep_Educ1_coulisse.csv, Depeduc1_1 à 3.png, tableaux de l'OCDE,
# note de la DEPP) et du montage Marine/montage/depeduc-v1. Chiffres vérifiés le 29 décembre 2026 dans la note de
# la DEPP, le classeur de l'OCDE (tableaux C1.4 et C1.5) et le chapitre 3 de l'IPP.
DEPP_2642 = "https://www.education.gouv.fr/depp/en-2025-1992-milliards-d-euros-consacres-l-education-soit-67-du-pib-506005"
OCDE_RSE26 = "https://www.oecd.org/fr/publications/regards-sur-l-education-2026_cba0b622-fr.html"
IPP_CAS = "https://www.ipp.eu/publication/retraites-des-fonctionnaires-detat-faut-il-changer-la-convention-comptable/"
PALE_DE = "#DDD9CC"

def barres_de(uid, titre, rows, vmax, repere=None):
    """Barres verticales à partir de 0. rows = [(nom, valeur, style)] avec style "jaune", "noir" ou "pale" ;
    repere = valeur de la ligne en tirets (la moyenne de l'OCDE)."""
    x0, x1, y0, y1 = 40, 600, 250, 50
    Y = lambda v: y0 - v / vmax * (y0 - y1)
    n = len(rows); pas = (x1 - x0) / n; lb = min(130, pas * 0.6)
    b = []
    for i, (nom, v, style) in enumerate(rows):
        cx = x0 + pas * (i + 0.5); pale = style == "pale"
        fill = JAUNE if style == "jaune" else PALE_DE if pale else ENCRE
        b.append(f'<rect x="{cx - lb / 2:.1f}" y="{Y(v):.1f}" width="{lb:.1f}" height="{y0 - Y(v):.1f}" fill="{fill}"' + ('' if pale else f' stroke="{ENCRE}" stroke-width="1.5"') + '/>')
        yv = Y(repere) if repere and 0 < repere - v < vmax * 0.08 else Y(v)   # juste sous la ligne en tirets : le chiffre passe au-dessus
        b.append(texte(round(cx, 1), round(yv - 10, 1), fr(v, 1) + " %", 20, gras=not pale, cls="gris" if pale else ""))
        for k, l in enumerate(nom.split("\n")):
            b.append(texte(round(cx, 1), y0 + 24 + 18 * k, l, 15, gras=not pale, cls="gris" if pale else ""))
    if repere:
        b.append(f'<line x1="{x0}" y1="{Y(repere):.1f}" x2="{x1}" y2="{Y(repere):.1f}" stroke="{ENCRE}" stroke-width="1.5" stroke-dasharray="6 5"/>')
    b.append(f'<line x1="{x0}" y1="{y0}" x2="{x1}" y2="{y0}" stroke="{ENCRE}" stroke-width="2"/>')
    return svg(uid, titre, 640, 300, "".join(b))

cotisation_de = svg("v3", "Pour un salaire hors primes de 100, l'État compte 74 de cotisation retraite. Le taux recalculé par l'IPP, celui d'un régime qui compterait autant de cotisants par retraité que la moyenne, est de 35.", 640, 250,
    texte(40, 28, "salaire, hors primes", 15, anchor="start", gras=True) + f'<rect x="40" y="38" width="500" height="34" fill="{ENCRE}"/>' + texte(552, 61, "100", 16, anchor="start", gras=True) +
    texte(40, 106, "cotisation retraite comptée par l'État", 15, anchor="start", gras=True) + f'<rect x="40" y="116" width="370" height="34" fill="{JAUNE}" stroke="{ENCRE}" stroke-width="1.5"/>' + texte(422, 139, "74", 16, anchor="start", gras=True) +
    texte(40, 184, "cotisation recalculée par l'IPP, avec une démographie moyenne", 15, anchor="start", cls="gris") + f'<rect x="40" y="194" width="173.5" height="34" fill="{PALE_DE}"/>' + texte(225, 217, "35", 16, anchor="start", cls="gris"))

page("depenses-d-education.html", "La France dépense-t-elle plus que les autres pour l'école ?",
     "En part du PIB, un peu plus que la moyenne de l'OCDE ; par élève, à peine plus ; et un peu moins une fois corrigée la façon de compter les retraites des fonctionnaires. Résumé, graphiques, calcul et sources de la vidéo de Marine de Talancé.",
     "Éducation · à paraître le dimanche 3 janvier",
     "",
     "à paraître le dimanche 3 janvier 2027",
     [("La question", "199 milliards d'euros pour l'éducation en 2025, dont près de 82 % d'argent public : la France dépense-t-elle plus d'argent public que les autres pays pour son école ?"),
      ("La réponse", "Ça dépend de la façon de compter. En part du PIB, un peu plus que la moyenne de l'OCDE : 4,4 % contre 3,9 %. Par élève, à peine plus : l'équivalent de 22,6 % de ce que produit un habitant, contre 21,3 %. Et une fois corrigée la façon dont la France compte les retraites de ses fonctionnaires, un peu moins : 20,5 %."),
      ("Résumé", "Pour comparer des pays très différents, on fait comme pour deux familles : on ne regarde pas combien elles dépensent dans l'absolu, mais combien par rapport à ce qu'elles gagnent. Pour un pays, c'est le PIB. En 2023, du CP aux études supérieures, la dépense publique d'éducation représente 4,4 % du PIB en France, contre 3,9 % en moyenne dans l'OCDE. Mais tous les pays n'ont pas autant de jeunes à scolariser : par élève, l'écart est deux fois plus petit. Reste les retraites : pour chaque enseignant, l'État compte une cotisation de 74 % du salaire hors primes, qui paie aussi les pensions des fonctionnaires déjà retraités. L'école paraît donc plus chère qu'elle ne l'est. Une fois cette cotisation corrigée, la France passe un peu sous la moyenne de l'OCDE."),
      ("Avec", MT),
      ("Relecture scientifique", 'Script relu et validé par <a class="chercheur" href="https://www.linkedin.com/in/moussa-kheddache-18a82322b/">Moussa Kheddache</a>, doctorant en économie de l\'éducation, Université Gustave Eiffel'),
      ("Sources principales", f'<span class="crochet long"><a href="{DEPP_2642}">DEPP, Note d\'information n° 26.42, 2026</a></span> <span class="crochet long"><a href="{OCDE_RSE26}">OCDE, Regards sur l\'éducation 2026</a></span> <span class="crochet long"><a href="{IPP_CAS}">Aubert, Pedrono, Tô et Tochev, IPP, 2025</a></span>'),
      ("La limite", "Le dernier chiffre, 20,5 %, n'est pas un chiffre publié : c'est un calcul de Marine de Talancé, à partir des écarts mesurés par l'IPP. Seule la France est corrigée. Et ces moyennes, du CP aux études supérieures, cachent de grandes différences selon les niveaux."),
      ("Thème", '<a href="education.html">Éducation</a>')],
     f'''<p class="chapeau">199 milliards d'euros : c'est ce que la France a dépensé pour son système éducatif en 2025. Près de 82 % de ces dépenses sont de l'argent public <span class="crochet">DEPP, 2026</span>. Mais est-ce que la France dépense plus d'argent public que les autres pays pour son école ?</p>

  <h3>Comme pour deux familles</h3>

  <p>Difficile de comparer des pays si différents. On fait donc ce qu'on ferait pour comparer deux familles : ce qui compte, ce n'est pas combien on dépense dans l'absolu, mais combien on dépense par rapport à ce qu'on gagne. Pour un pays, ce qu'il gagne, c'est le PIB : la valeur de ce qu'il a produit sur un an.</p>

  <figure class="figure">
    {barres_de("v1", "Dépenses publiques d'éducation en 2023, du CP aux études supérieures : 4,4 % du PIB en France, 3,9 % en moyenne dans l'OCDE.", [("France", 4.4, "jaune"), ("Moyenne OCDE", 3.9, "noir")], 5.2, 3.9)}
    <figcaption>Les dépenses publiques d'éducation en 2023, en pourcentage du PIB, du CP aux études supérieures. En France, c'est 12,5 % de plus que la moyenne de l'OCDE.<span class="src">[OCDE, Regards sur l'éducation 2026, tableau C1.4]</span></figcaption>
  </figure>

  <h3>Par élève, l'écart est deux fois plus petit</h3>

  <p>Mais deux familles n'ont pas forcément le même nombre d'enfants. C'est la même chose pour les pays : certains ont plus de jeunes à scolariser, et c'est logique qu'ils dépensent plus. Alors on regarde ce que reçoit chaque élève, comparé à ce que produit en moyenne un habitant.</p>

  <figure class="figure">
    {barres_de("v2", "Dépenses publiques par élève en 2023 : l'équivalent de 22,6 % du PIB par habitant en France, 21,3 % en moyenne dans l'OCDE.", [("France", 22.6, "jaune"), ("Moyenne OCDE", 21.3, "noir")], 26, 21.3)}
    <figcaption>Les dépenses publiques par élève, chaque année, en pourcentage de ce que produit un habitant (le PIB par habitant). C'est toujours un peu plus en France : 6 % de plus, contre 12,5 % avec la première mesure.<span class="src">[OCDE, Regards sur l'éducation 2026, tableau C1.5, en ligne]</span></figcaption>
  </figure>

  <h3>Dernière chose : les retraites</h3>

  <p>Quand on calcule ce que coûte un enseignant, on prend deux choses : son salaire et sa cotisation retraite. En France, l'État compte une cotisation élevée : 74 % du salaire, hors primes <span class="crochet">IPP, 2025</span>.</p>

  <figure class="figure">
    {cotisation_de}
    <figcaption>Pour 100 euros de salaire hors primes d'un fonctionnaire civil, l'État compte 74 euros de cotisation retraite (taux de 2023). Avec autant de cotisants par retraité que la moyenne, l'IPP calcule qu'il en faudrait 35 (taux recalculé pour 2020).<span class="src">[Aubert, Pedrono, Tô et Tochev, IPP, 2025]</span></figcaption>
  </figure>

  <p>Ces cotisations paient aussi les pensions de tous les fonctionnaires de l'État déjà retraités. Et ils sont nombreux, pour peu d'actifs. C'est comme une addition où on aurait ajouté une partie de la table d'à côté : l'école paraît plus chère qu'elle ne l'est. À l'école, la dépense par élève serait ainsi gonflée de 9,5 % environ.</p>

  <figure class="figure">
    {barres_de("v4", "Dépenses publiques par élève en 2023, retraites corrigées : la France passe de 22,6 % à 20,5 % du PIB par habitant, un peu sous la moyenne de l'OCDE, 21,3 %.", [("France" + chr(10) + "avant", 22.6, "pale"), ("France" + chr(10) + "après", 20.5, "jaune"), ("Moyenne" + chr(10) + "OCDE", 21.3, "noir")], 26, 21.3)}
    <figcaption>Les dépenses publiques par élève, une fois les retraites corrigées. Seule la France est corrigée.<span class="src">[Calcul : M. de Talancé, 2026, d'après OCDE, 2026, et IPP, 2025]</span></figcaption>
  </figure>

  <p>Donc : la France dépense un peu plus en pourcentage du PIB, à peine plus quand on regarde par élève, et un peu moins une fois qu'on corrige pour les retraites. Mais ces statistiques cachent de grandes disparités selon les niveaux. Ça, c'est une autre histoire.</p>

  <h3>Dans les coulisses : d'où viennent les 20,5 %</h3>

  <p>Le dernier chiffre de la vidéo n'est publié nulle part : Marine de Talancé l'a calculé. Voici le calcul, étape par étape, pour que chacun puisse le refaire.</p>

  {tableau([
    ["1. Ce que l'IPP mesure", "La dépense par élève affichée et la dépense corrigée des retraites, en 2023 : 8 450 et 7 726 euros dans le premier degré, 11 320 et 10 334 euros dans le second degré, 13 060 et 12 259 euros dans le supérieur.", "IPP, 2025, chapitre 3, figure 4.4"],
    ["2. La part à garder", "Dépense corrigée divisée par dépense affichée : 0,9136 pour l'école (moyenne du premier et du second degré), 0,9387 pour le supérieur.", "calcul"],
    ["3. Ce que la France dépense", "Toutes sources de financement confondues, en 2023 : 3,693 % du PIB pour l'école, 1,658 % pour le supérieur.", "OCDE, 2026, tableau C1.4"],
    ["4. Le surplus dû aux retraites", "3,693 × (1 − 0,9136) + 1,658 × (1 − 0,9387) = 0,319 + 0,102 = 0,421 point de PIB.", "calcul"],
    ["5. La dépense publique corrigée", "Tout le surplus est de l'argent public : 4,392 − 0,421 = 3,971 % du PIB.", "calcul"],
    ["6. Par élève", "Le nombre d'élèves ne change pas : 22,629 × 3,971 ÷ 4,392 = 20,46 % du PIB par habitant, dit 20,5 %. La moyenne de l'OCDE est de 21,339 % : la France passe 4 % en dessous.", "calcul"],
  ], entetes=("Étape", "Le calcul", "D'où ça vient"))}

  <p>Deux choses à garder en tête. D'abord, l'IPP applique lui-même cette règle de proportion aux chiffres de l'OCDE : la méthode n'est pas inventée pour la vidéo. Ensuite, seule la France est corrigée. L'IPP écrit qu'à sa connaissance, aucun autre pays n'affiche un taux de cotisation aussi élevé pour ses fonctionnaires, mais il n'a pas refait le calcul pays par pays.</p>''',
     ("Ce qu'elle montre, ce qu'elle ne montre pas",
      ["Que la réponse change avec la façon de compter : en part du PIB, par élève, ou une fois les retraites corrigées.", "Que par élève, l'écart entre la France et la moyenne de l'OCDE est deux fois plus petit qu'en part du PIB.", "Que la façon dont l'État compte les retraites de ses fonctionnaires fait paraître l'école plus chère qu'elle ne l'est."],
      ["Si la France dépense assez, ou bien, pour son école : la vidéo compare des montants, pas des résultats.", "Les différences entre l'école primaire, le collège, le lycée et le supérieur : ces moyennes vont du CP aux études supérieures.", "Ce que donnerait la même correction dans les autres pays : seule la France est corrigée."],
      "Elle montre", "Elle ne montre pas"),
     liste_sources([
       f'<strong>Bagot L., Dutey C., de Fornel C., Liogier V. et Rousseau S.</strong>, « En 2025, 199,2 milliards d\'euros consacrés à l\'éducation, soit 6,7 % du PIB », <em>Note d\'information</em> n° 26.42, DEPP, 2026. Les 199 milliards et la part d\'argent public. Accès libre. <a href="{DEPP_2642}">education.gouv.fr/depp</a> · <a href="https://doi.org/10.48464/ni-26-42">doi.org/10.48464/ni-26-42</a>',
       f'<strong>OCDE</strong>, <em>Regards sur l\'éducation 2026</em>, tableaux C1.4 et C1.5 (en ligne). Les dépenses publiques d\'éducation en part du PIB et par élève. Accès libre. <a href="{OCDE_RSE26}">oecd.org</a> · <a href="https://stat.link/ax7gjn">les tableaux</a>',
       f'<strong>Aubert P., Pedrono M., Tô M. et Tochev T.</strong>, « Retraites des fonctionnaires d\'État : faut-il changer la convention comptable ? », <em>Perspectives budgétaires</em>, chapitre 3, Institut des politiques publiques, juin 2025. La cotisation de 74 % et la dépense par élève corrigée. Accès libre. <a href="{IPP_CAS}">ipp.eu</a>',
     ]),
     tableau([
       ["Dépense d'éducation de la France, 2025", "199,2 milliards d'euros", "vérifié dans la source le 29 décembre 2026 : DEPP, Note d'information n° 26.42 ; chiffre provisoire ; la vidéo dit 199 milliards"],
       ["Part d'argent public", "81,8 %", "idem ; État 55,3 %, collectivités territoriales 22,9 %, autres administrations publiques 3,6 % ; la vidéo dit « près de 82 % »"],
       ["Dépense publique d'éducation, France, 2023", "4,4 % du PIB", "vérifié dans la source le 29 décembre 2026 : OCDE, tableau C1.4 ; du primaire au supérieur, recherche comprise ; valeur exacte 4,392"],
       ["Idem, moyenne de l'OCDE", "3,9 % du PIB", "idem ; valeur exacte 3,903 ; écart avec la France : 12,5 %"],
       ["Dépense publique par élève, France, 2023", "22,6 % du PIB par habitant", "vérifié dans la source le 29 décembre 2026 : OCDE, tableau C1.5, en ligne ; valeur exacte 22,629"],
       ["Idem, moyenne de l'OCDE", "21,3 % du PIB par habitant", "idem ; valeur exacte 21,339 ; écart avec la France : 6,0 %, soit 2,1 fois moins qu'en part du PIB"],
       ["Cotisation retraite comptée par l'État pour un fonctionnaire civil", "74,28 % du salaire hors primes", "vérifié dans la source le 29 décembre 2026 : IPP, 2025, chapitre 3 ; taux de 2023 ; la vidéo dit 74 %"],
       ["Dépense par élève gonflée par les retraites, à l'école", "9,37 % dans le premier degré, 9,54 % dans le second", "idem ; 6,53 % dans le supérieur ; la vidéo dit 9,5 %"],
       ["Dépense publique par élève, France, retraites corrigées", "20,5 % du PIB par habitant", "calcul de Marine de Talancé, refait le 29 décembre 2026 : voir « Dans les coulisses » ; valeur exacte 20,46 ; seule la France est corrigée"],
     ]),
     [("Écriture du script", "Marine de Talancé", "fait"), ("Relecture scientifique", "Moussa Kheddache", "fait"), ("Tournage et montage", "comité", "fait"),
      ("Accord de la chercheuse sur la version montée", "Marine de Talancé", "fait")])
