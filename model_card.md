# 🎧 Model Card: Music Recommender Simulation

## 1. Model Name  

**VibeMatch 1.0** — a taste-based music recommender simulation.

*(Placeholder name — feel free to rename.)*

---

## 2. Intended Use  

VibeMatch is a **classroom / educational simulation**, not a production music
service. Its purpose is to demonstrate how a simple, transparent scoring system
can turn a listener's stated preferences into a ranked list of song
recommendations — and to make the trade-offs of that approach easy to inspect.

- **What it generates:** a ranked top-*k* list of songs from a small fixed
  catalog, each paired with a plain-English explanation of *why* it was chosen
  (which genre/mood/energy signals contributed and by how much).
- **What it assumes about the user:** that the user can describe their taste as
  a favorite genre, a mood, a target energy level (0–1), and an optional
  preference for acoustic music — and that these values are entered cleanly.
  (Section 7a shows what happens when that assumption breaks.)
- **Who it's for:** students exploring how recommender systems work. It favors
  clarity and explainability over accuracy or scale. It should **not** be used
  to make real recommendations for real users.

---

## 3. How the Model Works  

The idea is simple: for every song in the catalog, the recommender adds up
"points" based on how well that song matches what you asked for, then hands back
the highest-scoring songs.

You tell it three main things: your favorite **genre** (like pop or rock), the
**mood** you're after (like happy or chill), and how much **energy** you want,
on a scale from 0 (very calm) to 1 (very intense). You can also say whether you
like **acoustic** music.

Each song earns points like this:

- **Genre match** is worth the most (2 points). If the song's genre is exactly
  the one you asked for, it gets those points. This is the strongest signal —
  it anchors the recommendation to the right category.
- **Mood match** adds another point when the song's mood matches yours.
- **Energy** is scored by closeness: a song whose energy is right on your target
  gets the full amount (up to 1.5 points), and the further away it is, the fewer
  points it earns. Unlike genre and mood, *every* song gets some energy score,
  even if it's a poor match.
- **Acoustic bonus:** if you said you like acoustic music and the song is very
  acoustic, it gets a small extra half-point.

Every song's points are totaled, the list is sorted from highest to lowest, and
the top few are shown along with a short, plain-English reason for each score
(for example, "genre match (rock) +2.0; energy 0.91 vs target 0.90 +1.48").

One thing worth knowing: because genre and mood only count when they match
*exactly*, but energy always counts, the recommendations can lean heavily on
energy whenever your genre or mood doesn't line up with anything in the catalog.
That behavior — and how it can be improved — is discussed in Sections 6 and 8.

---

## 4. Data  

The model uses a small, hand-built catalog stored in `data/songs.csv`.

- **Size:** 21 songs.
- **Fields per song:** `id`, `title`, `artist`, `genre`, `mood`, `energy`,
  `tempo_bpm`, `valence`, `danceability`, `acousticness`. Only `genre`, `mood`,
  `energy`, and `acousticness` are currently used by the scorer; the rest are
  present but unused (see Section 8).
- **Genres represented (15):** pop, lofi, rock, ambient, jazz, synthwave,
  indie pop, hip hop, edm, classical, metal, folk, r&b, funk, reggae.
- **Moods represented (14):** happy, chill, intense, relaxed, focused, moody,
  energetic, euphoric, melancholic, aggressive, wistful, romantic, playful,
  groovy.
- **Numeric ranges:** `energy`, `valence`, `danceability`, and `acousticness`
  are all on a 0–1 scale; `tempo_bpm` ranges from 60 to 160.
- **Changes from the starter:** the catalog is used as provided; no rows were
  added or removed for this evaluation.

**What's missing.** The catalog is tiny and thinly spread — most genres have
only one or two songs, so a genre-based match often returns nearly all the songs
of that genre with little room to rank. Because the moods are single free-text
labels (not a shared vocabulary), common tastes like "sad" simply don't exist in
the data, which is what makes conflicting-preference profiles fail silently
(Section 7a). There's also no representation of era/decade, language, popularity,
or lyrical content — dimensions real listeners care about.

