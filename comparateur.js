/* Comparateur des Beaux Repères.
   Filtres catégorie / top N / tri, face à face de deux fiches,
   et reprise de la recherche depuis l'URL (?q=, ?cat=, ?n=, ?tri=). */
(function () {
  'use strict';

  var grille = document.getElementById('cmp-grid');
  if (!grille) return;

  var cartes = [].slice.call(grille.querySelectorAll('.cmp-card'));
  if (!cartes.length) return;

  var champRecherche = document.getElementById('cmp-query');
  var champCat = document.getElementById('cmp-cat');
  var champShop = document.getElementById('cmp-shop');
  var champN = document.getElementById('cmp-n');
  var champTri = document.getElementById('cmp-sort');
  var statut = document.getElementById('cmp-status');
  var zoneTable = document.getElementById('cmp-compare');
  var table = document.getElementById('cmp-table');
  var boutonEffacer = document.getElementById('cmp-clear');

  var original = cartes.slice();          // ordre d'origine, pour restaurer
  var selection = [];                     // ids cochés, dans l'ordre

  function parametre(nom) {
    var m = new RegExp('[?&]' + nom + '=([^&]*)').exec(window.location.search);
    return m ? decodeURIComponent(m[1].replace(/\+/g, ' ')) : null;
  }

  function memoriser(cle, valeur) {
    if (!window.history || typeof window.history.replaceState !== 'function') return;
    var p = new URLSearchParams(window.location.search);
    if (valeur === null || valeur === '' || valeur === 'tout') p.delete(cle);
    else p.set(cle, valeur);
    var q = p.toString();
    try {
      window.history.replaceState(null, '', window.location.pathname + (q ? '?' + q : '') + window.location.hash);
    } catch (e) { /* Safari ancien : on continue sans */ }
  }

  function nombre() {
    return parseInt((champN && champN.value) || '999', 10) || 999;
  }

  function categorie() {
    return (champCat && champCat.value) || 'tout';
  }

  function tri() {
    return (champTri && champTri.value) || 'note';
  }

  function normaliser(texte) {
    return String(texte || '').toLocaleLowerCase('fr-FR').normalize('NFD').replace(/[\u0300-\u036f]/g, '');
  }

  function cherche() {
    return (champRecherche ? champRecherche.value : (parametre('q') || '')).trim();
  }

  /* Une fiche correspond-elle à la recherche libre ? */
  function correspond(carte, mots) {
    if (!mots.length) return true;
    var texte = normaliser(carte.getAttribute('data-search') || '');
    return mots.every(function (mot) { return texte.indexOf(mot) !== -1; });
  }

  function appliquer() {
    var cat = categorie();
    var marchand = champShop ? champShop.value : 'tout';
    var max = nombre();
    var ordre = tri();
    var mots = normaliser(cherche()).split(/\s+/).filter(Boolean);

    // 1. filtrer
    var visibles = cartes.filter(function (c) {
      if (cat !== 'tout' && c.getAttribute('data-cat') !== cat) return false;
      if (marchand !== 'tout' && c.getAttribute('data-shop') !== marchand) return false;
      return correspond(c, mots);
    });

    // 2. trier
    if (ordre === 'prix-asc' || ordre === 'prix-desc') {
      var sens = ordre === 'prix-asc' ? 1 : -1;
      visibles.sort(function (a, b) {
        var valeurA = a.getAttribute('data-prix');
        var valeurB = b.getAttribute('data-prix');
        var pa = valeurA === null || valeurA === '' ? NaN : parseFloat(valeurA);
        var pb = valeurB === null || valeurB === '' ? NaN : parseFloat(valeurB);
        var prixAInconnu = !isFinite(pa);
        var prixBInconnu = !isFinite(pb);
        if (prixAInconnu && prixBInconnu) return original.indexOf(a) - original.indexOf(b);
        if (prixAInconnu) return 1;
        if (prixBInconnu) return -1;
        return (pa - pb) * sens;
      });
    } else {
      visibles.sort(function (a, b) { return original.indexOf(a) - original.indexOf(b); });
    }

    // 3. garder les N premiers
    var gardees = visibles.slice(0, max);

    // 4. masquer / réordonner le DOM
    cartes.forEach(function (c) { c.hidden = gardees.indexOf(c) === -1; });
    gardees.forEach(function (c) { grille.appendChild(c); });

    // 5. statut lisible
    if (statut) {
      var motsCle = cherche();
      var debut = 'Références affichées : ' + gardees.length;
      if (motsCle) debut = 'Recherche « ' + motsCle + ' » : ' + gardees.length + ' référence' + (gardees.length > 1 ? 's' : '');
      if (cat !== 'tout') debut += ' · ' + cat;
      if (marchand !== 'tout') debut += ' · ' + marchand;
      if (visibles.length > max) debut += ' · Top ' + max + ' sur ' + visibles.length;
      statut.textContent = debut + '.';
    }
  }

  /* --- face à face --------------------------------------------------- */
  function creerLigne(libelle, valeurs, meilleur) {
    var tr = document.createElement('tr');
    var th = document.createElement('th');
    th.setAttribute('scope', 'row');
    th.textContent = libelle;
    tr.appendChild(th);
    valeurs.forEach(function (v, i) {
      var td = document.createElement('td');
      td.textContent = v;
      if (meilleur === i) td.className = 'cmp-better';
      tr.appendChild(td);
    });
    return tr;
  }

  function dessinerTable() {
    if (!table || !zoneTable) return;
    table.innerHTML = '';
    if (selection.length !== 2) { zoneTable.hidden = true; return; }
    zoneTable.hidden = false;

    var fiches = selection.map(function (id) {
      return cartes.filter(function (c) { return c.getAttribute('data-id') === id; })[0];
    }).filter(Boolean);
    if (fiches.length !== 2) { zoneTable.hidden = true; return; }

    function txt(c, sel) {
      var e = c.querySelector(sel);
      return e ? e.textContent.trim() : '—';
    }

    var entete = document.createElement('tr');
    var vide = document.createElement('th');
    vide.setAttribute('scope', 'col');
    vide.textContent = 'Critère';
    entete.appendChild(vide);
    fiches.forEach(function (c) {
      var th = document.createElement('th');
      th.setAttribute('scope', 'col');
      th.textContent = txt(c, '.cmp-brand');
      entete.appendChild(th);
    });
    table.appendChild(entete);

    var prix = fiches.map(function (c) {
      var valeur = c.getAttribute('data-prix');
      return valeur === null || valeur === '' ? NaN : parseFloat(valeur);
    });
    var moinsCher = !isFinite(prix[0]) || !isFinite(prix[1]) || prix[0] === prix[1]
      ? -1 : (prix[0] < prix[1] ? 0 : 1);

    table.appendChild(creerLigne('Enseigne', fiches.map(function (c) { return txt(c, '.cmp-shop'); })));
    table.appendChild(creerLigne('Type', fiches.map(function (c) { return txt(c, '.cmp-type'); })));
    table.appendChild(creerLigne('Dimensions', fiches.map(function (c) { return txt(c, '.cmp-spec'); })));
    table.appendChild(creerLigne('Prix relevé', fiches.map(function (c) {
      return txt(c, '.cmp-price');
    }), moinsCher));
    table.appendChild(creerLigne('Points forts', fiches.map(function (c) {
      return [].slice.call(c.querySelectorAll('.cmp-points li')).map(function (li) {
        return li.textContent.trim();
      }).join(' · ') || '—';
    })));
  }

  function surCase() {
    selection = [].slice.call(grille.querySelectorAll('.cmp-cb'))
      .filter(function (cb) { return cb.checked; })
      .map(function (cb) { return cb.value; });
    // au-delà de deux, on décoche la plus ancienne
    if (selection.length > 2) {
      var trop = selection.shift();
      var cb = grille.querySelector('.cmp-cb[value="' + trop + '"]');
      if (cb) cb.checked = false;
      selection = [].slice.call(grille.querySelectorAll('.cmp-cb'))
        .filter(function (c) { return c.checked; })
        .map(function (c) { return c.value; });
    }
    dessinerTable();
    if (zoneTable && !zoneTable.hidden && zoneTable.scrollIntoView) {
      if (typeof zoneTable.scrollIntoView === 'function') {
        try { zoneTable.scrollIntoView({ behavior: 'smooth', block: 'start' }); } catch (e) { }
      }
    }
  }

  /* --- branchements --------------------------------------------------- */
  grille.addEventListener('change', function (e) {
    if (e.target && e.target.classList.contains('cmp-cb')) surCase();
  });

  if (champRecherche) champRecherche.addEventListener('input', function () {
    memoriser('q', champRecherche.value);
    appliquer();
  });
  if (champCat) champCat.addEventListener('change', function () { memoriser('cat', champCat.value); appliquer(); });
  if (champShop) champShop.addEventListener('change', function () { memoriser('shop', champShop.value); appliquer(); });
  if (champN) champN.addEventListener('change', function () { memoriser('n', champN.value); appliquer(); });
  if (champTri) champTri.addEventListener('change', function () { memoriser('tri', champTri.value); appliquer(); });

  if (boutonEffacer) boutonEffacer.addEventListener('click', function () {
    [].slice.call(grille.querySelectorAll('.cmp-cb')).forEach(function (cb) { cb.checked = false; });
    selection = [];
    dessinerTable();
  });

  /* --- état initial depuis l'URL -------------------------------------- */
  var qUrl = parametre('q');
  if (qUrl && champRecherche) champRecherche.value = qUrl;
  var catUrl = parametre('cat');
  if (catUrl && champCat) {
    var existe = [].slice.call(champCat.options).some(function (o) { return o.value === catUrl; });
    if (existe) champCat.value = catUrl;
  }
  var shopUrl = parametre('shop');
  if (shopUrl && champShop) {
    var shopExiste = [].slice.call(champShop.options).some(function (o) { return o.value === shopUrl; });
    if (shopExiste) champShop.value = shopUrl;
  }
  var nUrl = parametre('n');
  if (nUrl && champN) {
    var okN = [].slice.call(champN.options).some(function (o) { return o.value === nUrl; });
    if (okN) champN.value = nUrl;
  }
  var triUrl = parametre('tri');
  if (triUrl && champTri) {
    var okT = [].slice.call(champTri.options).some(function (o) { return o.value === triUrl; });
    if (okT) champTri.value = triUrl;
  }

  appliquer();
})();
