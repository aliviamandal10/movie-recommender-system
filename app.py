import streamlit as st
import pickle
import requests

st.set_page_config(page_title="Netflix Recommender", layout="wide")

# ---------------- CSS ----------------
st.markdown("""
<style>
.stApp{
    background-color:#000000;
    color:white;
}

h1,h2,h3,p,label{
    color:white !important;
}

div[data-baseweb="select"] > div {
    background-color:#141414 !important;
    color:white !important;
}

.stButton>button{
    background-color:#E50914;
    color:white;
    border:none;
    border-radius:8px;
    height:45px;
    width:180px;
    font-size:18px;
}

.stButton>button:hover{
    background-color:#ff1f1f;
}

img{
    border-radius:10px;
}
</style>
""", unsafe_allow_html=True)

# ---------------- Load Data ----------------
movies = pickle.load(open("movies.pkl","rb"))
similarity = pickle.load(open("similarity.pkl","rb"))

API_KEY = "YOUR_API_KEY"

# ---------------- Poster Cache ----------------
@st.cache_data
def fetch_poster(movie_id):
    try:
        url = f"https://api.themoviedb.org/3/movie/{movie_id}?api_key={API_KEY}"
        data = requests.get(url).json()

        return "https://image.tmdb.org/t/p/w500" + data["poster_path"]
    except:
        return "https://via.placeholder.com/300x450?text=No+Image"

# ---------------- Recommend ----------------
def recommend(movie):
    index = movies[movies['title']==movie].index[0]
    distances = similarity[index]

    movies_list = sorted(list(enumerate(distances)),
                         reverse=True,
                         key=lambda x:x[1])

    names=[]
    posters=[]

    for i in movies_list[1:6]:
        movie_id = movies.iloc[i[0]].movie_id
        names.append(movies.iloc[i[0]].title)
        posters.append(fetch_poster(movie_id))

    return names,posters

# ---------------- UI ----------------
st.markdown("<h1 style='text-align:center;color:#E50914;'>NETFLIX MOVIE RECOMMENDER</h1>", unsafe_allow_html=True)

selected_movie = st.selectbox(
    "Choose a Movie",
    movies['title'].values
)

if st.button("Recommend"):
    names,posters = recommend(selected_movie)

    cols = st.columns(5)

    for i in range(5):
        with cols[i]:
            st.image(posters[i])
            st.caption(names[i])