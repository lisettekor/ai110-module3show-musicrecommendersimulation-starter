"""
Command line runner for the Music Recommender Simulation.

This file helps you quickly run and test your recommender.

You will implement the functions in recommender.py:
- load_songs
- score_song
- recommend_songs
"""

from typing import Dict, List

from src.recommender import load_songs, recommend_songs

# A few distinct listener profiles to demo how the recommender responds
# to different tastes. Each is a user_prefs dict understood by score_song().
USER_PROFILES: Dict[str, Dict] = {
    "High-Energy Pop": {"genre": "pop", "mood": "happy", "energy": 0.9},
    "Chill Lofi": {"genre": "lofi", "mood": "chill", "energy": 0.4, "likes_acoustic": True},
    "Deep Intense Rock": {"genre": "rock", "mood": "intense", "energy": 0.9},
}


def print_recommendations(name: str, user_prefs: Dict, songs: List[Dict], k: int = 5) -> None:
    """Print a ranked, readable block of top-k recommendations for one profile."""
    recommendations = recommend_songs(user_prefs, songs, k=k)

    print()
    print("=" * 60)
    print(f"  {name}")
    print(
        "  (genre="
        f"{user_prefs.get('genre')}, "
        f"mood={user_prefs.get('mood')}, "
        f"energy={user_prefs.get('energy')})"
    )
    print("=" * 60)

    for rank, (song, score, explanation) in enumerate(recommendations, start=1):
        print(f"\n{rank}. {song['title']} - {song['artist']}")
        print(f"   Score: {score:.2f}")
        print("   Reasons:")
        for reason in explanation.split("; "):
            print(f"     - {reason}")


def main() -> None:
    songs = load_songs("data/songs.csv")
    print(f"Loaded songs: {len(songs)}")

    for name, user_prefs in USER_PROFILES.items():
        print_recommendations(name, user_prefs, songs, k=5)

    print()


if __name__ == "__main__":
    main()
