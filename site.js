/* SOURCE ? — le seul script du site.
   1. Ferme les menus déroulants quand on clique ailleurs.
   2. Formulaire « Contribuer » : compte les mots du script et bloque l'envoi au-delà de la limite.
   3. Mesure d'audience GoatCounter, sans cookie ni donnée personnelle.
   4. Lecteur vidéo : YouTube ne se charge qu'au clic sur la miniature.
   5. Petit labo « moyenne et médiane » : un curseur change le plus gros salaire.
   6. Calendrier : marque le jour d'aujourd'hui, affiche un mois à la fois, filtre par thème et par intervenant, ouvre la fiche d'une vidéo au clic. */

/* Le compteur est posé ici, et pas dans les pages, pour qu'il couvre les onze d'un coup
   et toutes celles qu'on ajoutera. count.js lit l'adresse dans l'attribut data-goatcounter
   du premier script qui en porte un, donc une balise fabriquée ici fonctionne comme une
   balise écrite à la main. Il ignore de lui-même localhost : pas de pollution en développement. */
(function () {
  var s = document.createElement('script');
  s.async = true;
  s.src = 'https://gc.zgo.at/count.js';
  s.setAttribute('data-goatcounter', 'https://sourcebsl.goatcounter.com/count');
  document.body.appendChild(s);
})();

document.addEventListener('click', function (e) {
  document.querySelectorAll('details.menu[open]').forEach(function (d) {
    if (!d.contains(e.target)) d.removeAttribute('open');
  });
});

document.querySelectorAll('textarea[data-max-mots]').forEach(function (zone) {
  var max = parseInt(zone.dataset.maxMots, 10);
  var compteur = zone.parentNode.querySelector('.compteur');
  var bouton = zone.form && zone.form.querySelector('button[type=submit]');
  function maj() {
    var n = zone.value.trim() ? zone.value.trim().split(/\s+/).length : 0;
    var trop = n > max;
    if (compteur) {
      compteur.textContent = n + ' / ' + max + ' mots' + (trop ? ' : raccourcissez de ' + (n - max) + ' mot' + (n - max > 1 ? 's' : '') : '');
      compteur.classList.toggle('trop', trop);
    }
    zone.setCustomValidity(trop ? 'Le script dépasse ' + max + ' mots.' : '');
    if (bouton) bouton.disabled = trop;
  }
  zone.addEventListener('input', maj);
  maj();
});

document.querySelectorAll('a[data-youtube]').forEach(function (lien) {
  lien.addEventListener('click', function (e) {
    if (e.metaKey || e.ctrlKey || e.shiftKey) return;
    e.preventDefault();
    var f = document.createElement('iframe');
    f.src = 'https://www.youtube-nocookie.com/embed/' + lien.dataset.youtube + '?autoplay=1&playsinline=1&rel=0';
    f.title = lien.dataset.titre;
    f.allow = 'autoplay; encrypted-media; picture-in-picture; fullscreen';
    f.allowFullscreen = true;
    f.referrerPolicy = 'strict-origin-when-cross-origin';
    lien.replaceWith(f);
    f.focus();
  });
});

document.querySelectorAll('[data-labo-moyenne]').forEach(function (labo) {
  var curseur = labo.querySelector('input[type=range]');
  var sortie = labo.querySelector('output');
  var barres = labo.querySelectorAll('.labo-barre');
  var ligneMoy = labo.querySelector('.labo-moy');
  var ligneMed = labo.querySelector('.labo-med');
  var max = parseInt(curseur.max, 10);
  function euros(v) { return Math.round(v).toLocaleString('fr-FR') + '\u00a0€'; }
  function maj() {
    var gros = parseInt(curseur.value, 10);
    var salaires = [2000, 2000, 2000, 2000, 2000, 2000, 2000, 2000, 2000, gros];
    var moy = salaires.reduce(function (a, b) { return a + b; }, 0) / salaires.length;
    var tries = salaires.slice().sort(function (a, b) { return a - b; });
    var med = (tries[4] + tries[5]) / 2;
    barres[9].style.height = (gros / max * 100) + '%';
    ligneMoy.style.bottom = (moy / max * 100) + '%';
    ligneMed.style.bottom = (med / max * 100) + '%';
    sortie.textContent = euros(gros);
    labo.querySelector('[data-moy]').textContent = euros(moy);
    labo.querySelector('[data-med]').textContent = euros(med);
  }
  curseur.addEventListener('input', maj);
  maj();
});

