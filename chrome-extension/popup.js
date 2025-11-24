// Configuration
const API_URL = "http://127.0.0.1:8000/predict_batch";
let currentData = []; // Stocke les résultats pour le filtrage

document.addEventListener('DOMContentLoaded', () => {
    // Boutons
    const analyzeBtn = document.getElementById('analyze-btn');
    const themeBtn = document.getElementById('theme-toggle');
    const copyBtn = document.getElementById('copy-btn');
    const filterBtns = document.querySelectorAll('.filter-btn');

    // Écouteurs d'événements
    analyzeBtn.addEventListener('click', runAnalysis);
    themeBtn.addEventListener('click', toggleTheme);
    copyBtn.addEventListener('click', copyResults);
    
    filterBtns.forEach(btn => {
        btn.addEventListener('click', (e) => applyFilter(e.target.dataset.filter, btn));
    });

    // Initialisation Theme
    if(localStorage.getItem('theme') === 'dark') document.body.setAttribute('data-theme', 'dark');
});

async function runAnalysis() {
    toggleLoader(true);
    resetUI();

    try {
        // 1. Injection du script pour récupérer les commentaires
        const [tab] = await chrome.tabs.query({ active: true, currentWindow: true });
        
        if (!tab.url.includes("youtube.com/watch")) {
            throw new Error("Veuillez ouvrir une vidéo YouTube.");
        }

        const injectionResults = await chrome.scripting.executeScript({
            target: { tabId: tab.id },
            function: extractCommentsFromPage,
        });

        // Vérification défensive si le script n'a rien retourné
        if (!injectionResults || !injectionResults[0] || !injectionResults[0].result) {
             throw new Error("Impossible de lire la page. Rafraîchissez l'onglet.");
        }

        const comments = injectionResults[0].result;

        if (!comments || comments.length === 0) {
            throw new Error("Aucun commentaire trouvé. Scrollez vers le bas de la vidéo pour charger les commentaires !");
        }

        // 2. Envoi à l'API
        const response = await fetch(API_URL, {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ comments: comments })
        });

        if (!response.ok) throw new Error("Erreur de connexion à l'API (Vérifiez uvicorn)");

        const data = await response.json();
        
        // 3. Affichage
        currentData = data.results; // Sauvegarde pour les filtres
        displayStats(data.stats);
        renderComments(currentData);
        
        document.getElementById('results-area').classList.remove('hidden');

    } catch (error) {
        showError(error.message);
    } finally {
        toggleLoader(false);
    }
}

// --- FONCTION CRITIQUE : EXTRACTION DES COMMENTAIRES ---
// Cette fonction est exécutée dans le contexte de la page YouTube
function extractCommentsFromPage() {
    // Stratégie 1 : Chercher l'ID standard (Méthode classique)
    let elements = document.querySelectorAll('#content-text');

    // Stratégie 2 : Si la méthode classique échoue, chercher la classe spécifique (Nouvelle méthode)
    if (elements.length === 0) {
        // On cible les spans qui ont le role="text" pour éviter les titres/descriptions
        elements = document.querySelectorAll('.yt-core-attributed-string[role="text"]');
    }

    // Traitement et nettoyage
    const comments = Array.from(elements)
        .map(el => el.innerText.trim()) // Récupère le texte visible
        .filter(text => text.length > 0) // Supprime les lignes vides
        .slice(0, 50); // On garde les 50 premiers pour la rapidité

    return comments;
}

function displayStats(stats) {
    // Calcul du pourcentage, protection contre la division par zéro
    const ratio = stats.total > 0 ? (stats.positive_ratio * 100).toFixed(0) : 0;
    document.getElementById('score-pos').innerText = ratio + '%';
    document.getElementById('total-count').innerText = stats.total;
}

function renderComments(items) {
    const list = document.getElementById('comments-list');
    list.innerHTML = '';

    if (items.length === 0) {
        list.innerHTML = '<li style="padding:10px; text-align:center;">Aucun résultat pour ce filtre.</li>';
        return;
    }

    items.forEach(item => {
        const li = document.createElement('li');
        li.className = `comment-item tag-${item.label}`;
        
        // Sécurisation contre l'injection XSS simple
        const safeComment = item.comment.replace(/</g, "&lt;").replace(/>/g, "&gt;");
        
        li.innerHTML = `
            <span class="sentiment-badge">${item.label} (${(item.confidence * 100).toFixed(0)}%)</span>
            ${safeComment}
        `;
        list.appendChild(li);
    });
}

function applyFilter(filter, clickedBtn) {
    // Gestion UI des boutons
    document.querySelectorAll('.filter-btn').forEach(b => b.classList.remove('active'));
    clickedBtn.classList.add('active');

    // Filtrage des données
    if (filter === 'all') {
        renderComments(currentData);
    } else {
        const filtered = currentData.filter(item => item.label === filter);
        renderComments(filtered);
    }
}

function toggleTheme() {
    if (document.body.hasAttribute('data-theme')) {
        document.body.removeAttribute('data-theme');
        localStorage.setItem('theme', 'light');
    } else {
        document.body.setAttribute('data-theme', 'dark');
        localStorage.setItem('theme', 'dark');
    }
}

function copyResults() {
    if (currentData.length === 0) return;
    const text = currentData.map(c => `[${c.label}] ${c.comment}`).join('\n');
    navigator.clipboard.writeText(text).then(() => alert('Résultats copiés dans le presse-papier !'));
}

function toggleLoader(show) {
    const loader = document.getElementById('loader');
    if(loader) loader.classList.toggle('hidden', !show);
}

function resetUI() {
    const errorMsg = document.getElementById('error-msg');
    const resultsArea = document.getElementById('results-area');
    
    if(errorMsg) errorMsg.classList.add('hidden');
    if(resultsArea) resultsArea.classList.add('hidden');
}

function showError(msg) {
    const el = document.getElementById('error-msg');
    if(el) {
        el.innerText = msg;
        el.classList.remove('hidden');
    }
}