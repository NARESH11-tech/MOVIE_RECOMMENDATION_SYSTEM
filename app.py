import pickle
import streamlit as st
import requests

# -------------------------------
# Fetch Poster (SAFE VERSION)
# -------------------------------
def fetch_poster(movie_id):
    try:
        url = f"https://api.themoviedb.org/3/movie/{movie_id}?api_key=YOUR_API_KEY&language=en-US"
        data = requests.get(url, timeout=5).json()

        poster_path = data.get('poster_path')

        if poster_path:
            return "https://image.tmdb.org/t/p/w500/" + poster_path
        else:
            return "https://via.placeholder.com/500x750?text=No+Image"

    except:
        return "https://via.placeholder.com/500x750?text=Error"


# -------------------------------
# Recommendation Function
# -------------------------------
def recommend(movie):
    if movie not in movie_index:
        return [], [], []

    index = movie_index[movie]
    distances = list(enumerate(similarity[index]))

    results = []

    for i in distances:
        idx = i[0]

        sim_score = i[1]
        rating = movies.iloc[idx]['vote_average']
        popularity = movies.iloc[idx]['popularity']
        recency = movies.iloc[idx]['year']

        # 🔥 Weighted Score
        final_score = (
            0.6 * sim_score +
            0.2 * rating +
            0.1 * popularity +
            0.1 * recency
        )

        results.append((idx, final_score))

    results = sorted(results, reverse=True, key=lambda x: x[1])

    recommended_movie_names = []
    recommended_movie_posters = []
    recommended_movie_ratings = []

    for i in results[1:6]:
        idx = i[0]
        movie_id = movies.iloc[idx].movie_id

        recommended_movie_posters.append(fetch_poster(movie_id))
        recommended_movie_names.append(movies.iloc[idx].title)
        recommended_movie_ratings.append(round(movies.iloc[idx]['vote_average'], 2))

    return recommended_movie_names, recommended_movie_posters, recommended_movie_ratings


# -------------------------------
# Streamlit UI
# -------------------------------
st.set_page_config(page_title="Movie Recommender", layout="wide")

st.title("🎬 Movie Recommender System")

# Load data
movies = pickle.load(open('MOVIE_RECOMMENDATION/model/movies.pkl', 'rb'))
similarity = pickle.load(open('MOVIE_RECOMMENDATION/model/similarity.pkl', 'rb'))
movie_index = pickle.load(open('MOVIE_RECOMMENDATION/model/movie_index.pkl', 'rb'))

# Movie selection
movie_list = movies['title'].values
selected_movie = st.selectbox(
    "Type or select a movie",
    movie_list
)

# Recommendation button
if st.button('Show Recommendation'):
    names, posters, ratings = recommend(selected_movie)

    col1, col2, col3, col4, col5 = st.columns(5)
    cols = [col1, col2, col3, col4, col5]

    for i in range(5):
        with cols[i]:
            st.text(names[i])

            # ✅ Safe image display
            if posters[i]:
                st.image(posters[i])
            else:
                st.text("No Image Available")

            st.caption(f"⭐ Rating: {ratings[i]}")