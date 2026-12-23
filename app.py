#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
Safe X – Moteur de recherche minimaliste
"""

from collections import defaultdict
from flask import Flask, request, jsonify, render_template_string

# -------------------------------------------------
# 1️⃣  Classe SearchEngine (moteur de recherche)
# -------------------------------------------------
class SearchEngine:
    def __init__(self):
        # {mot : [doc_id, ...]}
        self.index = defaultdict(list)
        # [(doc_id, texte), ...]
        self.documents = []

    def add_document(self, doc_id: str, text: str):
        """Ajoute un document (ID + texte) à la base."""
        self.documents.append((doc_id, text))
        # on travaille en minuscules pour une recherche case‑insensitive
        words = text.lower().split()
        for w in words:
            self.index[w].append(doc_id)

    def build_index(self):
        """Rebuild l'index à partir des documents stockés."""
        self.index.clear()
        for doc_id, text in self.documents:
            words = text.lower().split()
            for w in words:
                self.index[w].append(doc_id)

    def search(self, query: str):
        """
        Retourne la liste des IDs de documents contenant au moins un des mots de `query`.
        La recherche est case‑insensitive.
        """
        query_lower = query.lower()
        ids = set()
        for w in query_lower.split():
            ids.update(self.index.get(w, []))
        return sorted(ids)          # on enlève les doublons

# -------------------------------------------------
# 2️⃣  Application Flask
# -------------------------------------------------
app = Flask(__name__)

# Instance du moteur – créée une seule fois (lazy‑initialisation)
engine = None
def get_engine():
    global engine
    if engine is None:
        engine = SearchEngine()
        # Exemple de corpus (vous pouvez le remplacer par vos propres données)
        engine.add_document("id_001", "La sécurité informatique est essentielle.")
        engine.add_document("id_002", "Les pare-feu protègent le réseau contre les attaques.")
        engine.add_document("id_003", "Le chiffrement des données garantit la confidentialité.")
        engine.build_index()
    return engine

# -------------------------------------------------
# 3️⃣  Templates HTML (embarqué dans une chaîne)
# -------------------------------------------------
HTML_TEMPLATE = """
<!doctype html>
<html lang="fr">
<head>
    <meta charset="utf-8">
    <title>Safe X – Moteur de recherche</title>
    <style>
        body {font-family:Arial,Helvetica,sans-serif; margin:2rem;}
        h1 {color:#2c3e50;}
        input {padding:.5rem; width:70%;}
        button {padding:.5rem 1rem; background:#3498db; color:#fff; border:none; cursor:pointer;}
        .result {margin-top:1rem;}
    </style>
</head>
<body>
    <h1>🔎 Safe X – Moteur de recherche</h1>

    <form id="searchForm" method="POST" action="/api/search">
        <label for="q">Terme de recherche :</label><br>
        <input type="text" id="q" name="query" placeholder="exemple…" required><br><br>
        <button type="submit">Rechercher</button>
    </form>

    <div id="result" class="result"></div>

    <script>
        const form = document.getElementById('searchForm');
        const resultDiv = document.getElementById('result');

        form.addEventListener('submit', async e => {
            e.preventDefault();
            const term = document.getElementById('q').value.trim();
            if (!term) return;

            try {
                const resp = await fetch('/api/search', {
                    method: 'POST',
                    headers: {'Content-Type': 'application/json'},
                    body: JSON.stringify({query: term})
                });
                const data = await resp.json();
                if (data.results && data.results.length) {
                    resultDiv.innerHTML = '<strong>Résultats pour « ' + term + ' » :</strong><ul>';
                    data.results.forEach(id => {
                        resultDiv.innerHTML += '<li>ID ' + id + '</li>';
                    });
                    resultDiv.innerHTML += '</ul>';
                } else {
                    resultDiv.innerHTML = 'Aucun résultat trouvé.';
                }
            } catch (err) {
                resultDiv.innerHTML = 'Erreur : ' + err;
            }
        });
    </script>

    <p><a href="/admin">Voir les documents indexés (admin)</a></p>
</body>
</html>
"""

# -------------------------------------------------
