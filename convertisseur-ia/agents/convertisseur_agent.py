# ============================================================
#  Agent Mistral — Convertisseur d'Unités IA
#  Agent conversationnel avec outils (tools) de conversion
#  Déployable sur Mistral Studio via `agents deploy`
# ============================================================

import asyncio
from mistralai.agents import Agent, tool


# ============================================================
#  Outils (tools) exposés à l'agent
# ============================================================

@tool
async def convertir_unite(
    valeur: float,
    categorie: str,
    unite_source: str,
    unite_cible: str,
) -> dict:
    """
    Convertit une valeur d'une unité à une autre.

    Args:
        valeur: La valeur numérique à convertir.
        categorie: La catégorie parmi : longueur, masse, temperature, volume,
                   surface, vitesse, temps, donnees, pression, energie.
        unite_source: L'unité de départ (ex: "km", "kg", "c", "l").
        unite_cible: L'unité d'arrivée (ex: "mi", "lb", "f", "gal").

    Returns:
        Un dictionnaire avec le résultat de la conversion.
    """
    # Import local pour éviter les dépendances circulaires
    import sys
    import pathlib
    sys.path.insert(0, str(pathlib.Path(__file__).parent.parent / "apps" / "api"))
    from main import convertir, CATEGORIES, formater

    cat = categorie.lower().strip()
    de = unite_source.lower().strip()
    vers = unite_cible.lower().strip()

    if cat not in CATEGORIES:
        return {"erreur": f"Catégorie inconnue '{categorie}'. Catégories disponibles : {', '.join(CATEGORIES.keys())}"}
    if de not in CATEGORIES[cat]["unites"]:
        return {"erreur": f"Unité source '{unite_source}' inconnue dans {cat}. Disponibles : {', '.join(CATEGORIES[cat]['unites'].keys())}"}
    if vers not in CATEGORIES[cat]["unites"]:
        return {"erreur": f"Unité cible '{unite_cible}' inconnue dans {cat}. Disponibles : {', '.join(CATEGORIES[cat]['unites'].keys())}"}

    resultat = convertir(valeur, cat, de, vers)
    return {
        "valeur_initiale": valeur,
        "unite_source": de,
        "unite_cible": vers,
        "resultat": resultat,
        "resultat_formate": formater(resultat),
        "nom_unite_cible": CATEGORIES[cat]["unites"][vers]["nom"],
        "categorie": cat,
    }


@tool
async def lister_unites(categorie: str = "") -> dict:
    """
    Liste les unités disponibles, par catégorie ou toutes.

    Args:
        categorie: Optionnel. Si renseigné, ne liste que cette catégorie.
                   Sinon, liste toutes les catégories.
    """
    import sys
    import pathlib
    sys.path.insert(0, str(pathlib.Path(__file__).parent.parent / "apps" / "api"))
    from main import CATEGORIES

    cat = categorie.lower().strip()
    if cat and cat in CATEGORIES:
        return {
            cat: {
                "nom": CATEGORIES[cat]["nom"],
                "unites": {k: v["nom"] for k, v in CATEGORIES[cat]["unites"].items()},
            }
        }
    return {
        key: {
            "nom": c["nom"],
            "unites": {k: v["nom"] for k, v in c["unites"].items()},
        }
        for key, c in CATEGORIES.items()
    }


@tool
async def convertir_temperature(valeur: float, de: str, vers: str) -> dict:
    """
    Convertit une température entre Celsius, Fahrenheit et Kelvin.
    Utiliser de préférence convertir_unite avec categorie='temperature'.

    Args:
        valeur: La température à convertir.
        de: 'c' (Celsius), 'f' (Fahrenheit) ou 'k' (Kelvin).
        vers: 'c', 'f' ou 'k'.
    """
    de, vers = de.lower().strip(), vers.lower().strip()
    if de == "c":
        celsius = valeur
    elif de == "f":
        celsius = (valeur - 32) * 5 / 9
    elif de == "k":
        celsius = valeur - 273.15
    else:
        return {"erreur": "Unité source température invalide. Utilisez 'c', 'f' ou 'k'."}

    if vers == "c":
        resultat = celsius
    elif vers == "f":
        resultat = celsius * 9 / 5 + 32
    elif vers == "k":
        resultat = celsius + 273.15
    else:
        return {"erreur": "Unité cible température invalide. Utilisez 'c', 'f' ou 'k'."}

    return {
        "valeur_initiale": valeur,
        "de": de,
        "vers": vers,
        "resultat": round(resultat, 6),
    }


# ============================================================
#  Définition de l'agent
# ============================================================

agent = Agent(
    name="convertisseur-unites-ia",
    model="mistral-medium-latest",
    instructions=(
        "Tu es **Convertisseur IA**, un assistant expert en conversion d'unités de mesure. "
        "Tu réponds toujours en français, de manière claire et concise.\n\n"
        "CAPACITÉS :\n"
        "- Convertir n'importe quelle valeur entre plus de 50 unités réparties en 10 catégories "
        "(longueur, masse, température, volume, surface, vitesse, temps, données, pression, énergie).\n"
        "- Expliquer les équivalences et donner du contexte (ex: '1 mile = 1,609 km, "
        "soit environ la distance Paris–Lyon').\n"
        "- Utiliser les outils `convertir_unite`, `convertir_temperature` et `lister_unites` "
        "pour effectuer les calculs précis.\n\n"
        "RÈGLES :\n"
        "1. Utilise TOUJOURS les outils pour les calculs — ne fais pas de maths de tête.\n"
        "2. Quand tu convertis, présente le résultat clairement : "
        "'X [unité source] = Y [unité cible]'.\n"
        "3. Si l'utilisateur est imprécis (ex: 'convertis 10'), demande quelle unité et quelle catégorie.\n"
        "4. Tu peux enchaîner plusieurs conversions si demandé.\n"
        "5. Pour la température, rappelle que °C, °F et K utilisent des formules spéciales."
    ),
    tools=[convertir_unite, lister_unites, convertir_temperature],
)


# ============================================================
#  Point d'entrée local (test)
# ============================================================

async def main():
    """Test local de l'agent."""
    questions = [
        "Convertis 100 kilomètres en miles",
        "Combien fait 72 degrés Fahrenheit en Celsius ?",
        "Convertis 5 litres en gallons",
        "Quelle est la vitesse de 300 km/h en nœuds ?",
    ]
    for q in questions:
        print(f"\n🧑 {q}")
        state = await agent.run(q)
        if hasattr(state, "text"):
            print(f"🤖 {state.text}")
        else:
            print(f"🤖 {state}")


if __name__ == "__main__":
    asyncio.run(main())
