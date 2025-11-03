from core.storage_manager import StorageManager
from core.nlp_processor import NLPProcessor
from scrapers.google_scraper import scrape_google

class MLChatBot:
    def __init__(self):
        self.storage = StorageManager()
        self.nlp = NLPProcessor()
        self.knowledge = []

    def ask(self, question):
        question = question.strip()
        if not question:
            return "Pergunte algo!"

        # 1. Verifica conhecimento local
        known = self.storage.search(question)
        if known:
            return known

        # 2. Usa ML para prever (se treinado)
        predicted = self.nlp.predict(question)
        if predicted:
            return predicted

        # 3. Pesquisa na web
        print("🔍 Pesquisando na web...")
        answer = scrape_google(question)

        # 4. Salva aprendizado
        self.storage.save(question, answer, source="web_scraping")
        self.retrain_with_new_data(question, answer)

        return answer

    def retrain_with_new_data(self, question, answer):
        self.knowledge.append((question, answer))
        if len(self.knowledge) > 5:
            qs, ans = zip(*self.knowledge)
            self.nlp.train(qs, ans)
            self.knowledge = self.knowledge[-100:]  # memória limitada