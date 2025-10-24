# -*- coding: utf-8 -*-
"""
Created on Sun May  4 08:36:31 2025

@author: Doing
"""


import sqlite3

# Create and populate a sample SQLite database
conn = sqlite3.connect("my_data.db")
cursor = conn.cursor()

cursor.execute('''
    CREATE TABLE IF NOT EXISTS facts (
        id INTEGER PRIMARY KEY,
        topic TEXT,
        fact TEXT
    )
''')

cursor.executemany('''
    INSERT INTO facts (topic, fact) VALUES (?, ?)
''', [
    ("sun", "The sun is a star."),
    ("moon", "The moon affects ocean tides."),
])

conn.commit()
conn.close()