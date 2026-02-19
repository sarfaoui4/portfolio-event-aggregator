# Event Aggregator & Data Cleaning Pipeline

**Portfolio project demonstrating web scraping, data cleaning, and multi-source aggregation**

---

## 🎯 Problématique

Centraliser les événements culturels/loisirs de plusieurs sources en un dataset propre et exploitable. Les organisateurs, touristes, et plateformes ont besoin de données structurées provenant de sites disparates avec des formats inconsistants.

## 🛠️ Stack Technique

- **Python 3.9+**
- BeautifulSoup4 + Requests (scraping)
- Pandas (data cleaning & normalization)
- Pydantic (data validation)
- ics (export calendrier)
- Matplotlib (visualisations simples)

## 📦 Structure du Projet

```
portfolio-event-aggregator/
├── src/
│   ├── scrapers/
│   │   ├── base.py          # Classe abstraite de scraper
│   │   ├── sortiraparis.py  # Scraper SortiraParis
│   │   ├── billetweb.py     # Scraper BilletWeb
│   │   └--- placedespectacles.py # Scraper Place des Spectacles
│   ├── cleaners.py          # Nettoyage & déduplication
│   ├── models.py            # Modèles de données Pydantic
│   ├── export.py            # CSV, JSON, ICS export
│   └── pipeline.py          # Orchestration complète
├── data/
│   ├── raw/                 # Données brutes par source
│   ├── cleaned/             # Dataset consolidé
│   └── samples/             # Exemples pour le README
├── tests/
├── notebooks/
│   └── analysis.ipynb       # Analyse & visualisations
├── requirements.txt
├── .gitignore
└── main.py                  # Point d'entrée CLI
```

## 🚀 Résultats

- **Dataset consolidé** : 50-100 événements réels extraits sur 3 sources
- **Taux de doublons détectés** : ~15-20% (mêmes événements listés sur plusieurs sites)
- **Nettoyage appliqué** :
  - Parsing de dates multi-formats → ISO 8601
  - Normalisation des prix (gratuit, €, plage)
  - Geocoding des adresses (si API dispo, sinon ville seule)
  - Suppression des events passés
  - Standardisation des catégories

- **Exports disponibles** :
  - `events.csv` (prêt pour Excel/Sheets)
  - `events.json` (pour APIs)
  - `calendar.ics` (import Google/Apple Calendar)

## 💡 Ce que ça démontre

✅ **Scraping robuste** : gère differentes structures HTML, retry logic, rate limiting  
✅ **Data cleaning professionnel** : validation, deduplication, transformation  
✅ **Architecture modulaire** : ajouter une nouvelle source = nouvelle classe de 50-100 lignes  
✅ **Documentation claire** : README, docstrings, exemples  
✅ **Livrables exploitation immediates** : formats standards

## 🔧 Installation

```bash
git clone https://github.com/TON_USERNAME/portfolio-event-aggregator.git
cd portfolio-event-aggregator
pip install -r requirements.txt
python main.py --sources all --output data/cleaned/
```

## 📊 Visualisation

![Sample output chart](data/samples/chart.png)

Exemple de sortie (top 5 événements) :

| Titre | Date | Lieu | Prix | Source |
|-------|------|------|------|--------|
| Concert Jazz en Ville | 2025-03-15 | Paris 11ème | 15€ | SortiraParis |
| Festival de Courts | 2025-03-20 | La Bellevilloise | Gratuit | BilletWeb |

---

## 🤝 Pourquoi ce projet sur Upwork ?

Je peux appliquer cette même approche à tes besoins :
- Scraping de concurrents, prix, listings
- Consolidation de sources multiples
- Nettoyage et formatage pourBI/analyses
- Automatisation reproductible avec monitoring

**Contacte-moi pour adaptation à ton cas d'usage spécifique.**
