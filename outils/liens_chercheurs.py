#!/usr/bin/env python3
"""Met un lien vers la page de chaque chercheur partout où son nom complet apparaît.

Ne touche ni aux liens existants, ni aux attributs, au <head>, aux scripts, aux SVG
ni aux champs de formulaire. Peut être relancé sans rien dupliquer.
"""
import glob, os, re

RACINE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
LIENS = {
    "Hanna Bony": "https://hannabony.com/",
    "Melchior Clerc": "https://melchiorclerc.github.io/",
    "Marine de Talancé": "https://marinedetalance.weebly.com/",
    "Marin Ferry": "https://marinferry.github.io/",
    "Andrea Rouchon": "https://www.linkedin.com/in/andrearouchon/",
    "Daniel Pérez-Parra": "https://dperezparra.github.io/fr/",
    "Lisa Chauvet": "https://sites.google.com/site/lisachauvetdial/home",
    "Emmanuel Valat": "https://sites.google.com/site/emmanuelvalat/",
    "Moussa Kheddache": "https://www.linkedin.com/in/moussa-kheddache-18a82322b/",
}
SAUTES = {"a", "head", "script", "style", "svg", "button", "label", "select", "textarea"}
NOMS = re.compile("|".join(re.escape(n).replace(r"\ ", r"(?:\ |&nbsp;|\s)") for n in LIENS))


def lier(m):
    nom = " ".join(m.group(0).replace("&nbsp;", " ").split())
    return f'<a class="chercheur" href="{LIENS[nom]}">{m.group(0)}</a>'


def traiter(html):
    morceaux = re.split(r"(<!--.*?-->|<[^>]+>)", html, flags=re.S)
    ouverts = {t: 0 for t in SAUTES}
    for i, m in enumerate(morceaux):
        if i % 2:
            b = re.match(r"<(/?)([a-zA-Z0-9]+)", m)
            if b and b.group(2).lower() in SAUTES and not m.endswith("/>"):
                t = b.group(2).lower()
                ouverts[t] += -1 if b.group(1) else 1
        elif not any(ouverts.values()):
            morceaux[i] = NOMS.sub(lier, m)
    return "".join(morceaux)


def appliquer():
    total = 0
    for f in sorted(glob.glob(os.path.join(RACINE, "*.html")) + glob.glob(os.path.join(RACINE, "videos", "*.html"))):
        if os.path.basename(f).startswith("_"):
            continue
        avant = open(f, encoding="utf-8").read()
        apres = traiter(avant)
        if apres != avant:
            n = apres.count('class="chercheur"') - avant.count('class="chercheur"')
            total += n
            open(f, "w", encoding="utf-8").write(apres)
            print(f"{os.path.relpath(f, RACINE)} : {n} liens")
    print("total :", total)


if __name__ == "__main__":
    appliquer()
