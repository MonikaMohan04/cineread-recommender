# 🎬📚 Movie & Book Recommendation Engine

A content-based recommendation system built with Python, Pandas, scikit-learn, and Streamlit.  
Pick a **genre** and **mood** → get intelligent recommendations powered by TF-IDF & Cosine Similarity.

---

## 🖥️ Demo

> Run locally with `streamlit run app.py`  
> You'll see a dark-themed web app where you pick filters and get instant recommendations.

---

## 🚀 Features

- 🎯 **Content-Based Filtering** — no user history needed
- 🎬 85+ Movies & Books including Indian titles (3 Idiots, Dangal, Wings of Fire...)
- 😌 12 mood options — emotional, thrilling, mind-bending, feel-good, and more
- 🔍 Filter by genre, mood, type (movie/book), and number of results
- 📊 Similarity score shown on every result card
- 🧠 Built-in explanation of how the algorithm works

---

## 🧠 How the Algorithm Works

### Step 1 — Feature Engineering
Each item's `tags`, `genre`, and `mood` are combined into one text string:

```
"dreams reality heist psychological complex sci-fi thriller mind-bending"
```

### Step 2 — TF-IDF Vectorization
**TF-IDF** (Term Frequency–Inverse Document Frequency) converts that text into a numerical vector.

- **TF** (Term Frequency): how often a word appears in *this* item
- **IDF** (Inverse Document Frequency): how rare the word is *across all items*
- Words that are unique to an item get higher scores — making each item's vector distinctive

```
"mind-bending" in Inception → high score (rare, distinctive)
"the" or "a"               → near zero (common everywhere)
```

### Step 3 — Cosine Similarity
Your query (e.g., genre=`sci-fi`, mood=`mind-bending`) is also vectorized.  
Cosine Similarity measures the **angle** between your query vector and every item's vector:

```
cos(θ) = (A · B) / (|A| × |B|)

Score → 1.0  = perfect match  (angle = 0°)
Score → 0.0  = no match       (angle = 90°)
```

Unlike Euclidean distance, cosine similarity is **length-invariant** — a short description and a long one can still score the same if they share the same key ideas.

### Step 4 — Ranking
Items are sorted by similarity score (highest → lowest).  
Top N results are returned to the user.

### Visual Summary

```
User Input:  genre="sci-fi"  mood="mind-bending"
                        ↓
            Query Vector: [0.0, 0.9, 0.4, 0.0, 0.7, ...]
                        ↓
     Compare against all 85 item vectors using cosine similarity
                        ↓
     Inception    → 0.94  ✅
     The Matrix   → 0.89  ✅
     Interstellar → 0.82  ✅
     Titanic      → 0.12  ❌
                        ↓
            Return top N sorted results
```

---

## 📁 Project Structure

```
recommender-engine/
│
├── data/
│   └── movies_books.csv        ← dataset (85 movies & books)
│
├── utils/
│   ├── __init__.py
│   └── recommender.py          ← ML logic (TF-IDF + cosine similarity)
│
├── app.py                      ← Streamlit web app
├── requirements.txt            ← all dependencies
└── README.md                   ← you're reading this
```

---

## ⚙️ How to Run Locally

### 1. Clone the repo
```bash
git clone https://github.com/YOUR_USERNAME/recommender-engine.git
cd recommender-engine
```

### 2. Create a virtual environment
```bash
python -m venv venv

# Windows
venv\Scripts\activate

# Mac/Linux
source venv/bin/activate
```

### 3. Install dependencies
```bash
pip install -r requirements.txt
```

### 4. Run the app
```bash
streamlit run app.py
```

The app opens at `http://localhost:8501` in your browser.

---

## 🗂️ Dataset

`data/movies_books.csv` — 85 items with these columns:

| Column | Example | Description |
|---|---|---|
| `title` | Inception | Name of the movie/book |
| `type` | movie / book | Content type |
| `genre` | sci-fi thriller | Genre tags |
| `mood` | mind-bending | Emotional tone |
| `tags` | dreams reality heist | Keywords for ML |
| `description` | A thief who steals... | Short summary |
| `rating` | 8.8 | Score out of 10 |
| `year` | 2010 | Release year |

---

## 🛠️ Tech Stack

| Tool | Purpose |
|---|---|
| Python 3.10+ | Core language |
| Pandas | Data loading & manipulation |
| scikit-learn | TF-IDF Vectorizer + Cosine Similarity |
| NumPy | Numerical operations |
| Streamlit | Web app UI |

---

## 💡 What I Learned

- How **content-based filtering** works vs collaborative filtering
- How **TF-IDF** converts text into meaningful numerical features
- Why **cosine similarity** is better than Euclidean distance for text
- How to structure a real ML project with clean separation of concerns
- How to build and deploy a data science app with Streamlit

---

## 🔮 Possible Improvements

- Add a "More like this" button per result
- Integrate a real movie database API (TMDB)
- Add collaborative filtering for user-history-based recommendations
- Deploy to Streamlit Cloud (free hosting)
- Add poster images via API

---

