/* SOURCE ? — le seul script du site.
   1. Ferme les menus déroulants quand on clique ailleurs.
   2. Formulaire « Contribuer » : compte les mots du script et bloque l'envoi au-delà de la limite.
   3. Mesure d'audience GoatCounter, sans cookie ni donnée personnelle.
   4. Lecteur vidéo : YouTube ne se charge qu'au clic sur la miniature. */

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