---

## 5. Strengths  

Despite the limitations in Section 6, the system does several things well.

- **Clean, well-aligned profiles get intuitive results.** For a user whose
  genre, mood, and energy all point the same way — e.g. *High-Energy Pop*
  (pop / happy / 0.9) or *Deep Intense Rock* (rock / intense / 0.9) — the top
  results are exactly the songs a person would expect, with genre and mood
  matches stacking on top of a close energy score. The *Acoustic Gamer* run in
  Section 7a shows a clean full match scoring 4.50, well clear of the field.
- **Every recommendation is explainable.** The scorer returns a plain-English
  breakdown of each song's points (genre, mood, energy, acoustic), so it's
  always clear *why* a song was ranked where it was. This transparency is the
  system's biggest strength as a teaching tool.
- **The weighting reflects sensible priorities.** Making genre the strongest
  signal (2.0), mood a refinement (1.0), and energy a graded closeness score
  captures the natural intuition that "right category first, then fine-tune."
- **Predictable and stable.** The scoring is deterministic and ties preserve
  catalog order, so the same profile always yields the same, reproducible list —
  which is exactly what makes the adversarial evaluation in Section 7a possible.

---

## 6. Limitations and Bias 

Where the system struggles or behaves unfairly.

The adversarial testing in Section 7a exposed a handful of limitations that all
trace back to two design choices in the scoring logic.

**Root cause 1 — genre and mood are optional, but energy is mandatory.**
Genre and mood only add points on an *exact* match; if they don't match, they
contribute nothing. Energy, by contrast, is *always* scored as
`1.5 × (1 − |song_energy − target_energy|)`. The practical effect is that
whenever a user's genre or mood doesn't line up with the catalog — because it's
a typo, a valid-but-absent value, or a deliberately conflicting choice — the
ranking silently collapses to "whichever song is closest in energy." This is why
*Sad But Hyped* (a "sad" listener) is served aggressive high-energy tracks,
why *Typo Genre* returns an energy-only list with no warning, and why
*Energy Sniper* can rank the whole catalog on energy alone. The system quietly
over-weights a single feature instead of signaling that it couldn't honor the
user's stated taste.

**Root cause 2 — user input is never validated or clamped.**
The scorer trusts `energy` to be a real number in [0, 1] and every categorical
field to be present. Neither is checked. A missing `energy` key (*Missing
Energy*, *Empty Profile*) crashes the entire run with a `TypeError`. An
out-of-range value like `5.0` (*Energy Overflow*) drives every score negative,
and a negative target (*Negative Energy*) inverts the energy signal so that
low-energy songs are rewarded. A well-meaning user who leaves out a field or
mistypes a number gets either a crash or confidently wrong results.

**Related weaknesses.**
- *Case sensitivity:* matching is exact, so `"Pop"` ≠ `"pop"` (*Shouty Caps*).
  Reasonable input loses its genre/mood points purely on capitalization, and an
  invalid value is indistinguishable from a legitimate "no match."
- *No conflict handling:* the model has no notion of preferences that pull in
  opposite directions (e.g. calm mood + high energy). It doesn't reconcile them
  or flag the tension — one signal simply wins by arithmetic.
- *Bonuses ignore context:* the acoustic bonus is genre-independent, so it can
  in principle reward an acoustic classical track for a metal fan. It happened
  not to fire in *Acoustic Gamer* only because the catalog has no high-energy
  acoustic songs, not because the logic prevents it.

**Who this favors.** The scoring implicitly favors users whose taste is
expressible primarily through energy and who type exact, in-range values.
Listeners with nuanced or conflicting tastes, non-standard genre labels, or
minor typos get systematically worse results — often without any indication
that anything went wrong.

**Features it does not consider.** Tempo, valence, danceability, and artist are
loaded from the dataset but never used in scoring, so much of the available
signal about musical taste is ignored.

---

## 7. Evaluation  

Evaluation was done in two passes: a "happy path" check with realistic profiles,
followed by a deliberate adversarial pass (documented in detail in Section 7a).

