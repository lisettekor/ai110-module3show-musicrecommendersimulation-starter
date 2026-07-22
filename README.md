# 🎵 Music Recommender Simulation

## Project Summary

In this project you will build and explain a small music recommender system.

Your goal is to:

- Represent songs and a user "taste profile" as data
- Design a scoring rule that turns that data into recommendations
- Evaluate what your system gets right and wrong
- Reflect on how this mirrors real world AI recommenders

Real-world recommenders determines what the user is likely to enjoy by looking for items similar to their past choices or stated preferences. They balance several signals at once such as numeric traits, categories like genre, and behavioral patterns across users, and aim to reward those that fit a user's intent, rather than relying on popularity alone.

My version is purely content-based, using the user's stated preferences and each song's attributes, and not other listeners' behavior. A genre match anchors the score as the strongest signal, a mood match refines it, and songs also score higher when their energy is close to the user's target. It's built to be simple and explainable such that every score can be broken down feature by feature and driven by measurable similarity rather than an opaque model.

---

## How The System Works

Explain your design in plain language.

My system is fully content‑based. It uses the user’s stated preferences and each song’s attributes, not other listeners’ behavior. A matching genre is the strongest signal and anchors the score, a matching mood refines it, and songs also score higher when their energy is close to the user’s target. The design is intentionally simple and explainable such that every score can be broken down feature by feature and traced to measurable similarity rather than an opaque model.


Some prompts to answer:

- What features does each `Song` use in your system
  - For example: genre, mood, energy, tempo

Each song carries many attributes in the data — its genre, mood, and several numeric audio features (energy, danceability, acousticness, valence, and tempo). The current scoring rule, however, uses just four of them: `genre`, `mood`, `energy`, and `acousticness`. The rest are stored and available for future experiments, but they do not affect the score yet.

- What information does your `UserProfile` store

The user profile stores the listener’s stated preferences: their preferred genre, preferred mood, a target energy level, and a `likes_acoustic` flag that toggles a small bonus for highly acoustic tracks.

- How does your `Recommender` compute a score for each song

Each song starts at a score of 0 and earns points against the user’s preferences:

- **+2.0** if its genre matches the user’s favorite genre
- **+1.0** if its mood matches the user’s favorite mood
- **+1.5 × (1 − |song energy − target energy|)** for energy closeness — a gradient that ranges from 0 (far off) up to 1.5 (exact match)
- **+0.5** if the user likes acoustic music and the song is highly acoustic (acousticness ≥ 0.7)

The final score (maximum ≈ 5.0) is the sum of these components. Genre is weighted highest because it is the strongest "this is my kind of music" signal — it *anchors* the category, while mood *refines* within it. Energy is scored as a continuous similarity rather than an all-or-nothing match, and it is capped just below a genre match: a well-matched energy can break ties between same-genre songs, but it can never rescue a song from the wrong genre.

### Algorithm Recipe

```
score = 0.0

if song.genre == user.favorite_genre:        score += 2.0
if song.mood  == user.favorite_mood:          score += 1.0
score += 1.5 * (1 - abs(song.energy - user.target_energy))
if user.likes_acoustic and song.acousticness >= 0.7:  score += 0.5

# rank: sort all songs by score, descending; return the top K
```

| Signal | Type | Weight | Max points |
|---|---|---|---|
| Genre match | exact match | +2.0 | 2.0 |
| Mood match | exact match | +1.0 | 1.0 |
| Energy closeness | similarity (0–1) | ×1.5 | 1.5 |
| Acoustic preference | conditional bonus | +0.5 | 0.5 |
| | | **Total** | **≈ 5.0** |

- How do you choose which songs to recommend

Once all songs have been scored, the system sorts them from highest to lowest. The top‑scoring songs are recommended because they are the closest match to the user’s stated preferences. Every recommendation is fully explainable, since each score can be broken down feature by feature.

You can include a simple diagram or bullet list if helpful.


---

## Getting Started

### Setup

1. Create a virtual environment (optional but recommended):

   ```bash
   python -m venv .venv
   source .venv/bin/activate      # Mac or Linux
   .venv\Scripts\activate         # Windows

2. Install dependencies

```bash
pip install -r requirements.txt
```

3. Run the app:

```bash
python -m src.main
```

### Running Tests

Run the starter tests with:

```bash
pytest
```

You can add more tests in `tests/test_recommender.py`.

---

## Sample Recommendation Output

Running `python -m src.main` with the starter profile `{genre: "pop", mood: "happy", energy: 0.8}` produces:

```
Loaded songs: 21

============================================================
  Recommendations for: genre=pop, mood=happy, energy=0.8
============================================================

1. Golden Hour - Neon Echo
   Score: 4.48
   Reasons:
     - genre match (pop) (+2.0)
     - mood match (happy) (+1.0)
     - energy 0.79 vs target 0.80 (+1.48)

2. Sunrise City - Neon Echo
   Score: 4.47
   Reasons:
     - genre match (pop) (+2.0)
     - mood match (happy) (+1.0)
     - energy 0.82 vs target 0.80 (+1.47)

3. Gym Hero - Max Pulse
   Score: 3.30
   Reasons:
     - genre match (pop) (+2.0)
     - energy 0.93 vs target 0.80 (+1.30)

4. Rooftop Lights - Indigo Parade
   Score: 2.44
   Reasons:
     - mood match (happy) (+1.0)
     - energy 0.76 vs target 0.80 (+1.44)