/* 6. Calendrier : le jour J, à l'heure de la personne qui regarde. */
(function () {
  var d = new Date();
  var iso = d.getFullYear() + '-' + ('0' + (d.getMonth() + 1)).slice(-2) + '-' + ('0' + d.getDate()).slice(-2);
  document.querySelectorAll('.cal-jour[data-jour="' + iso + '"]').forEach(function (c) { c.classList.add('aujourdhui'); });

  /* Un mois à la fois. L'adresse garde le mois choisi (#mois-2027-01), pour pouvoir l'envoyer. */
  var barre = document.querySelector('.cal-barre');
  if (!barre) return;
  var blocs = [].slice.call(document.querySelectorAll('.cal-bloc'));
  var mois = blocs.map(function (b) { return b.dataset.mois; });
  var courant = 0;
  function montrer(i) {
    courant = Math.max(0, Math.min(mois.length - 1, i));
    blocs.forEach(function (b, j) { b.hidden = j !== courant; });
    barre.querySelectorAll('[data-mois]').forEach(function (b) {
      b.setAttribute('aria-pressed', b.dataset.mois === mois[courant] ? 'true' : 'false');
    });
    barre.querySelector('[data-pas="-1"]').disabled = courant === 0;
    barre.querySelector('[data-pas="1"]').disabled = courant === mois.length - 1;
  }
  function depuisAdresse() {
    var i = mois.indexOf(location.hash.replace('#mois-', ''));
    if (i >= 0) montrer(i);
    return i >= 0;
  }
  barre.addEventListener('click', function (e) {
    var b = e.target.closest('button');
    if (!b) return;
    montrer(b.dataset.pas ? courant + parseInt(b.dataset.pas, 10) : mois.indexOf(b.dataset.mois));
    history.replaceState(null, '', '#mois-' + mois[courant]);
  });
  window.addEventListener('hashchange', depuisAdresse);
  document.body.classList.add('cal-actif');
  barre.hidden = false;
  if (!depuisAdresse()) {
    /* Le mois en cours ; avant le premier mois ou après le dernier, le plus proche. */
    var passes = mois.filter(function (m) { return m <= iso.slice(0, 7); }).length;
    montrer(passes - 1);
  }

  /* Les vidéos d'un jour : on montre la première qui passe les filtres, et « + 4 » s'il y en a d'autres. */
  var filtre = { theme: '', qui: '' };
  function passe(v) {
    return (!filtre.theme || v.dataset.theme === filtre.theme) && (!filtre.qui || v.dataset.qui === filtre.qui);
  }
  function visibles(jour) { return [].filter.call(jour.querySelectorAll('.cal-video'), passe); }
  var jours = [].filter.call(document.querySelectorAll('.cal-jour[data-jour]'), function (j) { return j.querySelector('.cal-video'); });
  jours.forEach(function (j) {
    j.querySelectorAll('.cal-video').forEach(function (v) { v.dataset.nom = v.getAttribute('aria-label'); });
  });
  var compte = document.querySelector('.cal-compte');
  var choixTheme = document.querySelector('.cal-filtres select');
  var choixQui = document.querySelectorAll('.cal-filtres [data-qui]');
  function appliquer() {
    jours.forEach(function (j) {
      var vus = visibles(j);
      j.querySelectorAll('.cal-video').forEach(function (v) {
        v.classList.toggle('vue', v === vus[0]);
        v.classList.toggle('masque', v !== vus[0]);
        v.setAttribute('aria-label', v === vus[0] && vus.length > 1 ? vus.length + ' vidéos, ' + j.dataset.nom : v.dataset.nom);
      });
      j.classList.toggle('vide', !vus.length);
      j.classList.toggle('futur', !!vus.length && vus[0].classList.contains('a-venir'));
      var plus = j.querySelector('.cal-plus');
      if (plus) { plus.hidden = vus.length < 2; plus.textContent = '+' + (vus.length - 1); }
    });
    var n = 0;
    document.querySelectorAll('.prog-groupe').forEach(function (g) {
      var ici = 0;
      g.querySelectorAll('.prog-ligne').forEach(function (l) { l.hidden = !passe(l); if (!l.hidden) ici++; });
      g.hidden = !ici;
      n += ici;
    });
    choixTheme.value = filtre.theme;
    choixTheme.classList.toggle('choisi', !!filtre.theme);
    choixQui.forEach(function (b) { b.setAttribute('aria-pressed', b.dataset.qui === filtre.qui ? 'true' : 'false'); });
    compte.hidden = !filtre.theme && !filtre.qui;
    compte.innerHTML = compte.hidden ? '' : '<strong>' + (n ? n + (n > 1 ? ' vidéos' : ' vidéo') : 'Aucune vidéo pour ce choix') + '</strong> <button type="button" class="cal-effacer">Tout afficher</button>';
    /* Si le mois affiché n'a plus rien, on passe au mois le plus proche qui a une vidéo. */
    var pleins = mois.map(function (m, k) { return k; }).filter(function (k) { return blocs[k].querySelector('.cal-video.vue'); });
    if (pleins.length && pleins.indexOf(courant) < 0) {
      montrer(pleins.sort(function (a, b) { return Math.abs(a - courant) - Math.abs(b - courant); })[0]);
    }
  }
  choixTheme.addEventListener('change', function () { filtre.theme = choixTheme.value; appliquer(); });
  choixQui.forEach(function (b) { b.addEventListener('click', function () { filtre.qui = b.dataset.qui; appliquer(); }); });
  compte.addEventListener('click', function (e) {
    if (!e.target.closest('.cal-effacer')) return;
    filtre = { theme: '', qui: '' };
    appliquer();
    choixTheme.focus();
  });
  document.querySelector('.cal-filtres').hidden = false;
  appliquer();

  /* Dans le programme : « aujourd'hui » et « demain » à la place du jour. */
  document.querySelectorAll('.prog-ligne.a-venir .prog-date[data-jour]').forEach(function (q) {
    var ecart = Math.round((new Date(q.dataset.jour + 'T12:00') - new Date(iso + 'T12:00')) / 864e5);
    if (ecart === 0 || ecart === 1) q.querySelector('small').textContent = ecart ? 'demain' : "aujourd'hui";
  });

  /* La fiche d'une vidéo, ou la liste d'un jour qui en a plusieurs. */
  var fiche = document.createElement('dialog');
  if (!fiche.showModal) return;
  fiche.className = 'fiche';
  document.body.appendChild(fiche);
  function remplir(nom, contenu) {
    fiche.innerHTML = '<div class="fiche-corps"><button type="button" class="fiche-fermer">Fermer</button></div>';
    fiche.firstChild.appendChild(contenu);
    fiche.setAttribute('aria-label', nom);
    fiche.scrollTop = 0;
    if (!fiche.open) fiche.showModal();
  }
  function ouvrir(v) {
    var jour = v.closest('.cal-jour');
    var vus = jour ? visibles(jour) : [];
    if (vus.length > 1) {
      var liste = document.createElement('div');
      var titre = document.createElement('h2');
      titre.textContent = vus.length + ' vidéos, ' + jour.dataset.nom;
      liste.appendChild(titre);
      vus.forEach(function (x) {
        liste.appendChild(document.querySelector('.prog-ligne[data-fiche="' + x.dataset.fiche + '"]').cloneNode(true));
      });
      remplir(titre.textContent, liste);
      return true;
    }
    var modele = document.getElementById(v.dataset.fiche);
    if (!modele) return false;
    remplir(v.dataset.nom || v.getAttribute('aria-label'), modele.content.cloneNode(true));
    return true;
  }
  document.addEventListener('click', function (e) {
    if (e.target === fiche || e.target.closest('.fiche-fermer')) { fiche.close(); return; }
    var v = e.target.closest('[data-fiche]');
    if (!v || e.metaKey || e.ctrlKey || e.shiftKey) return;
    if (ouvrir(v)) e.preventDefault();
  });
})();