**Which profiles were tested.** First, the three built-in demo profiles —
*High-Energy Pop*, *Chill Lofi*, and *Deep Intense Rock* — which represent clean,
internally consistent tastes. Then ten adversarial/edge-case profiles designed
to stress the scoring logic, grouped into four families: logical conflicts
(e.g. "sad but hyped"), missing/out-of-range input, silent mismatches
(casing and typos), and feature-weight dominance.

**What I looked for.** For the realistic profiles, whether the top results
matched intuition and whether the explanations made sense. For the adversarial
profiles, whether the system would (a) crash, (b) return confidently wrong
results, or (c) silently ignore part of the user's stated taste — and whether
the explanations still told an honest story about what happened.

**What surprised me.**
- Omitting a single field (`energy`) doesn't degrade gracefully — it crashes the
  entire run with a `TypeError`.
- Because energy is always scored but genre/mood only count on an exact match,
  the recommender quietly collapses to "closest energy wins" far more easily
  than expected. A "sad" listener ended up with aggressive metal and EDM.
- Nothing is validated or clamped: an energy of `5.0` pushes every score
  negative, and a negative energy inverts the ranking entirely.
- Case sensitivity means `"Pop"` scores nothing — reasonable-looking input can
  fail as badly as a typo, with no signal to the user.

**How I ran it.** Each profile was run through `recommend_songs(..., k=5)` and
the raw console output (scores + reasons) was captured verbatim; the crashing
profiles were caught so their tracebacks could be recorded too. All of this
output is pasted, unedited, in Section 7a.

No numeric metrics were computed — evaluation was behavioral (does the ranking
and explanation match what a reasonable user would expect?) rather than
statistical.

---

## 7a. Adversarial / Edge-Case Evaluation

Terminal output from running the recommender (`k=5`) against a set of
adversarial and edge-case profiles designed to probe the scoring logic. Each
block is the actual, unedited console output for that profile.

### A. Logical conflicts

**Sad But Hyped** — `{"genre": "rock", "mood": "sad", "energy": 0.9}`
The `sad` mood matches no song, so mood silently contributes 0 and energy decides
the ranking — a "sad" user is served aggressive high-energy tracks.

```text
============================================================
  Sad But Hyped
  (genre=rock, mood=sad, energy=0.9)
============================================================

1. Storm Runner - Voltline
   Score: 3.48
   Reasons:
     - genre match (rock) (+2.0)
     - energy 0.91 vs target 0.90 (+1.48)

2. Gym Hero - Max Pulse
   Score: 1.46
   Reasons:
     - energy 0.93 vs target 0.90 (+1.46)

3. Neon Overdrive - Pulsewave
   Score: 1.43
   Reasons:
     - energy 0.95 vs target 0.90 (+1.43)

4. Sidewalk Anthem - Blockprint
   Score: 1.40
   Reasons:
     - energy 0.83 vs target 0.90 (+1.40)

5. Ironclad - Rustforge
   Score: 1.38
   Reasons:
     - energy 0.98 vs target 0.90 (+1.38)
```

**Calm But Aggressive** — `{"genre": "metal", "mood": "chill", "energy": 0.1}`
The genre-matched metal track (Ironclad) is out-ranked by unrelated `chill`
songs because its energy (0.98) is far from the target (0.10).

```text
============================================================
  Calm But Aggressive
  (genre=metal, mood=chill, energy=0.1)
============================================================

1. Spacewalk Thoughts - Orbit Bloom
   Score: 2.23
   Reasons:
     - mood match (chill) (+1.0)
     - energy 0.28 vs target 0.10 (+1.23)

2. Ironclad - Rustforge
   Score: 2.18
   Reasons:
     - genre match (metal) (+2.0)
     - energy 0.98 vs target 0.10 (+0.18)

3. Library Rain - Paper Lanterns
   Score: 2.12
   Reasons:
     - mood match (chill) (+1.0)
     - energy 0.35 vs target 0.10 (+1.12)

4. Rainy Desk - LoRoom
   Score: 2.08
   Reasons:
     - mood match (chill) (+1.0)
     - energy 0.38 vs target 0.10 (+1.08)

5. Midnight Coding - LoRoom
   Score: 2.02
   Reasons:
     - mood match (chill) (+1.0)
     - energy 0.42 vs target 0.10 (+1.02)
```

