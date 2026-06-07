import os
import sys
from urllib.parse import quote_plus

import requests
import streamlit as st

sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from utils.recommender import load_data, get_recommendations


# --------------------------------------------------
# PAGE CONFIG
# --------------------------------------------------

st.set_page_config(
    page_title="CineRead",
    page_icon="CR",
    layout="wide"
)

OMDB_KEY = "3907f4df"


# --------------------------------------------------
# CUSTOM CSS
# --------------------------------------------------

st.markdown("""
<style>
.stApp {
    background: #0b0b0f;
    color: #f5f5f5;
}

.block-container {
    padding-top: 2rem;
    max-width: 1250px;
}

.brand {
    font-size: 36px;
    font-weight: 800;
    color: #ffffff;
}

.brand span {
    color: #e50914;
}

.main-title {
    text-align: center;
    color: #ffffff;
    font-size: 48px;
    font-weight: 800;
    margin-top: 3rem;
    margin-bottom: 0.6rem;
}

.sub-title {
    text-align: center;
    color: #b8b8b8;
    font-size: 17px;
    margin-bottom: 3rem;
}

.stButton > button {
    background: #ffffff !important;
    color: #111111 !important;
    border: 1px solid #ffffff !important;
    border-radius: 8px !important;
    font-weight: 700 !important;
    min-height: 44px;
}

.stButton > button:hover {
    background: #e50914 !important;
    color: #ffffff !important;
    border-color: #e50914 !important;
}

.stButton > button:focus,
.stButton > button:active {
    background: #b20710 !important;
    color: #ffffff !important;
    border-color: #b20710 !important;
    box-shadow: none !important;
}

div[data-baseweb="select"] > div {
    background: #f3f4f6 !important;
    color: #111827 !important;
    border-radius: 8px !important;
}

label {
    color: #d1d5db !important;
    font-weight: 600 !important;
}

.card-title {
    color: #ffffff;
    font-size: 21px;
    font-weight: 800;
    margin-top: 12px;
    line-height: 1.2;
}

.card-meta {
    color: #a3a3a3;
    font-size: 14px;
    margin-top: 4px;
}

.card-desc {
    color: #d4d4d4;
    font-size: 14px;
    line-height: 1.45;
    margin-top: 10px;
    min-height: 62px;
}

.rating {
    color: #facc15;
    font-weight: 800;
}

.match {
    color: #22c55e;
    font-weight: 800;
    text-align: right;
}

.poster-fallback {
    width: 100%;
    aspect-ratio: 2 / 3;
    background: linear-gradient(145deg, #262626, #101010);
    border: 1px solid #333333;
    border-radius: 8px;
    display: flex;
    align-items: center;
    justify-content: center;
    color: #9ca3af;
    font-weight: 700;
    text-align: center;
    padding: 16px;
}

hr {
    border-color: #242424 !important;
}
</style>
""", unsafe_allow_html=True)


# --------------------------------------------------
# IMAGE HELPERS
# --------------------------------------------------

@st.cache_data(show_spinner=False, ttl=60 * 60 * 24)
def fetch_image_bytes(url):
    if not url:
        return None
    try:
        response = requests.get(
            url,
            headers={"User-Agent": "Mozilla/5.0"},
            timeout=8
        )
        content_type = response.headers.get("content-type", "")
        if response.status_code == 200 and content_type.startswith("image"):
            return response.content
    except Exception:
        return None
    return None


@st.cache_data(show_spinner=False, ttl=60 * 60 * 24)
def get_movie_poster(title, year):
    # Method 1: OMDb
    try:
        url = (
            "https://www.omdbapi.com/"
            f"?t={quote_plus(str(title))}"
            f"&y={quote_plus(str(year))}"
            f"&apikey={OMDB_KEY}"
        )
        data = requests.get(url, headers={"User-Agent": "Mozilla/5.0"}, timeout=8).json()
        poster = data.get("Poster")
        if data.get("Response") == "True" and poster and poster != "N/A":
            return poster
    except Exception:
        pass

    # Method 2: Wikipedia (fallback)
    try:
        for query in [str(title) + " film", str(title)]:
            params = {
                "action": "query",
                "titles": query,
                "prop": "pageimages",
                "format": "json",
                "pithumbsize": 500
            }
            data = requests.get(
                "https://en.wikipedia.org/w/api.php",
                params=params,
                headers={"User-Agent": "CineRead/1.0"},
                timeout=8
            ).json()
            pages = data.get("query", {}).get("pages", {})
            for page in pages.values():
                thumb = page.get("thumbnail", {}).get("source")
                if thumb:
                    return thumb
    except Exception:
        pass

    return None


@st.cache_data(show_spinner=False, ttl=60 * 60 * 24)
def get_book_cover(title):
    try:
        google_url = (
            "https://www.googleapis.com/books/v1/volumes"
            f"?q=intitle:{quote_plus(str(title))}"
        )
        data = requests.get(google_url, headers={"User-Agent": "Mozilla/5.0"}, timeout=8).json()
        for item in data.get("items", []):
            image_links = item.get("volumeInfo", {}).get("imageLinks", {})
            cover = (
                image_links.get("extraLarge")
                or image_links.get("large")
                or image_links.get("medium")
                or image_links.get("thumbnail")
                or image_links.get("smallThumbnail")
            )
            if cover:
                return cover.replace("http://", "https://")
    except Exception:
        pass

    try:
        open_library_url = (
            "https://openlibrary.org/search.json"
            f"?title={quote_plus(str(title))}"
        )
        data = requests.get(open_library_url, headers={"User-Agent": "Mozilla/5.0"}, timeout=8).json()
        docs = data.get("docs", [])
        if docs and docs[0].get("cover_i"):
            cover_id = docs[0]["cover_i"]
            return f"https://covers.openlibrary.org/b/id/{cover_id}-L.jpg"
    except Exception:
        pass

    return None


