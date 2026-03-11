import pandas as pd
import pickle
from tensorflow.keras.preprocessing.text import Tokenizer
from sklearn.feature_extraction.text import TfidfVectorizer
import re

def clean(text):
    if not isinstance(text, str):
        return ""
    text = text.lower()
    text = re.sub(r'[^a-zA-Z\u0900-\u097F\u0C00-\u0C7F\s]', '', text)
    return text

base = r"D:\major project\A Robust Approach for Effective Spam Detection Using Supervised Learning Techniques\App\model"

dfs = []
for f in ['english_spam_sms.csv', 'hindi_spam_sms.csv', 'telugu_spam_sms.csv']:
    df = pd.read_csv(f"{base}\{f}")
    dfs.append(df)

all_texts = pd.concat(dfs)['v2'].apply(clean).tolist()

tokenizer = Tokenizer(num_words=31964)
tokenizer.fit_on_texts(all_texts)
with open('models/tokenizer.pkl', 'wb') as f:
    pickle.dump(tokenizer, f)

tfidf = TfidfVectorizer(max_features=5000)
tfidf.fit(all_texts)
with open('models/tfidf_vectorizer.pkl', 'wb') as f:
    pickle.dump(tfidf, f)

print("✓ Regenerated artifacts")
