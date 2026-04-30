import streamlit as st
import pickle
import requests

st.set_page_config(page_title="Netflix Movie Recommender", layout="wide")

movies = pickle.load(open("movies.pkl", "rb"))
similarity = pickle.load(open("similarity_tiny.pkl", "rb")).astype("float32") / 100

API_KEY = "09bf6d4239d042774f096e93e4c680f3"

def fetch_poster(movie_id):
    try:
        url = f"https://api.themoviedb.org/3/movie/{movie_id}?api_key={API_KEY}"
        data = requests.get(url, timeout=10).json()
        if data.get("poster_path"):
            return "https://image.tmdb.org/t/p/w500" + data["poster_path"]
    except:
        pass
    return "https://via.placeholder.com/500x750?text=No+Poster"

def recommend(movie):
    idx = movies[movies["title"] == movie].index[0]
    distances = similarity[idx]
    movie_list = sorted(list(enumerate(distances)), reverse=True, key=lambda x: x[1])[1:6]

    names = []
    posters = []

    for i in movie_list:
        movie_id = movies.iloc[i[0]].movie_id
        names.append(movies.iloc[i[0]].title)
        posters.append(fetch_poster(movie_id))

    return names, posters

st.title("🎬 Netflix Movie Recommender")

selected_movie = st.selectbox("Choose a Movie", movies["title"].values)

if st.button("Recommend"):
    names, posters = recommend(selected_movie)

    cols = st.columns(5)
    for i in range(5):
        with cols[i]:
            st.image(posters[i])
            st.caption(names[i])