def get_poster(row, content_type):
    if "poster_url" in row:
        poster_url = str(row["poster_url"]).strip()
        if poster_url.startswith("http"):
            return poster_url
    if content_type == "movie":
        return get_movie_poster(row["title"], row["year"])
    return get_book_cover(row["title"])


def show_poster(title, poster_url):
    image_bytes = fetch_image_bytes(poster_url)
    if image_bytes:
        st.image(image_bytes, use_container_width=True)
    else:
        st.markdown(
            f"<div class='poster-fallback'>No poster found<br>{title}</div>",
            unsafe_allow_html=True
        )


# --------------------------------------------------
# SESSION STATE
# --------------------------------------------------

if "page" not in st.session_state:
    st.session_state.page = "Movies"


# --------------------------------------------------
# NAVBAR
# --------------------------------------------------

nav_col1, nav_col2, nav_col3, nav_col4 = st.columns([6, 1, 1, 1])

with nav_col1:
    st.markdown("<div class='brand'>Cine<span>Read</span></div>", unsafe_allow_html=True)

with nav_col2:
    if st.button("Movies", use_container_width=True):
        st.session_state.page = "Movies"

with nav_col3:
    if st.button("Books", use_container_width=True):
        st.session_state.page = "Books"

with nav_col4:
    if st.button("About", use_container_width=True):
        st.session_state.page = "About"

st.divider()


# --------------------------------------------------
# ABOUT PAGE
# --------------------------------------------------

if st.session_state.page == "About":
    st.title("About CineRead")
    st.markdown("""
CineRead is a content-based recommendation engine built with Python, Streamlit, TF-IDF, and cosine similarity.

It recommends movies and books based on genre, mood, tags, and description similarity.

Movie posters are fetched from OMDb with Wikipedia as fallback. Book covers are fetched from Google Books first, then Open Library as a backup.
""")
    st.stop()


# --------------------------------------------------
# LOAD DATA
# --------------------------------------------------

df = load_data("data/movies_books.csv")
genres = sorted(df["genre"].dropna().unique())
moods = sorted(df["mood"].dropna().unique())


# --------------------------------------------------
# PAGE HEADER
# --------------------------------------------------

if st.session_state.page == "Movies":
    content_type = "movie"
    st.markdown("<div class='main-title'>What do you feel like watching?</div>", unsafe_allow_html=True)
else:
    content_type = "book"
    st.markdown("<div class='main-title'>What do you feel like reading?</div>", unsafe_allow_html=True)

st.markdown("<div class='sub-title'>Content-based recommendations using TF-IDF and cosine similarity</div>", unsafe_allow_html=True)


# --------------------------------------------------
# FILTERS
# --------------------------------------------------

col1, col2, col3 = st.columns(3)

with col1:
    genre = st.selectbox("Genre", ["(Any)"] + list(genres))

with col2:
    mood = st.selectbox("Mood", ["(Any)"] + list(moods))

with col3:
    top_n = st.selectbox("Show", [4, 8, 12, 16], index=1)

search = st.button("Find Recommendations", use_container_width=True)


# --------------------------------------------------
# SEARCH RESULTS
# --------------------------------------------------

if search:
    genre_query = "" if genre == "(Any)" else genre
    mood_query = "" if mood == "(Any)" else mood

    results = get_recommendations(
        genre=genre_query,
        mood=mood_query,
        content_type=content_type,
        top_n=top_n,
        data_path="data/movies_books.csv"
    )

    if results.empty:
        st.warning("No recommendations found.")
    else:
        st.success(f"{len(results)} recommendations found")
        result_rows = list(results.iterrows())

        for row_start in range(0, len(result_rows), 4):
            cols = st.columns(4)
            chunk = result_rows[row_start:row_start + 4]

            for idx, (_, row) in enumerate(chunk):
                with cols[idx]:
                    title = str(row["title"])
                    year = row["year"]
                    genre_val = row["genre"]
                    description = str(row["description"])[:150]
                    rating = float(row["rating"])
                    similarity = float(row["similarity_score"])

                    poster_url = get_poster(row, content_type)
                    show_poster(title, poster_url)

                    st.markdown(f"<div class='card-title'>{title}</div>", unsafe_allow_html=True)
                    st.markdown(f"<div class='card-meta'>{year} - {genre_val}</div>", unsafe_allow_html=True)
                    st.markdown(f"<div class='card-desc'>{description}</div>", unsafe_allow_html=True)

                    rating_col, match_col = st.columns(2)
                    with rating_col:
                        st.markdown(f"<div class='rating'>{rating}/10</div>", unsafe_allow_html=True)
                    with match_col:
                        st.markdown(f"<div class='match'>{int(similarity * 100)}% Match</div>", unsafe_allow_html=True)


# --------------------------------------------------
# FOOTER
# --------------------------------------------------

st.divider()
st.markdown(
    "<div style='text-align:center;color:#8a8a8a'>Built with Python, Streamlit, TF-IDF, and cosine similarity</div>",
    unsafe_allow_html=True
)