5. Concrete Bloom - Blockprint
   Score: 1.50
   Reasons:
     - energy 0.80 vs target 0.80 (+1.50)
```

Each reason shows its point contribution, so the numbers under a song add up to its score — e.g. Golden Hour: 2.0 + 1.0 + 1.48 = 4.48.

A few things this output shows about the scoring recipe in action:

- The two top songs are both pop + happy and are separated only by the **energy tiebreaker** (4.48 vs 4.47).
- **Gym Hero** (right genre, wrong mood, 3.30) still outranks **Rooftop Lights** (right mood, wrong genre, 2.44) — the genre-over-mood weighting is visible here.
- **Concrete Bloom** matches neither genre nor mood but has a perfect energy match, earning exactly the capped **1.5** — energy alone can never lift a song into match territory.

**Screenshot or video** *(optional)*: <!-- Insert a screenshot or demo video link here -->

---

## Experiments You Tried

I ran three experiments against the pop/happy/0.8 profile (and a few others) to see how the scoring recipe responds to changes. The baseline top 5 is:

```
1. Golden Hour    (pop/happy)      4.48
2. Sunrise City   (pop/happy)      4.47
3. Gym Hero       (pop/intense)    3.30
4. Rooftop Lights (indie pop/happy) 2.44
5. Concrete Bloom (hip hop)        1.50
```

### 1. Lowering the genre weight from 2.0 to 0.5

With genre worth only 0.5, **Rooftop Lights** (indie pop / *happy*) jumped from #4 to #3, overtaking **Gym Hero** (pop / *intense*):

```
1. Golden Hour    (pop/happy)       2.98
2. Sunrise City   (pop/happy)       2.97
3. Rooftop Lights (indie pop/happy) 2.44   <- up from #4
4. Gym Hero       (pop/intense)     1.80   <- down from #3
```

**Takeaway:** genre weight is the main "diversity dial." When genre dominates (2.0), a wrong-mood song in the right genre still beats a right-mood song in a neighboring genre. Drop it to 0.5 and *mood* effectively takes over as the tiebreaker, so the list diversifies across genres. This directly confirms the genre-over-prioritization bias noted below.

### 2. Adding valence to the score

I added a valence-closeness term (weight 1.0, target 0.9) on top of the recipe. All scores rose (new max ≈ 5.44), and the pop songs kept the top spots — but **Groove Machine** (funk, valence 0.85) entered the top 5, displacing Concrete Bloom:

```
1. Golden Hour     (pop, val 0.86)  5.44
...
5. Groove Machine  (funk, val 0.85) 2.42   <- new entry
```

**Takeaway:** valence rewards "positive-sounding" songs regardless of genre, so it pulls in cross-genre tracks that *feel* right. It's a good candidate for a future signal, but it inflates the maximum score, so weights would need rebalancing if it were made permanent.

### 3. Different user types

| Profile | Result | What it shows |
|---|---|---|
| lofi / chill / 0.4 | Top 3 all lofi+chill, scores ~4.4, smooth drop-off | Works well when the genre is well-represented in the catalog |
| jazz / relaxed / 0.35, likes acoustic | **Coffee Shop Stories** 4.97, then a cliff to 2.00 | Only *one* jazz song exists — the acoustic bonus pushes it near max, but the rest of the list is weak energy-only filler |
| metal / aggressive / 0.95 | **Ironclad** 4.46, then everything else ≈ 1.3–1.5 | Same sparse-genre problem: one true match, then unrelated high-energy songs |

**Takeaway:** the system only feels "smart" for genres with several catalog entries (pop, lofi). For thin genres (jazz, metal) it surfaces one strong match and then falls back to energy-only matches from unrelated genres — a direct symptom of the tiny-catalog limitation below.

---

## Limitations and Risks

This recommender is deliberately simple, and its scoring recipe builds in a few predictable biases:

- **Genre over-prioritization.** Because a genre match (+2.0) is worth more than any other single signal, the system tends to bunch recommendations inside the user's favorite genre. A song from a different genre that perfectly matches the user's mood and energy can still be ranked below a mediocre in-genre song — so great cross-genre matches get overlooked.
- **Mood is easily outweighed.** A mood match adds only +1.0, less than genre and less than a strong energy match (up to +1.5). Users who care most about *feel* rather than *category* may find the rankings don't reflect their real intent.
- **Only four signals count.** Danceability, valence, and tempo are in the data but never affect the score, so two songs that differ a lot on those traits can score identically. The recipe is blind to whatever those features capture.
- **Rigid categorical matching.** Genre and mood are all-or-nothing string matches. Near-neighbors like "pop" vs "indie pop," or "chill" vs "relaxed," earn zero points despite being musically close, so obvious good matches can be missed on a spelling technicality.
- **Tiny, fixed catalog.** With only ~21 songs and no popularity, freshness, or diversity signals, the system can repeatedly surface the same handful of tracks and offers little discovery.
- **No understanding of the music itself.** It scores metadata, not audio or lyrics — it has no idea what a song is actually about.

You will go deeper on this in your model card.

---

## Reflection

Read and complete `model_card.md`:

[**Model Card**](model_card.md)

Write 1 to 2 paragraphs here about what you learned:

- about how recommenders turn data into predictions
- about where bias or unfairness could show up in systems like this



