#!/usr/bin/env python3
"""
Demo script for SimplifyAI core functionality
This script tests the main functions without requiring Streamlit
"""

import os
from dotenv import load_dotenv
import spacy
import nltk
import re
from collections import Counter

# Load environment variables
load_dotenv()

def demo_text_preprocessing():
    """Demo text preprocessing functionality"""
    print("🧹 Testing Text Preprocessing...")
    
    sample_text = """
    Machine learning is a subset of artificial intelligence that focuses on the development 
    of computer programs that can access data and use it to learn for themselves. The process 
    of learning begins with observations or data, such as examples, direct experience, or 
    instruction, in order to look for patterns in data and make better decisions in the future.
    """
    
    print(f"Original text: {sample_text.strip()}")
    
    # Basic cleaning
    cleaned_text = re.sub(r'\s+', ' ', sample_text)
    cleaned_text = re.sub(r'[^\w\s\.\,\!\?]', '', cleaned_text)
    
    print(f"Cleaned text: {cleaned_text.strip()}")
    
    # Split into sentences
    try:
        sentences = nltk.sent_tokenize(cleaned_text)
        print(f"Number of sentences: {len(sentences)}")
        for i, sentence in enumerate(sentences, 1):
            print(f"  {i}. {sentence.strip()}")
    except LookupError:
        print("NLTK data not available. Install with: python -m nltk.downloader punkt")
    
    print()

def demo_keyword_extraction():
    """Demo keyword extraction functionality"""
    print("🔑 Testing Keyword Extraction...")
    
    sample_text = """
    Python is a high-level, interpreted programming language known for its simplicity 
    and readability. It supports multiple programming paradigms including procedural, 
    object-oriented, and functional programming. Python is widely used in data science, 
    web development, automation, and artificial intelligence.
    """
    
    try:
        # Load spaCy model
        nlp = spacy.load("en_core_web_sm")
        
        # Extract keywords
        doc = nlp(sample_text)
        keywords = [token.text.lower() for token in doc if token.pos_ in ['NOUN', 'VERB', 'ADJ'] and not token.is_stop]
        
        # Count frequency
        keyword_freq = Counter(keywords)
        top_keywords = [word for word, freq in keyword_freq.most_common(5)]
        
        print(f"Sample text: {sample_text.strip()}")
        print(f"Top keywords: {', '.join(top_keywords)}")
        
        # Generate search queries
        youtube_queries = [
            f"learn {top_keywords[0]} tutorial",
            f"{top_keywords[0]} {top_keywords[1]} explained",
            f"best {top_keywords[0]} course"
        ]
        
        google_queries = [
            f"{top_keywords[0]} {top_keywords[1]} study guide",
            f"how to learn {top_keywords[0]}",
            f"{top_keywords[0]} practice questions"
        ]
        
        print(f"YouTube queries: {youtube_queries}")
        print(f"Google queries: {google_queries}")
        
    except OSError:
        print("spaCy English model not available. Install with: python -m spacy download en_core_web_sm")
    
    print()

def demo_database_operations():
    """Demo database operations"""
    print("🗄️ Testing Database Operations...")
    
    import sqlite3
    
    # Create test database
    conn = sqlite3.connect('demo_quiz_scores.db')
    cursor = conn.cursor()
    
    # Create table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS demo_quiz_scores (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            topic TEXT,
            score REAL,
            difficulty TEXT,
            timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # Insert test data
    test_data = [
        ("Python Basics", 85.0, "medium"),
        ("Machine Learning", 92.0, "hard"),
        ("Data Structures", 78.0, "medium"),
        ("Web Development", 65.0, "easy")
    ]
    
    cursor.executemany('''
        INSERT INTO demo_quiz_scores (topic, score, difficulty)
        VALUES (?, ?, ?)
    ''', test_data)
    
    # Query data
    cursor.execute('''
        SELECT topic, score, difficulty, timestamp 
        FROM demo_quiz_scores 
        ORDER BY score DESC
    ''')
    
    results = cursor.fetchall()
    
    print("Sample quiz scores:")
    print("Topic | Score | Difficulty | Timestamp")
    print("-" * 50)
    for topic, score, difficulty, timestamp in results:
        print(f"{topic[:20]:<20} | {score:>5.1f} | {difficulty:>10} | {timestamp}")
    
    # Calculate statistics
    cursor.execute('SELECT AVG(score) FROM demo_quiz_scores')
    avg_score = cursor.fetchone()[0]
    print(f"\nAverage score: {avg_score:.1f}%")
    
    # Clean up
    conn.close()
    os.remove('demo_quiz_scores.db')
    
    print("✅ Database operations completed successfully")
    print()

def demo_adaptive_learning():
    """Demo adaptive learning logic"""
    print("🎯 Testing Adaptive Learning Logic...")
    
    def get_difficulty_recommendation(score):
        if score >= 80:
            return "hard", "Excellent! You're ready for more challenging material."
        elif score < 50:
            return "easy", "Let's try some simpler questions to help you learn."
        else:
            return "medium", "Good work! Keep practicing with standard difficulty."
    
    test_scores = [95, 75, 45, 88, 60]
    
    print("Score | Difficulty | Recommendation")
    print("-" * 50)
    for score in test_scores:
        difficulty, message = get_difficulty_recommendation(score)
        print(f"{score:>5} | {difficulty:>10} | {message}")
    
    print()

def main():
    """Main demo function"""
    print("🚀 SimplifyAI Core Functionality Demo")
    print("=" * 50)
    print()
    
    # Test text preprocessing
    demo_text_preprocessing()
    
    # Test keyword extraction
    demo_keyword_extraction()
    
    # Test database operations
    demo_database_operations()
    
    # Test adaptive learning
    demo_adaptive_learning()
    
    print("🎉 Demo completed successfully!")
    print("\n📋 To run the full Streamlit app:")
    print("1. Set your OpenAI API key in .env file")
    print("2. Run: streamlit run app.py")
    print("\n✨ Happy learning with SimplifyAI!")

if __name__ == "__main__":
    main() 