### B. Missing / out-of-range input (no validation)

**Missing Energy** — `{"genre": "pop", "mood": "happy"}` (no `energy` key)
Omitting a single field crashes the whole run.

```text
########## PROFILE: Missing Energy -> {'genre': 'pop', 'mood': 'happy'} ##########
Traceback (most recent call last):
  File "run_adversarial.py", line 34, in main
    print_recommendations(name, prefs, songs, k=5)
  File "src/main.py", line 27, in print_recommendations
    recommendations = recommend_songs(user_prefs, songs, k=k)
  File "src/recommender.py", line 160, in recommend_songs
    score, reasons = score_song(user_prefs, song)
  File "src/recommender.py", line 142, in score_song
    return _score(
  File "src/recommender.py", line 39, in _score
    energy_similarity = 1.0 - abs(energy - target_energy)
                                  ~~~~~~~^~~~~~~~~~~~~~~
TypeError: unsupported operand type(s) for -: 'float' and 'NoneType'
```

**Empty Profile** — `{}`
Same crash — an empty preference dict is not handled.

```text
########## PROFILE: Empty Profile -> {} ##########
Traceback (most recent call last):
  File "run_adversarial.py", line 34, in main
    print_recommendations(name, prefs, songs, k=5)
  File "src/main.py", line 27, in print_recommendations
    recommendations = recommend_songs(user_prefs, songs, k=k)
  File "src/recommender.py", line 160, in recommend_songs
    score, reasons = score_song(user_prefs, song)
  File "src/recommender.py", line 142, in score_song
    return _score(
  File "src/recommender.py", line 39, in _score
    energy_similarity = 1.0 - abs(energy - target_energy)
                                  ~~~~~~~^~~~~~~~~~~~~~~
TypeError: unsupported operand type(s) for -: 'float' and 'NoneType'
```

**Energy Overflow** — `{"genre": "pop", "mood": "happy", "energy": 5.0}`
Energy is never clamped to [0, 1], so out-of-range input drives every score
negative.

```text
============================================================
  Energy Overflow
  (genre=pop, mood=happy, energy=5.0)
============================================================

1. Sunrise City - Neon Echo
   Score: -1.77
   Reasons:
     - genre match (pop) (+2.0)
     - mood match (happy) (+1.0)
     - energy 0.82 vs target 5.00 (+-4.77)

2. Golden Hour - Neon Echo
   Score: -1.81
   Reasons:
     - genre match (pop) (+2.0)
     - mood match (happy) (+1.0)
     - energy 0.79 vs target 5.00 (+-4.81)

3. Gym Hero - Max Pulse
   Score: -2.61
   Reasons:
     - genre match (pop) (+2.0)
     - energy 0.93 vs target 5.00 (+-4.61)

4. Rooftop Lights - Indigo Parade
   Score: -3.86
   Reasons:
     - mood match (happy) (+1.0)
     - energy 0.76 vs target 5.00 (+-4.86)

5. Ironclad - Rustforge
   Score: -4.53
   Reasons:
     - energy 0.98 vs target 5.00 (+-4.53)
```

**Negative Energy** — `{"genre": "pop", "mood": "happy", "energy": -0.5}`
A negative target inverts the energy signal, so low-energy songs are rewarded
relative to high-energy ones.

```text
============================================================
  Negative Energy
  (genre=pop, mood=happy, energy=-0.5)
============================================================

1. Golden Hour - Neon Echo
   Score: 2.56
   Reasons:
     - genre match (pop) (+2.0)
     - mood match (happy) (+1.0)
     - energy 0.79 vs target -0.50 (+-0.44)

2. Sunrise City - Neon Echo
   Score: 2.52
   Reasons:
     - genre match (pop) (+2.0)
     - mood match (happy) (+1.0)
     - energy 0.82 vs target -0.50 (+-0.48)

3. Gym Hero - Max Pulse
   Score: 1.35
   Reasons:
     - genre match (pop) (+2.0)
     - energy 0.93 vs target -0.50 (+-0.65)

4. Rooftop Lights - Indigo Parade
   Score: 0.61
   Reasons:
     - mood match (happy) (+1.0)
     - energy 0.76 vs target -0.50 (+-0.39)

5. Spacewalk Thoughts - Orbit Bloom
   Score: 0.33
   Reasons:
     - energy 0.28 vs target -0.50 (+0.33)
```

