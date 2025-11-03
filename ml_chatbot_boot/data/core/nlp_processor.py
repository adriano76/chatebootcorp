import spacy
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.naive_bayes import MultinomialNB
import pickle
import os

nlp = spacy.load("pt_core_news_sm")

class NLPProcessor:
    def __init__(self):
        self.vectorizer = TfidfVectorizer()
        self.model = MultinomialNB()
        self.model_path = "models/intent_classifier.pkl"
        self.load_model()

    def preprocess(self, text):
        doc = nlp(text.lower())
        return " ".join([token.lemma_ for token in doc if not token.is_stop and not token.is_punct])

    def train(self, questions, answers):
        X = self.vectorizer.fit_transform([self.preprocess(q) for q in questions])
        self.model.fit(X, answers)
        self.save_model()

    def predict(self, question):
        if not os.path.exists(self.model_path):
            return None
        X = self.vectorizer.transform([self.preprocess(question)])
        return self.model.predict(X)[0]

    def save_model(self):
        os.makedirs("models", exist_ok=True)
        with open(self.model_path, "wb") as f:
            pickle.dump((self.vectorizer, self.model), f)

    def load_model(self):
        if os.path.exists(self.model_path):
            with open(self.model_path, "rb") as f:
                self.vectorizer, self.model = pickle.load(f)