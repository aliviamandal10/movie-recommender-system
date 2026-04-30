import streamlit as st
import pickle
import requests
from sklearn.feature_extraction.text import CountVectorizer
from sklearn.metrics.pairwise import cosine_similarity

# PAGE CONFIG 
st.set_page_config(
    page_title="Netflix Movie Recommender",
    page_icon="🎬",
    layout="wide"
)

#  LOAD DATA 
movies = pickle.load(open("movies.pkl", "rb"))

#  CREATE SIMILARITY (NO similarity.pkl needed) 
cv = CountVectorizer(max_features=5000, stop_words="english")
vectors = cv.fit_transform(movies["tags"].fillna("")).toarray()
similarity = cosine_similarity(vectors)

#  API KEY 
API_KEY = "09bf6d4239d042774f096e93e4c680f3"

# FETCH POSTER 
@st.cache_data(show_spinner=False)
def fetch_poster(movie_id):
    try:
        url = f"https://api.themoviedb.org/3/movie/{movie_id}?api_key={API_KEY}"

        headers = {
            "User-Agent": "Mozilla/5.0"
        }

        response = requests.get(url, headers=headers, timeout=10)
        data = response.json()

        if "poster_path" in data and data["poster_path"]:
            return "https://image.tmdb.org/t/p/w500" + data["poster_path"]

        return "https://via.placeholder.com/500x750?text=No+Poster"

    except:
        return "https://via.placeholder.com/500x750?text=Error"

#  RECOMMEND FUNCTION 
def recommend(movie):
    movie_index = movies[movies['title'] == movie].index[0]
    distances = similarity[movie_index]

    movie_list = sorted(
        list(enumerate(distances)),
        reverse=True,
        key=lambda x: x[1]
    )[1:6]

    recommended_movies = []
    recommended_posters = []

    for i in movie_list:
        movie_id = movies.iloc[i[0]].movie_id
        recommended_movies.append(movies.iloc[i[0]].title)
        recommended_posters.append(fetch_poster(movie_id))

    return recommended_movies, recommended_posters

#  CSS 
st.markdown("""
<style>
.stApp{
    background-color:#000000;
    color:white;
}

h1,h2,h3,p,label{
    color:white !important;
}

div[data-baseweb="select"] > div{
    background-color:#111111 !important;
    color:white !important;
    border-radius:10px;
}

.stButton>button{
    background-color:red;
    color:white;
    border:none;
    border-radius:8px;
    padding:10px 25px;
    font-weight:bold;
}

.stButton>button:hover{
    background-color:#ff3333;
}

img{
    border-radius:12px;
}
</style>
""", unsafe_allow_html=True)

#  HEADer
st.markdown("""
<h1 style='text-align:center;'>🎬 NETFLIX MOVIE RECOMMENDER</h1>
<p style='text-align:center; font-size:18px;'>
AI Powered Personalized Movie Recommendation System
</p>
<hr>
""", unsafe_allow_html=True)

#  SELECT MOVIE 
selected_movie = st.selectbox(
    "Choose a Movie",
    movies['title'].values
)

#  BUTTON 
if st.button("Recommend"):

    with st.spinner("Finding Best Movies For You..."):

        names, posters = recommend(selected_movie)

        st.subheader("Top Recommendations")

        cols = st.columns(5)

        for i in range(5):
            with cols[i]:
                st.image(posters[i])
                st.caption(names[i])
