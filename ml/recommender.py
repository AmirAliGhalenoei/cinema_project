import pandas as pd
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity


# "Thomas Kail, Alex Rudzinski"

# Data Load 
data_row = pd.read_csv("dataset/amazon_prime_titles.csv")
df = data_row.copy()
print(f"Informatiion Data : {data_row.shape}")

# Data Cleaning
df.drop(columns=["date_added", "country", "show_id"], inplace=True)
df.dropna(subset=["director", "cast", "rating"], inplace=True)
df.reset_index(drop=True, inplace=True)

# Recommender
movies = df[["title", "description"]]
tfi = TfidfVectorizer(stop_words="english")
mx = tfi.fit_transform(movies["description"])
sim = cosine_similarity(mx, mx)

def recommender_movie(movie_name):
    movie = movies[movies["title"] == movie_name].index[0]
    scores = list(enumerate(sim[movie]))
    scores = sorted(scores, key=lambda x:x[1], reverse=True)[1:11]

    for i in scores:
        print(f"Movie {movies.iloc[i[0]]["title"]}")

recommender_movie("Yatra (Telugu)")
# print(movies.head(50))