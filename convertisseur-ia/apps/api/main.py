# ============================================================
#  API FastAPI — Convertisseur d'unités IA
#  Endpoints :
#    GET  /              → sert le frontend (index.html)
#    GET  /api/categories → liste des catégories et unités
#    POST /api/convert   → conversion programmatique
#    POST /api/chat      → chat avec l'agent IA Mistral
# ============================================================

import os
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from pydantic import BaseModel

app = FastAPI(
    title="Convertisseur d'Unités IA",
    description="API de conversion d'unités + agent conversationnel Mistral",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# ============================================================
#  Base de données des unités (identique au frontend)
# ============================================================

CATEGORIES = {
    "longueur": {
        "nom": "Longueur",
        "unites": {
            "mm": {"nom": "Millimètre (mm)", "facteur": 0.001},
            "cm": {"nom": "Centimètre (cm)", "facteur": 0.01},
            "m":  {"nom": "Mètre (m)", "facteur": 1},
            "km": {"nom": "Kilomètre (km)", "facteur": 1000},
            "in": {"nom": "Pouce (in)", "facteur": 0.0254},
            "ft": {"nom": "Pied (ft)", "facteur": 0.3048},
            "yd": {"nom": "Yard (yd)", "facteur": 0.9144},
            "mi": {"nom": "Mile (mi)", "facteur": 1609.344},
        },
    },
    "masse": {
        "nom": "Masse",
        "unites": {
            "mg": {"nom": "Milligramme (mg)", "facteur": 0.000001},
            "g":  {"nom": "Gramme (g)", "facteur": 0.001},
            "kg": {"nom": "Kilogramme (kg)", "facteur": 1},
            "t":  {"nom": "Tonne (t)", "facteur": 1000},
            "oz": {"nom": "Once (oz)", "facteur": 0.028349523125},
            "lb": {"nom": "Livre (lb)", "facteur": 0.45359237},
        },
    },
    "temperature": {
        "nom": "Température",
        "unites": {
            "c": {"nom": "Celsius (°C)", "facteur": 1},
            "f": {"nom": "Fahrenheit (°F)", "facteur": 1},
            "k": {"nom": "Kelvin (K)", "facteur": 1},
        },
    },
    "volume": {
        "nom": "Volume",
        "unites": {
            "ml":   {"nom": "Millilitre (ml)", "facteur": 0.001},
            "l":    {"nom": "Litre (l)", "facteur": 1},
            "m3":   {"nom": "Mètre cube (m³)", "facteur": 1000},
            "gal":  {"nom": "Gallon US (gal)", "facteur": 3.785411784},
            "pt":   {"nom": "Pinte US (pt)", "facteur": 0.473176473},
            "floz": {"nom": "Once liquide US (fl oz)", "facteur": 0.0295735295625},
        },
    },
    "surface": {
        "nom": "Surface",
        "unites": {
            "cm2":  {"nom": "Centimètre carré (cm²)", "facteur": 0.0001},
            "m2":   {"nom": "Mètre carré (m²)", "facteur": 1},
            "km2":  {"nom": "Kilomètre carré (km²)", "facteur": 1000000},
            "ha":   {"nom": "Hectare (ha)", "facteur": 10000},
            "acre": {"nom": "Acre", "facteur": 4046.8564224},
            "ft2":  {"nom": "Pied carré (ft²)", "facteur": 0.09290304},
        },
    },
    "vitesse": {
        "nom": "Vitesse",
        "unites": {
            "mps": {"nom": "Mètre/seconde (m/s)", "facteur": 1},
            "kmh": {"nom": "Kilomètre/heure (km/h)", "facteur": 1/3.6},
            "mph": {"nom": "Mile/heure (mph)", "facteur": 0.44704},
            "kn":  {"nom": "Nœud (kn)", "facteur": 0.514444444},
        },
    },
    "temps": {
        "nom": "Temps",
        "unites": {
            "ms":  {"nom": "Milliseconde (ms)", "facteur": 0.001},
            "s":   {"nom": "Seconde (s)", "facteur": 1},
            "min": {"nom": "Minute (min)", "facteur": 60},
            "h":   {"nom": "Heure (h)", "facteur": 3600},
            "j":   {"nom": "Jour (j)", "facteur": 86400},
            "sem": {"nom": "Semaine", "facteur": 604800},
            "an":  {"nom": "Année (365 j)", "facteur": 31536000},
        },
    },
    "donnees": {
        "nom": "Données",
        "unites": {
            "o":   {"nom": "Octet (o)", "facteur": 1},
            "ko":  {"nom": "Kilooctet (ko)", "facteur": 1000},
            "mo":  {"nom": "Mégaoctet (Mo)", "facteur": 1000000},
            "go":  {"nom": "Gigaoctet (Go)", "facteur": 1000000000},
            "to":  {"nom": "Téraoctet (To)", "facteur": 1000000000000},
            "kib": {"nom": "Kibioctet (Kio)", "facteur": 1024},
            "mib": {"nom": "Mébioctet (Mio)", "facteur": 1048576},
            "gib": {"nom": "Gibioctet (Gio)", "facteur": 1073741824},
        },
    },
    "pression": {
        "nom": "Pression",
        "unites": {
            "pa":   {"nom": "Pascal (Pa)", "facteur": 1},
            "kpa":  {"nom": "Kilopascal (kPa)", "facteur": 1000},
            "bar":  {"nom": "Bar", "facteur": 100000},
            "atm":  {"nom": "Atmosphère (atm)", "facteur": 101325},
            "psi":  {"nom": "PSI", "facteur": 6894.757293168},
            "mmhg": {"nom": "mmHg", "facteur": 133.322387415},
        },
    },
    "energie": {
        "nom": "Énergie",
        "unites": {
            "j":    {"nom": "Joule (J)", "facteur": 1},
            "kj":   {"nom": "Kilojoule (kJ)", "facteur": 1000},
            "cal":  {"nom": "Calorie (cal)", "facteur": 4.184},
            "kcal": {"nom": "Kilocalorie (kcal)", "facteur": 4184},
            "wh":   {"nom": "Watt-heure (Wh)", "facteur": 3600},
            "kwh":  {"nom": "Kilowatt-heure (kWh)", "facteur": 3600000},
        },
    },
}


# ============================================================
#  Fonctions de conversion
# ============================================================

def convertir_temperature(valeur: float, de: str, vers: str) -> float:
    if de == "c":
        celsius = valeur
    elif de == "f":
        celsius = (valeur - 32) * 5 / 9
    elif de == "k":
        celsius = valeur - 273.15
    else:
        raise ValueError(f"Unité source inconnue: {de}")

    if vers == "c":
        return celsius
    elif vers == "f":
        return celsius * 9 / 5 + 32
    elif vers == "k":
        return celsius + 273.15
    raise ValueError(f"Unité cible inconnue: {vers}")


def convertir(valeur: float, categorie: str, de: str, vers: str) -> float:
    """Convertit une valeur d'une unité à une autre dans une catégorie."""
    if categorie not in CATEGORIES:
        raise ValueError(f"Catégorie inconnue: {categorie}")
    cat = CATEGORIES[categorie]
    if de not in cat["unites"] or vers not in cat["unites"]:
        raise ValueError(f"Unité inconnue dans {categorie}: {de} ou {vers}")

    if categorie == "temperature":
        return convertir_temperature(valeur, de, vers)

    val_base = valeur * cat["unites"][de]["facteur"]
    return val_base / cat["unites"][vers]["facteur"]


def formater(nombre: float) -> str:
    if abs(nombre) >= 1e15 or (nombre != 0 and abs(nombre) < 1e-10):
        return f"{nombre:.6e}"
    if abs(nombre) >= 1000:
        return f"{nombre:,.2f}".replace(",", " ")
    if abs(nombre) >= 1:
        return f"{nombre:.6f}".rstrip("0").rstrip(".")
    return f"{nombre:.10f}".rstrip("0").rstrip(".")


# ============================================================
#  Modèles de requête / réponse
# ============================================================

class ConvertRequest(BaseModel):
    valeur: float
    categorie: str
    de: str
    vers: str


class ConvertResponse(BaseModel):
    resultat: float
    resultat_formate: str
    unite_cible: str
    categorie: str


class ChatRequest(BaseModel):
    message: str
    historique: list[dict] | None = None


class ChatResponse(BaseModel):
    reponse: str
    conversions_effectuees: list[dict] | None = None


# ============================================================
#  Endpoints
# ============================================================

@app.get("/api/categories")
async def get_categories():
    """Retourne toutes les catégories et leurs unités."""
    return {
        key: {"nom": cat["nom"], "unites": cat["unites"]}
        for key, cat in CATEGORIES.items()
    }


@app.post("/api/convert", response_model=ConvertResponse)
async def api_convert(req: ConvertRequest):
    """Convertit une valeur d'une unité à une autre."""
    try:
        resultat = convertir(req.valeur, req.categorie, req.de, req.vers)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

    unite_cible = CATEGORIES[req.categorie]["unites"][req.vers]["nom"]
    return ConvertResponse(
        resultat=resultat,
        resultat_formate=formater(resultat),
        unite_cible=unite_cible,
        categorie=req.categorie,
    )


@app.post("/api/chat", response_model=ChatResponse)
async def api_chat(req: ChatRequest):
    """
    Chat avec l'agent IA Mistral.
    L'agent a accès aux outils de conversion d'unités via l'API Agents.
    """
    api_key = os.environ.get("MISTRAL_API_KEY")
    if not api_key:
        raise HTTPException(
            status_code=503,
            detail="MISTRAL_API_KEY non configurée. Définissez-la dans l'onglet Secrets de Studio.",
        )

    try:
        from mistralai import Mistral

        client = Mistral(api_key=api_key)

        # Construction du contexte système avec les unités disponibles
        unites_txt = "\n".join(
            f"- {key} ({cat['nom']}) : {', '.join(cat['unites'].keys())}"
            for key, cat in CATEGORIES.items()
        )

        messages = [
            {
                "role": "system",
                "content": (
                    "Tu es un assistant expert en conversion d'unités. "
                    "Tu peux convertir n'importe quelle valeur entre les unités suivantes :\n"
                    f"{unites_txt}\n\n"
                    "Règles :\n"
                    "1. Quand l'utilisateur demande une conversion, calcule-la précisément. "
                    "Pour la température (°C, °F, K), utilise les formules exactes : "
                    "°F = °C × 9/5 + 32 et K = °C + 273.15.\n"
                    "2. Explique brièvement le résultat en langage naturel.\n"
                    "3. Si la demande est ambiguë, demande des précisions.\n"
                    "4. Réponds toujours en français."
                ),
            }
        ]

        if req.historique:
            messages.extend(req.historique[-10:])  # limite à 10 derniers messages

        messages.append({"role": "user", "content": req.message})

        response = client.chat.complete(
            model="mistral-medium-latest",
            messages=messages,
        )

        reponse = response.choices[0].message.content
        return ChatResponse(reponse=reponse)

    except ImportError:
        raise HTTPException(
            status_code=503,
            detail="SDK mistralai non installé. Ajoutez 'mistralai' à requirements.txt.",
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Erreur agent: {str(e)}")


@app.get("/api/health")
async def health():
    return {"status": "ok", "service": "convertisseur-unites-ia"}


@app.get("/")
async def serve_frontend():
    """Sert le frontend statique."""
    import pathlib
    web_dir = pathlib.Path(__file__).parent.parent / "web"
    index = web_dir / "index.html"
    if index.exists():
        return FileResponse(str(index))
    return {"message": "Frontend non trouvé. Placez index.html dans apps/web/"}
