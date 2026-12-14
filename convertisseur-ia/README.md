# ⚡ Convertisseur d'Unités IA — Mistral Studio

Application full-stack déployée sur **Mistral Studio** : convertisseur d'unités universel
avec un **agent IA conversationnel** propulsé par les modèles Mistral.

## 🏗️ Architecture

```
convertisseur-ia/
├── mistral.yaml                  # Config de l'app Studio
├── apps/
│   ├── web/
│   │   └── index.html            # Frontend : convertisseur + chat IA
│   └── api/
│       ├── main.py               # API FastAPI (/convert, /chat, /categories)
│       └── requirements.txt      # fastapi, uvicorn, mistralai
└── agents/
    └── convertisseur_agent.py    # Agent Mistral avec tools de conversion
```

## ✨ Fonctionnalités

| Composant | Description |
|-----------|-------------|
| 🧮 **Convertisseur** | 10 catégories, ~50 unités, conversion instantanée côté client |
| 💬 **Chat IA** | Agent Mistral qui comprend le langage naturel ("convertis 100 km en miles") |
| 🔧 **API REST** | `GET /api/categories`, `POST /api/convert`, `POST /api/chat` |
| 🤖 **Agent + Tools** | Outils `convertir_unite`, `convertir_temperature`, `lister_unites` |

## 🚀 Déploiement sur Mistral Studio

### Prérequis
- Un compte [Mistral AI](https://console.mistral.ai) avec une clé API
- Le **Mistral CLI** installé : `pip install mistral-cli` (ou via `uv`)
- Docker (pour le test local de la base de données)

### Étapes

```bash
# 1. Cloner ce dépôt
git clone https://github.com/pierrecamenen/CalculMeca.git
cd CalculMeca/convertisseur-ia

# 2. Configurer la clé API localement (ne sera PAS commitée)
export MISTRAL_API_KEY="votre_cle_api"

# 3. Tester en local
mistral dev
# → ouvre l'app sur http://localhost:XXXX

# 4. Déployer sur Mistral Studio
mistral deploy
# → construit et déploie l'app, affiche l'URL publique

# 5. Configurer les secrets en production
# → Dans Studio > votre app > onglet "Secrets", ajouter :
#   MISTRAL_API_KEY = votre_cle_api
```

### Déployer l'agent séparément (optionnel)

```bash
cd agents
agents deploy convertisseur_agent.py
# L'agent sera hébergé et appelable via l'API Agents
```

## 🧪 Test local sans Studio

```bash
# API seule
cd apps/api
pip install -r requirements.txt
uvicorn main:app --reload --port 8000
# → http://localhost:8000/docs pour la doc Swagger

# Agent seul
cd agents
pip install mistralai-agents
python convertisseur_agent.py
```

## 📡 API

| Méthode | Endpoint | Body | Description |
|---------|----------|------|-------------|
| GET | `/api/categories` | — | Liste des catégories/unités |
| POST | `/api/convert` | `{valeur, categorie, de, vers}` | Conversion programmatique |
| POST | `/api/chat` | `{message, historique?}` | Chat avec l'agent IA |
| GET | `/api/health` | — | Health check |

## 📄 Licence

MIT — 2026
