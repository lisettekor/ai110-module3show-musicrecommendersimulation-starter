import csv
from typing import List, Dict, Tuple, Optional
from dataclasses import dataclass

# --- Algorithm Recipe weights (see README "How The System Works") ---
GENRE_WEIGHT = 2.0        # exact genre match: the strongest signal, anchors the category
MOOD_WEIGHT = 1.0         # exact mood match: refines within the genre
ENERGY_WEIGHT = 1.5       # scales the energy-closeness similarity (0..1) into points
ACOUSTIC_BONUS = 0.5      # bonus when an acoustic-loving user gets a highly acoustic song
ACOUSTIC_THRESHOLD = 0.7  # a song counts as "highly acoustic" at or above this value


def _score(
    genre: str,
    mood: str,
    energy: float,
    acousticness: float,
    fav_genre: str,
    fav_mood: str,
    target_energy: float,
    likes_acoustic: bool,
) -> Tuple[float, List[str]]:
    """
    Shared scoring core used by both the functional and OOP paths.
    Implements the finalized Algorithm Recipe and returns (score, reasons).
    """
    score = 0.0
    reasons: List[str] = []

    if genre == fav_genre:
        score += GENRE_WEIGHT
        reasons.append(f"genre match ({genre}) (+{GENRE_WEIGHT:.1f})")

    if mood == fav_mood:
        score += MOOD_WEIGHT
        reasons.append(f"mood match ({mood}) (+{MOOD_WEIGHT:.1f})")

    # Energy closeness: 1.0 for an exact match, decaying toward 0 as they diverge.
    energy_similarity = 1.0 - abs(energy - target_energy)
    energy_points = ENERGY_WEIGHT * energy_similarity
    score += energy_points
    reasons.append(
        f"energy {energy:.2f} vs target {target_energy:.2f} (+{energy_points:.2f})"
    )

    if likes_acoustic and acousticness >= ACOUSTIC_THRESHOLD:
        score += ACOUSTIC_BONUS
        reasons.append(f"acoustic ({acousticness:.2f}) (+{ACOUSTIC_BONUS:.1f})")

    return score, reasons

@dataclass
class Song:
    """
    Represents a song and its attributes.
    Required by tests/test_recommender.py
    """
    id: int
    title: str
    artist: str
    genre: str
    mood: str
    energy: float
    tempo_bpm: float
    valence: float
    danceability: float
    acousticness: float

@dataclass
class UserProfile:
    """
    Represents a user's taste preferences.
    Required by tests/test_recommender.py
    """
    favorite_genre: str
    favorite_mood: str
    target_energy: float
    likes_acoustic: bool

class Recommender:
    """
    OOP implementation of the recommendation logic.
    Required by tests/test_recommender.py
    """
    def __init__(self, songs: List[Song]):
        self.songs = songs

    def _score_song(self, user: UserProfile, song: Song) -> Tuple[float, List[str]]:
        """Score one Song against a UserProfile, returning (score, reasons)."""
        return _score(
            song.genre,
            song.mood,
            song.energy,
            song.acousticness,
            user.favorite_genre,
            user.favorite_mood,
            user.target_energy,
            user.likes_acoustic,
        )

    def recommend(self, user: UserProfile, k: int = 5) -> List[Song]:
        """Return the top k songs ranked highest-first for the given user."""
        scored = [(self._score_song(user, song)[0], song) for song in self.songs]
        # Sort by score descending; ties keep their original (stable) order.
        scored.sort(key=lambda item: item[0], reverse=True)
        return [song for _, song in scored[:k]]

    def explain_recommendation(self, user: UserProfile, song: Song) -> str:
        """Return a human-readable sentence explaining a song's score."""
        score, reasons = self._score_song(user, song)
        reason_text = "; ".join(reasons) if reasons else "no strong matches"
        return f"'{song.title}' scored {score:.2f} — {reason_text}"

def load_songs(csv_path: str) -> List[Dict]:
    """
    Loads songs from a CSV file into a list of dictionaries.

    Numeric columns are converted from strings to numbers so the scoring
    logic can do math with them later. Required by src/main.py.
    """
    int_fields = {"id", "tempo_bpm"}
    float_fields = {"energy", "valence", "danceability", "acousticness"}

    songs: List[Dict] = []
    with open(csv_path, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            for field in int_fields:
                row[field] = int(row[field])
            for field in float_fields:
                row[field] = float(row[field])
            songs.append(row)

    return songs

def score_song(user_prefs: Dict, song: Dict) -> Tuple[float, List[str]]:
    """
    Scores a single song (dict) against user preferences (dict).
    Implements the Algorithm Recipe and returns (score, reasons).
    Required by recommend_songs() and src/main.py.
    """
    return _score(
        song["genre"],
        song["mood"],
        song["energy"],
        song["acousticness"],
        user_prefs.get("genre"),
        user_prefs.get("mood"),
        user_prefs.get("energy"),
        user_prefs.get("likes_acoustic", False),
    )

def recommend_songs(user_prefs: Dict, songs: List[Dict], k: int = 5) -> List[Tuple[Dict, float, str]]:
    """
    Scores every song, ranks them highest-first, and returns the top k as
    (song_dict, score, explanation) tuples. Required by src/main.py.
    """
    scored: List[Tuple[Dict, float, str]] = []
    for song in songs:
        score, reasons = score_song(user_prefs, song)
        explanation = "; ".join(reasons) if reasons else "no strong matches"
        scored.append((song, score, explanation))

    # Sort by score descending; ties keep their original (stable) order.
    scored.sort(key=lambda item: item[1], reverse=True)
    return scored[:k]
