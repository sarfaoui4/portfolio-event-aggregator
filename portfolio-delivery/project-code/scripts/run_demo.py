"""Demo runner: generate sample data and show pipeline capabilities."""
import sys
from pathlib import Path
sys.path.append(str(Path(__file__).parent.parent / 'src'))

from export import EventExporter
from models import Event
from datetime import datetime, timedelta

def demo():
    print("="*60)
    print("PORTFOLIO EVENT AGGREGATOR - DEMO MODE")
    print("="*60)
    print("(Generating synthetic data for portfolio showcase)")

    # Generate 50 realistic sample events
    events = generate_sample_events(50)

    # Clean, sort, compute days
    for e in events:
        e.compute_days_until()

    # Export
    Path("data/cleaned").mkdir(parents=True, exist_ok=True)
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    csv_path = f"data/cleaned/events_demo_{timestamp}.csv"
    json_path = f"data/cleaned/events_demo_{timestamp}.json"
    ics_path = f"data/cleaned/calendar_demo_{timestamp}.ics"

    EventExporter.to_csv(events, csv_path)
    EventExporter.to_json(events, json_path)
    EventExporter.to_ics(events, ics_path)
    EventExporter.print_summary(events)

    print("\nFILES CREATED:")
    print(f"  CSV:  {csv_path}")
    print(f"  JSON: {json_path}")
    print(f"  ICS:  {ics_path}")
    print("\n✅ Demo complete! Use these files in your portfolio.")
    print("="*60)

def generate_sample_events(count: int):
    """Same as in generate_sample.py but returning Event objects."""
    from datetime import datetime, timedelta
    import random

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

        event = Event(
            title=random.choice(titles),
            start_date=start,
            end_date=end,
            venue=random.choice(venues),
            city=random.choice(cities),
            price=random.choice(prices),
            category=random.choice(categories),
            source=random.choice(sources),
            source_url=f"https://example.com/event/{i}",
            description=f"Sample event #{i} - a great {random.choice(categories).lower()} experience."
        )
        events.append(event)

    return events


if __name__ == "__main__":
    demo()
