import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity


def build_features(df):
    df = df.copy()
    df["tags"] = df["tags"].fillna("")
    df["genre"] = df["genre"].fillna("")
    df["mood"] = df["mood"].fillna("")
    df["features"] = df["tags"] + " " + df["genre"] + " " + df["mood"] + " " + df["mood"]
    return df


def load_data(filepath="data/movies_books.csv"):
    df = pd.read_csv(filepath)
    df = build_features(df)
    return df


def get_recommendations(genre="", mood="", content_type=None, top_n=8, data_path="data/movies_books.csv"):
    df = load_data(data_path)

    if content_type and content_type != "both":
        filtered_df = df[df["type"] == content_type.lower()].copy()
    else:
        filtered_df = df.copy()

    if len(filtered_df) < 5:
        filtered_df = df.copy()

    vectorizer = TfidfVectorizer(stop_words="english", ngram_range=(1, 2))
    tfidf_matrix = vectorizer.fit_transform(filtered_df["features"])

    user_query = (genre + " " + mood + " " + mood).strip()
    if not user_query:
        user_query = "popular"

    query_vector = vectorizer.transform([user_query])
    similarity_scores = cosine_similarity(query_vector, tfidf_matrix).flatten()
    top_indices = similarity_scores.argsort()[::-1][:top_n]

    results = filtered_df.iloc[top_indices].copy()
    results["similarity_score"] = similarity_scores[top_indices]
    results = results[results["similarity_score"] > 0]
    results = results.sort_values("similarity_score", ascending=False)

    return results[["title", "type", "genre", "mood", "description", "rating", "year", "tags", "similarity_score"]]
