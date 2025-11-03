import pandas as pd
import json
import yaml
import sqlite3
import pickle
import h5py
import csv
import logging
from datetime import datetime
import os

class StorageManager:
    def __init__(self, base_path="data"):
        self.base_path = base_path
        os.makedirs(base_path, exist_ok=True)
        self.init_db()

    def init_db(self):
        conn = sqlite3.connect(f"{self.base_path}/knowledge.db")
        conn.execute("""
        CREATE TABLE IF NOT EXISTS knowledge (
            id INTEGER PRIMARY KEY,
            question TEXT UNIQUE,
            answer TEXT,
            source TEXT,
            timestamp TEXT
        )
        """)
        conn.commit()
        conn.close()

    def save(self, question, answer, source="user"):
        data = {
            "question": question,
            "answer": answer,
            "source": source,
            "timestamp": datetime.now().isoformat()
        }

        # CSV
        file_exists = os.path.isfile(f"{self.base_path}/knowledge.csv")
        with open(f"{self.base_path}/knowledge.csv", "a", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=data.keys())
            if not file_exists:
                writer.writeheader()
            writer.writerow(data)

        # JSON
        try:
            with open(f"{self.base_path}/knowledge.json", "r", encoding="utf-8") as f:
                json_data = json.load(f)
        except:
            json_data = []
        json_data.append(data)
        with open(f"{self.base_path}/knowledge.json", "w", encoding="utf-8") as f:
            json.dump(json_data, f, ensure_ascii=False, indent=2)

        # YAML
        with open(f"{self.base_path}/knowledge.yaml", "a", encoding="utf-8") as f:
            yaml.dump([data], f, allow_unicode=True)

        # SQLite
        conn = sqlite3.connect(f"{self.base_path}/knowledge.db")
        conn.execute("INSERT OR IGNORE INTO knowledge (question, answer, source, timestamp) VALUES (?, ?, ?, ?)",
                     (question, answer, source, data["timestamp"]))
        conn.commit()
        conn.close()

        # Pickle
        with open(f"{self.base_path}/knowledge.pkl", "ab") as f:
            pickle.dump(data, f)

        # HDF5
        with h5py.File(f"{self.base_path}/knowledge.h5", "a") as f:
            idx = len(f.keys()) if 'entry' in f else 0
            for key, val in data.items():
                if key not in f:
                    f.create_dataset(key, data=[val], maxshape=(None,), dtype=h5py.string_dtype())
                else:
                    f[key].resize((idx + 1,))
                    f[key][idx] = val

        # LOG
        logging.basicConfig(filename=f"{self.base_path}/logs/chat.log", level=logging.INFO)
        logging.info(f"[{data['timestamp']}] Q: {question} | A: {answer} | SRC: {source}")

    def search(self, question):
        conn = sqlite3.connect(f"{self.base_path}/knowledge.db")
        cursor = conn.execute("SELECT answer FROM knowledge WHERE question = ?", (question,))
        result = cursor.fetchone()
        conn.close()
        return result[0] if result else None