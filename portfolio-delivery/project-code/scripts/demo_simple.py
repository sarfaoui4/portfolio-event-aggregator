"""Standalone demo - no external dependencies beyond stdlib."""
import csv
import json
from datetime import datetime, timedelta
from pathlib import Path
import random

def generate_sample_events(count: int = 30):
    """Generate realistic sample events."""
    titles = [
        "Concert Jazz en Ville", "Festival de Courts Métrages", "Exposition Art Moderne",
        "Atelier Dessin pour Débutants", "Marché Artisanal", "Conférence Tech",
        "Soirée Poetry Slam", "Cours de Cuisine Italienne", "Ballet Roméo et Juliette",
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
        event_date = base_date + timedelta(days=i % 15, hours=(i % 4) * 2)
        start = event_date
        end = event_date + timedelta(hours=random.choice([1, 2, 3]))

        event = {
            "title": titles[i % len(titles)],
            "start_date": start.isoformat(),
            "end_date": end.isoformat(),
            "venue": venues[i % len(venues)],
            "city": cities[i % len(cities)],
            "price": prices[i % len(prices)],
            "category": categories[i % len(categories)],
            "source": sources[i % len(sources)],
            "source_url": f"https://example.com/event/{i}",
            "description": f"Sample event #{i} - a great {categories[i % len(categories)].lower()} experience."
        }
        events.append(event)

    return events

def main():
    print("="*60)
    print("PORTFOLIO EVENT AGGREGATOR - DEMO MODE (Simple)")
    print("="*60)
    print("Generating synthetic data for portfolio showcase...")

    events = generate_sample_events(50)

    # Ensure output dirs
    Path("data/cleaned").mkdir(parents=True, exist_ok=True)
    Path("data/samples").mkdir(parents=True, exist_ok=True)
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')

    # CSV
    csv_path = f"data/cleaned/events_demo_{timestamp}.csv"
    fieldnames = ['title', 'start_date', 'end_date', 'venue', 'city', 'price', 'category', 'source', 'source_url', 'description']
    with open(csv_path, 'w', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(events)
    print(f"✓ CSV written: {csv_path}")

    # JSON
    json_path = f"data/cleaned/events_demo_{timestamp}.json"
    data = {
        "generated_at": datetime.now().isoformat(),
        "total_events": len(events),
        "events": events
    }
    with open(json_path, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    print(f"✓ JSON written: {json_path}")

    # Summary
    print("\n" + "="*80)
    print(f"EVENT AGGREGATION RESULTS: {len(events)} upcoming events")
    print("="*80)
    print(f"{'Date':<12} {'Event':<35} {'Lieu':<25} {'Prix':<15} {'Source'}")
    print("-"*80)
    for e in events[:10]:
        date_str = e['start_date'][:10]
        title_short = (e['title'][:32] + '..') if len(e['title']) > 34 else e['title']
        venue_short = (e['venue'][:22] + '..') if len(e['venue']) > 25 else e['venue']
        print(f"{date_str:<12} {title_short:<35} {venue_short:<25} {e['price']:<15} {e['source']}")
    if len(events) > 10:
        print(f"... and {len(events) - 10} more")
    print("="*80)

    print("\n✅ Demo complete! Use these files in your portfolio.")
    print("="*60)

if __name__ == "__main__":
    main()
