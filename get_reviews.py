from google_play_scraper import reviews, Sort
import pandas as pd
from datetime import datetime, timedelta

result, _ = reviews(
    "com.nextbillion.groww",  # Groww's Play Store package ID
    lang="en",
    country="in",
    sort=Sort.NEWEST,
    count=20000,
)

df = pd.DataFrame(result)
df = df[df["at"] >= datetime.now() - timedelta(weeks=12)]
df = df[["at", "score", "content", "thumbsUpCount"]]
df.columns = ["date", "rating", "review_text", "helpful_count"]

# drop very short reviews like "good app"
df = df[df["review_text"].str.split().str.len() >= 5]

df.to_csv("groww_reviews.csv", index=False)
print(f"Saved {len(df)} reviews")