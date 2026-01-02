import sqlite3
import datetime
import json
from typing import List, Dict, Any, Optional

class ForensicsDB:
    def __init__(self, db_path="data/forensics.db"):
        self.db_path = db_path
        self._init_db()

    def _init_db(self):
        conn = sqlite3.connect(self.db_path)
        c = conn.cursor()
        
        # 1. Cases: A container for an analysis session (Original vs Suspect)
        c.execute('''CREATE TABLE IF NOT EXISTS cases (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
            description TEXT
        )''')

        # 2. Images: Stores file info, AI Embeddings, and JSON Metadata
        c.execute('''CREATE TABLE IF NOT EXISTS images (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            path TEXT UNIQUE,
            filename TEXT,
            phash TEXT,
            ahash TEXT,
            dhash TEXT,
            whash TEXT,
            embedding BLOB,
            metadata TEXT -- JSON string of all metadata
        )''')

        # 3. Case Images: Links images to a case with a role
        c.execute('''CREATE TABLE IF NOT EXISTS case_images (
            case_id INTEGER,
            image_id INTEGER,
            role TEXT, -- 'original' or 'suspect'
            PRIMARY KEY (case_id, image_id),
            FOREIGN KEY(case_id) REFERENCES cases(id),
            FOREIGN KEY(image_id) REFERENCES images(id)
        )''')

        # 4. Analysis Results: The final verdict for a case
        c.execute('''CREATE TABLE IF NOT EXISTS analysis_results (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            case_id INTEGER,
            confidence_score REAL,
            conclusion TEXT,
            report_summary TEXT,
            FOREIGN KEY(case_id) REFERENCES cases(id)
        )''')

        conn.commit()
        conn.close()

    def create_case(self, description: str) -> int:
        conn = sqlite3.connect(self.db_path)
        c = conn.cursor()
        c.execute("INSERT INTO cases (description) VALUES (?)", (description,))
        case_id = c.lastrowid
        conn.commit()
        conn.close()
        return case_id

    def store_image(self, path: str, filename: str, hashes: Dict[str, str], embedding: bytes = None, metadata: Dict[str, Any] = None) -> int:
        """Stores image if not exists, or updates it. Returns image_id."""
        conn = sqlite3.connect(self.db_path)
        c = conn.cursor()
        
        meta_json = json.dumps(metadata) if metadata else "{}"
        
        # Check if exists
        c.execute("SELECT id FROM images WHERE path = ?", (path,))
        row = c.fetchone()
        
        if row:
            image_id = row[0]
            # Update embedding/metadata if provided
            if embedding:
                c.execute("UPDATE images SET embedding = ?, metadata = ? WHERE id=?", (embedding, meta_json, image_id))
            else:
                c.execute("UPDATE images SET metadata = ? WHERE id=?", (meta_json, image_id))
        else:
            c.execute('''INSERT INTO images (path, filename, phash, ahash, dhash, whash, embedding, metadata)
                         VALUES (?, ?, ?, ?, ?, ?, ?, ?)''',
                      (path, filename, 
                       hashes.get('phash'), hashes.get('ahash'), hashes.get('dhash'), hashes.get('whash'), 
                       embedding, meta_json))
            image_id = c.lastrowid
            
        conn.commit()
        conn.close()
        return image_id

    def link_image_to_case(self, case_id: int, image_id: int, role: str):
        conn = sqlite3.connect(self.db_path)
        c = conn.cursor()
        try:
            c.execute("INSERT INTO case_images (case_id, image_id, role) VALUES (?, ?, ?)", 
                      (case_id, image_id, role))
        except sqlite3.IntegrityError:
            pass # Already linked
        conn.commit()
        conn.close()

    def store_result(self, case_id: int, score: float, conclusion: str, summary: str):
        conn = sqlite3.connect(self.db_path)
        c = conn.cursor()
        c.execute("INSERT INTO analysis_results (case_id, confidence_score, conclusion, report_summary) VALUES (?, ?, ?, ?)",
                  (case_id, score, conclusion, summary))
        conn.commit()
        conn.close()