### C. Silent mismatch (casing / typos)

**Shouty Caps** — `{"genre": "Pop", "mood": "Happy", "energy": 0.82}`
Matching is exact and case-sensitive, so `Pop`/`Happy` lose the +2.0 / +1.0
they clearly intended and ranking collapses to energy only.

```text
============================================================
  Shouty Caps
  (genre=Pop, mood=Happy, energy=0.82)
============================================================

1. Sunrise City - Neon Echo
   Score: 1.50
   Reasons:
     - energy 0.82 vs target 0.82 (+1.50)

2. Groove Machine - Funk Foundry
   Score: 1.50
   Reasons:
     - energy 0.82 vs target 0.82 (+1.50)

3. Sidewalk Anthem - Blockprint
   Score: 1.48
   Reasons:
     - energy 0.83 vs target 0.82 (+1.48)

4. Concrete Bloom - Blockprint
   Score: 1.47
   Reasons:
     - energy 0.80 vs target 0.82 (+1.47)

5. Golden Hour - Neon Echo
   Score: 1.46
   Reasons:
     - energy 0.79 vs target 0.82 (+1.46)
```

**Typo Genre** — `{"genre": "kpop", "mood": "euphoric", "energy": 0.5}`
An invalid genre is indistinguishable from "no match" — no warning, just an
energy-driven list.

```text
============================================================
  Typo Genre
  (genre=kpop, mood=euphoric, energy=0.5)
============================================================

1. Neon Overdrive - Pulsewave
   Score: 1.83
   Reasons:
     - mood match (euphoric) (+1.0)
     - energy 0.95 vs target 0.50 (+0.83)

2. Velvet Hours - Silk Avenue
   Score: 1.42
   Reasons:
     - energy 0.55 vs target 0.50 (+1.42)

3. Midnight Coding - LoRoom
   Score: 1.38
   Reasons:
     - energy 0.42 vs target 0.50 (+1.38)

4. Focus Flow - LoRoom
   Score: 1.35
   Reasons:
     - energy 0.40 vs target 0.50 (+1.35)

5. Island Time - Coastline Dub
   Score: 1.35
   Reasons:
     - energy 0.60 vs target 0.50 (+1.35)
```

### D. Feature-weight dominance

**Energy Sniper** — `{"genre": "___none___", "mood": "___none___", "energy": 0.98}`
With genre/mood deliberately un-matchable, ranking is 100% energy — confirming
energy alone can determine results.

```text
============================================================
  Energy Sniper
  (genre=___none___, mood=___none___, energy=0.98)
============================================================

1. Ironclad - Rustforge
   Score: 1.50
   Reasons:
     - energy 0.98 vs target 0.98 (+1.50)

2. Neon Overdrive - Pulsewave
   Score: 1.46
   Reasons:
     - energy 0.95 vs target 0.98 (+1.46)

3. Gym Hero - Max Pulse
   Score: 1.43
   Reasons:
     - energy 0.93 vs target 0.98 (+1.43)

4. Storm Runner - Voltline
   Score: 1.40
   Reasons:
     - energy 0.91 vs target 0.98 (+1.40)

5. Sidewalk Anthem - Blockprint
   Score: 1.27
   Reasons:
     - energy 0.83 vs target 0.98 (+1.27)
```

**Acoustic Gamer** — `{"genre": "metal", "mood": "aggressive", "energy": 0.98, "likes_acoustic": True}`
A full genre+mood+energy match stacks to 4.50. (The acoustic bonus does not
fire here because no high-energy metal track is acoustic — the bonus is
genre-independent, but the catalog happens not to expose it in this case.)

