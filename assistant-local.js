document.addEventListener('DOMContentLoaded', function () {
  var form = document.getElementById('assistant-form');
  var input = document.getElementById('assistant-input');
  var log = document.getElementById('assistant-log');
  if (!form || !input || !log) return;

  var answers = [
    {
      match: /tapis|moquette|sol|dimension|taille|poil|nettoyage|lavage|chien|chat/,
      text: 'Pour un tapis, commencez par mesurer la zone et vérifier la matière, l’entretien et l’adhérence. Le guide vous aide à distinguer les critères utiles selon votre pièce.',
      links: [
        ['Mesurer le salon', 'articles/mesurer-tapis-salon.html'],
        ['Tapis facile à entretenir', 'articles/tapis-lavable-avis.html'],
        ['Comparer les tapis', 'comparer.html?cat=tapis']
      ]
    },
    {
      match: /plaid|couverture|canape|canapé|textile|tissu|chaleur/,
      text: 'Pour choisir un plaid, comparez surtout la taille, la matière et les consignes de lavage. Le plus épais n’est pas toujours le plus pratique au quotidien.',
      links: [
        ['Guide des plaids', 'articles/meilleurs-plaids-canape.html'],
        ['Comparer les plaids', 'comparer.html?cat=plaids']
      ]
    },
    {
      match: /rideau|fenetre|fenêtre|occult|thermique|courant d.air|isolation/,
      text: 'Pour des rideaux, vérifiez d’abord la largeur et la hauteur, le type de fixation et la doublure. « Occultant » ne garantit pas à lui seul une performance thermique.',
      links: [
        ['Choisir des rideaux thermiques', 'articles/rideaux-thermiques-choisir.html'],
        ['Top 5 des rideaux occultants', 'articles/top-rideaux-occultants.html'],
        ['Comparer les rideaux', 'comparer.html?cat=rideaux']
      ]
    },
    {
      match: /lumiere|lumière|lampe|eclairage|éclairage|ampoule|lumens|kelvin|lecture/,
      text: 'Pour un coin lecture, regardez les lumens pour la quantité de lumière, les kelvins pour sa teinte et la compatibilité de l’ampoule avec le luminaire.',
      links: [
        ['Guide éclairage', 'articles/eclairage-salon-chaleureux.html'],
        ['Top 5 des lampes', 'articles/top-lampes-salon.html'],
        ['Comparer les éclairages', 'comparer.html?cat=lumieres']
      ]
    },
    {
      match: /budget|pas cher|occasion|deco|déco|cocoon|acheter|prix/,
      text: 'Avant d’acheter, notez le besoin prioritaire, les dimensions et le budget maximal. Vous pouvez aussi commencer par réorganiser ce que vous possédez déjà.',
      links: [
        ['Idées déco petit budget', 'articles/deco-cocooning-pas-cher.html'],
        ['Ouvrir le comparateur', 'comparer.html']
      ]
    }
  ];

  function normalize(value) {
    return String(value || '').toLocaleLowerCase('fr-FR').normalize('NFD').replace(/[\u0300-\u036f]/g, '');
  }

  function addMessage(text, type) {
    var row = document.createElement('div');
    row.className = 'chat-message ' + (type === 'user' ? 'user-message' : 'assistant-message');
    if (type !== 'user') {
      var avatar = document.createElement('span');
      avatar.className = 'message-avatar';
      avatar.setAttribute('aria-hidden', 'true');
      avatar.textContent = 'BR';
      row.appendChild(avatar);
    }
    var bubble = document.createElement('p');
    bubble.textContent = text;
    row.appendChild(bubble);
    log.appendChild(row);
    return row;
  }

  function addLinks(parent, links) {
    if (!links || !links.length) return;
    var list = document.createElement('div');
    list.className = 'assistant-answer-links';
    links.forEach(function (item) {
      var link = document.createElement('a');
      link.href = item[1];
      link.textContent = item[0] + ' ↗';
      list.appendChild(link);
    });
    parent.appendChild(list);
  }

  function respond(question) {
    var key = normalize(question);
    var answer = answers.find(function (item) { return item.match.test(key); });
    var message = answer ? answer.text : 'Je peux vous guider sur les tapis, plaids, rideaux, éclairages ou un achat à petit budget. Donnez-moi la catégorie et votre contrainte principale (mesure, entretien, confort ou prix).';
    var row = addMessage(message, 'assistant');
    addLinks(row, answer ? answer.links : [
      ['Parcourir les 10 guides', 'guides.html'],
      ['Comparer les références', 'comparer.html']
    ]);
    log.scrollTop = log.scrollHeight;
  }

  form.addEventListener('submit', function (event) {
    event.preventDefault();
    var question = input.value.trim();
    if (!question) return;
    addMessage(question, 'user');
    input.value = '';
    respond(question);
    input.focus();
  });

  document.querySelectorAll('[data-prompt]').forEach(function (button) {
    button.addEventListener('click', function () {
      input.value = button.getAttribute('data-prompt') || '';
      form.requestSubmit();
    });
  });
});
