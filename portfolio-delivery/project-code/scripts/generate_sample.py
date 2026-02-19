"""Generate sample data for portfolio demo if scrapers fail or for quick testing."""
import csv
import json
from datetime import datetime, timedelta
from pathlib import Path

def generate_sample_events(count: int = 30):
    """Generate realistic sample events."""
    titles = [
        "Concert Jazz en Ville", "Festival de Courts Métrages", "Exposition Art Moderne",
        "Atelier Dessin pour Débutants", "Marché Artisanal", "Conférence Tech",
        "Soirée Poetry Slam", " Cours de Cuisine Italienne", "Ballet Roméo et Juliette",
        "Spectacle pour Enfants", "Randonnée Urbaine", "Vernissage Gallery",
        "Pinot Noir Tasting", "Escape Game Mobile", "DIY Workshop Créatif"
    ]
    venues = [
        "Le Batofar", "La Bellevilloise", "La Cigale", "Théâtre du Châtelet",
        "Centre Pompidou", "Philharmonie", "La Maroquinerie", "La Machine du Moulin Rouge",
        "Point Ephémère", "La Gaîté Lyrique", "Café de la Danse", "Le Trianon"
    ]
    sources = ["SortiraParis", "BilletWeb", "PlaceDesSpectacles"]
    cities = ["Paris", "Lyon", "Marseille", "Toulouse", "Bordeaux"]
    prices = ["Gratuit", "10€", "15€", "20€", "25€", "10-25€"]
    categories = ["Concert", "Festival", "Exposition", "Atelier", "Conférence", "Théâtre"]

    base_date = datetime.now() + timedelta(days=1)
    events = []

    for i in range(count):
        # Avoid exact duplicates
        event_date = base_date + timedelta(days=i % 15, hours=(i % 4) * 2)
        event = {
            "title": titles[i % len(titles)],
            "start_date": event_date.isoformat(),
            "end_date": (event_date + timedelta(hours=2)).isoformat(),
            "venue": venues[i % len(venues)],
            "city": cities[i % len(cities)],
            "price": prices[i % len(prices)],
            "category": categories[i % len(categories)],
            "source": sources[i % len(sources)],
            "source_url": f"https://example.com/event/{i}",
        }
        events.append(event)

    # Write to sample files
    samples_dir = Path("data/samples")
    samples_dir.mkdir(parents=True, exist_ok=True)

    # JSON
    json_path = samples_dir / "sample_events.json"
    with open(json_path, 'w', encoding='utf-8') as f:
        json.dump({"events": events, "generated_at": datetime.now().isoformat()}, f, indent=2)
    print(f"✓ Sample JSON written to {json_path}")

    # CSV
    csv_path = samples_dir / "sample_events.csv"
    fieldnames = ['title', 'start_date', 'end_date', 'venue', 'city', 'price', 'category', 'source', 'source_url']
    with open(csv_path, 'w', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(events)
    print(f"✓ Sample CSV written to {csv_path}")

    return events


if __name__ == "__main__":
    generate_sample_events(30)