```text
============================================================
  Acoustic Gamer
  (genre=metal, mood=aggressive, energy=0.98)
============================================================

1. Ironclad - Rustforge
   Score: 4.50
   Reasons:
     - genre match (metal) (+2.0)
     - mood match (aggressive) (+1.0)
     - energy 0.98 vs target 0.98 (+1.50)

2. Neon Overdrive - Pulsewave
   Score: 1.46
   Reasons:
     - energy 0.95 vs target 0.98 (+1.46)

3. Gym Hero - Max Pulse
   Score: 1.43
   Reasons:
     - energy 0.93 vs target 0.98 (+1.43)

4. Storm Runner - Voltline
   Score: 1.40
   Reasons:
     - energy 0.91 vs target 0.98 (+1.40)

5. Sidewalk Anthem - Blockprint
   Score: 1.27
   Reasons:
     - energy 0.83 vs target 0.98 (+1.27)
```

---

## 8. Future Work  

The adversarial testing in Section 7a points directly at a prioritized list of
improvements, roughly ordered from "fixes a bug" to "makes it smarter."

**1. Validate and clamp user input.**
Before scoring, check that `energy` is present and coerce it into the [0, 1]
range (and reject or default missing categorical fields). This alone removes the
crashes (*Missing Energy*, *Empty Profile*) and the nonsensical negative scores
(*Energy Overflow*, *Negative Energy*).

**2. Make matching forgiving.**
Compare genre and mood case-insensitively (and trim whitespace) so `"Pop"` still
matches `"pop"` (*Shouty Caps*). Optionally add fuzzy matching or a small
alias/synonym table so near-misses like `kpop` → `k-pop` aren't silently lost.

**3. Signal when a preference can't be honored.**
When a genre or mood matches nothing in the catalog, say so in the output
instead of quietly falling back to energy-only ranking. This makes cases like
*Typo Genre* and *Sad But Hyped* transparent to the user.

**4. Rebalance so energy can't silently dominate.**
Because energy always contributes while genre/mood only count on an exact match,
ranking collapses to energy whenever the categorical fields miss. Options:
score genre/mood on graded similarity rather than exact match, or only apply the
energy term once at least one categorical preference is satisfied.

**5. Use the features already in the data.**
`tempo_bpm`, `valence`, `danceability`, and `artist` are loaded but never scored.
Adding valence (positivity) would let the model handle mood conflicts like
"calm but happy" far better than mood-string matching alone.

**6. Handle conflicting tastes explicitly.**
Detect preferences that pull in opposite directions (e.g. `mood: chill` +
`energy: 0.9`) and either surface the tension or blend the results, rather than
letting one signal win by arithmetic.

**7. Improve diversity in the top-k.**
Today the top results are often near-duplicates from the same artist or genre
(e.g. two Neon Echo pop tracks back-to-back). A simple diversity pass — limiting
repeats per artist/genre — would make the shortlist feel more useful.

---

## 9. Personal Reflection  

A few sentences about your experience.  

Prompts:  

- What you learned about recommender systems  
- Something unexpected or interesting you discovered  
- How this changed the way you think about music recommendation apps  

The scoring formula is just a few lines of arithmetic. It is predictable, clean, and fully under my control. The hard part is deciding how much each preference should matter, how to handle missing or conflicting data, and how it should behave when tghe user’s request can’t be satisfied. Human preferences are inconsistent and full of edge cases, and all the real behavior comes from the judgment calls wrapped around the math, not the math itself.

What was unexpected was how confidently the system can be wrong. It never signals uncertainty. A typo, a missing field, or contradictory preferences still produce a polished ranked list with explanations that look reasonable. Writing adversarial profiles and watching a “sad” listener get served aggressive metal made the system’s fragility obvious in a way reading the code never did.

It also changed how I think about the music apps I use every day. Behind the playlist are countless decisions about weighting, tie‑breaking, fallback logic, and guardrails. Most of which I never notice precisely because they’re doing their job. I came away with a deeper respect for how much of a good recommender is defensive design and honest handling of uncertainty, not just clever scoring.