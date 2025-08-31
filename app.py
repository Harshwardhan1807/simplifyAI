import streamlit as st
import spacy
import nltk
import sqlite3
import os
import re
from typing import List, Dict, Tuple
from PyPDF2 import PdfReader
from dotenv import load_dotenv
import json
import pdfplumber
import torch
from transformers import pipeline
# Load environment variables
load_dotenv()
import requests
import os
os.environ["HF_TOKEN"] = os.getenv("HF_API_TOKEN")
print(os.getenv("HF_API_TOKEN"))


nltk.data.path.append("nltk_data")  # custom path inside repo

try:
    nltk.data.find("tokenizers/punkt")
except LookupError:
    nltk.download("punkt", download_dir="nltk_data")
    nltk.download("stopwords", download_dir="nltk_data")

# Load spaCy model
try:
    nlp = spacy.load("en_core_web_sm")
except OSError:
    st.error("Please install the English language model: python -m spacy download en_core_web_sm")
    st.stop()

# Initialize database
def init_database():
    """Initialize SQLite database for storing quiz scores"""
    conn = sqlite3.connect('quiz_scores.db')
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS quiz_scores (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            topic TEXT,
            score REAL,
            difficulty TEXT,
            timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    conn.commit()
    conn.close()

def extract_text_from_pdf(pdf_file) -> str:
    """Extract text from PDF using PyMuPDF"""
    try:
       
        reader = PdfReader(pdf_file)
        text = ""
        for page in reader.pages:
            text+= page.extract_text() + "\n"
        return text
    except Exception as e:
        st.error(f"Error extracting text from PDF: {str(e)}")
        return ""

def extract_text_from_pdf_plumber(pdf_file) -> str:
    """Alternative PDF text extraction using pdfplumber"""
    try:
        with pdfplumber.open(pdf_file) as pdf:
            text = ""
            for page in pdf.pages:
                text += page.extract_text() or ""
        return text
    except Exception as e:
        st.error(f"Error extracting text using pdfplumber: {str(e)}")
        return ""

def preprocess_text(text: str) -> str:
    """Clean and preprocess text using spaCy and NLTK"""
    if not text:
        return ""
    
    # Basic cleaning
    text = re.sub(r'\s+', ' ', text)  # Remove extra whitespace
    text = re.sub(r'[^\w\s\.\,\!\?]', '', text)  # Remove special characters except punctuation
    
    # Use spaCy for advanced preprocessing
    doc = nlp(text)
    
    # Remove stopwords but keep important words
    filtered_tokens = [token.text for token in doc if not token.is_stop or token.pos_ in ['NOUN', 'VERB', 'ADJ']]
    
    # Reconstruct text
    cleaned_text = ' '.join(filtered_tokens)
    
    # Split into sentences using NLTK
    sentences = nltk.sent_tokenize(cleaned_text)
    
    return ' '.join(sentences)

def summarize_text(text: str) -> str:
    """Generate summary using transformers"""
    summarizer = pipeline("summarization", model="sshleifer/distilbart-cnn-12-6")
    summary = summarizer(text, max_length=150, min_length=30, do_sample=False)
    return summary[0]['summary_text']

def generate_quiz(text: str, difficulty: str = "medium") -> Dict:
    """Generate quiz questions using OpenAI API"""
    # if not openai.api_key:
    #     st.error("OpenAI API key not found. Please set OPENAI_API_KEY environment variable.")
    #     return {}
    
    try:
        difficulty_prompt = {
            "easy": "Generate simple, basic questions suitable for beginners",
            "medium": "Generate standard difficulty questions for intermediate learners",
            "hard": "Generate challenging questions for advanced learners"
        }
        
        prompt = f"""
        Based on the following text, generate a quiz with:
        1. 5 multiple choice questions (each with 4 options A, B, C, D and the correct answer)
        2. 2 short-answer questions with sample answers
        
        {difficulty_prompt.get(difficulty, difficulty_prompt["medium"])}
        
        Return the response in this exact JSON format:
        {{
            "mcq": [
                {{
                    "question": "Question text?",
                    "options": ["A", "B", "C", "D"],
                    "correct": "A"
                }}
            ],
            "short_answer": [
                {{
                    "question": "Question text?",
                    "sample_answer": "Sample answer text"
                }}
            ]
        }}
        
        Text: {text[:2000]}
        """
        
        # response = openai.ChatCompletion.create(
        #     model="gpt-3.5-turbo",
        #     messages=[
        #         {"role": "system", "content": "You are a quiz generator that creates educational questions in the exact JSON format requested."},
        #         {"role": "user", "content": prompt}
        #     ],
        #     max_tokens=800,
        #     temperature=0.7
        # )
        
        # quiz_data = json.loads(response.choices[0].message.content.strip())
        return 
    
    except Exception as e:
        st.error(f"Error generating quiz: {str(e)}")
        return {}

def adaptive_quiz(original_quiz: Dict, score: float, topic: str) -> Dict:
    """Generate adaptive quiz based on previous score"""
    if score >= 80:
        difficulty = "hard"
        message = "Great job! Here are more challenging questions."
    elif score < 50:
        difficulty = "easy"
        message = "Let's try some simpler questions to help you learn."
    else:
        difficulty = "medium"
        message = "Here are some standard difficulty questions."
    
    # Store score in database
    conn = sqlite3.connect('quiz_scores.db')
    cursor = conn.cursor()
    cursor.execute('''
        INSERT INTO quiz_scores (topic, score, difficulty)
        VALUES (?, ?, ?)
    ''', (topic, score, difficulty))
    conn.commit()
    conn.close()
    
    # Generate new quiz with adjusted difficulty
    new_quiz = generate_quiz(topic, difficulty)
    
    return new_quiz, message

def suggest_resources(summary: str) -> Dict:
    """Extract keywords and suggest search queries"""
    if not summary:
        return {"youtube": [], "google": []}
    
    try:
        # Extract keywords using spaCy
        doc = nlp(summary)
        keywords = [token.text.lower() for token in doc if token.pos_ in ['NOUN', 'VERB', 'ADJ'] and not token.is_stop]
        
        # Get most common keywords
        from collections import Counter
        keyword_freq = Counter(keywords)
        top_keywords = [word for word, freq in keyword_freq.most_common(5)]
        
        # Generate YouTube search queries
        youtube_queries = [
            f"learn {top_keywords[0]} tutorial",
            f"{top_keywords[0]} {top_keywords[1]} explained",
            f"best {top_keywords[0]} course"
        ]
        
        # Generate Google search queries
        google_queries = [
            f"{top_keywords[0]} {top_keywords[1]} study guide",
            f"how to learn {top_keywords[0]}",
            f"{top_keywords[0]} practice questions"
        ]
        
        return {
            "youtube": youtube_queries[:3],
            "google": google_queries[:3]
        }
    
    except Exception as e:
        st.error(f"Error generating resource suggestions: {str(e)}")
        return {"youtube": [], "google": []}

def main():
    st.set_page_config(
        page_title="SimplifyAI: Smart Learning and Adaptive Quiz Generator",
        page_icon="🎓",
        layout="wide"
    )
    
    # Initialize database
    init_database()
    
    # Sidebar navigation
    st.sidebar.title("🎓 SimplifyAI")
    st.sidebar.markdown("---")
    
    page = st.sidebar.selectbox(
        "Navigation",
        ["📚 Upload & Input", "📝 Summarize", "❓ Quiz", "🔍 Resources", "📊 Progress"]
    )
    
    # Initialize session state
    if 'uploaded_text' not in st.session_state:
        st.session_state.uploaded_text = ""
    if 'summary' not in st.session_state:
        st.session_state.summary = ""
    if 'quiz_data' not in st.session_state:
        st.session_state.quiz_data = {}
    if 'current_score' not in st.session_state:
        st.session_state.current_score = 0
    if 'quiz_attempted' not in st.session_state:
        st.session_state.quiz_attempted = False
    
    # Main content area
    if page == "📚 Upload & Input":
        st.title("📚 Upload & Input")
        st.markdown("Upload a PDF file or enter text manually to get started.")
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.subheader("📄 File Upload")
            uploaded_file = st.file_uploader(
                "Choose a PDF file",
                type=['pdf'],
                help="Upload a PDF file to extract text"
            )
            
            if uploaded_file is not None:
                if st.button("📖 Extract Text from PDF"):
                    with st.spinner("Extracting text from PDF..."):
                        extracted_text = extract_text_from_pdf(uploaded_file)
                        if extracted_text:
                            st.session_state.uploaded_text = extracted_text
                            st.success("Text extracted successfully!")
                            st.text_area("Extracted Text", extracted_text, height=200)
                        else:
                            st.error("Failed to extract text. Trying alternative method...")
                            extracted_text = extract_text_from_pdf_plumber(uploaded_file)
                            if extracted_text:
                                st.session_state.uploaded_text = extracted_text
                                st.success("Text extracted using alternative method!")
                                st.text_area("Extracted Text", extracted_text, height=200)
        
        with col2:
            st.subheader("✍️ Manual Text Input")
            manual_text = st.text_area(
                "Enter your text here",
                height=200,
                placeholder="Paste or type your text here..."
            )
            
            if st.button("💾 Save Manual Text"):
                if manual_text.strip():
                    st.session_state.uploaded_text = manual_text.strip()
                    st.success("Text saved successfully!")
                else:
                    st.warning("Please enter some text.")
        
        # Display current text
        if st.session_state.uploaded_text:
            st.subheader("📋 Current Text")
            st.text_area("Text for Processing", st.session_state.uploaded_text, height=150, disabled=True)
            
            # Preprocessing
            if st.button("🧹 Preprocess Text"):
                with st.spinner("Preprocessing text..."):
                    processed_text = preprocess_text(st.session_state.uploaded_text)
                    st.session_state.uploaded_text = processed_text
                    st.success("Text preprocessed successfully!")
                    st.text_area("Preprocessed Text", processed_text, height=150, disabled=True)
    
    elif page == "📝 Summarize":
        st.title("📝 Text Summarization")
        
        if not st.session_state.uploaded_text:
            st.warning("Please upload or enter text first in the Upload & Input section.")
            return
        
        st.subheader("📋 Original Text")
        st.text_area("Text to Summarize", st.session_state.uploaded_text, height=150, disabled=True)
        
        if st.button("📝 Generate Summary", type="primary"):
            with st.spinner("Generating summary..."):
                summary = summarize_text(st.session_state.uploaded_text)
                if summary:
                    st.session_state.summary = summary
                    st.success("Summary generated successfully!")
                else:
                    st.error("Failed to generate summary.")
        
        if st.session_state.summary:
            st.subheader("📝 Generated Summary")
            st.markdown(st.session_state.summary)
            
            # Word count
            word_count = len(st.session_state.summary.split())
            st.info(f"Summary length: {word_count} words")
    
    elif page == "❓ Quiz":
        st.title("❓ Quiz Generation")
        
        if not st.session_state.summary:
            st.warning("Please generate a summary first in the Summarize section.")
            return
        
        st.subheader("📝 Summary")
        st.markdown(st.session_state.summary)
        
        col1, col2 = st.columns(2)
        
        with col1:
            if st.button("🎯 Generate Quiz", type="primary"):
                with st.spinner("Generating quiz questions..."):
                    quiz_data = generate_quiz(st.session_state.summary)
                    if quiz_data:
                        st.session_state.quiz_data = quiz_data
                        st.session_state.quiz_attempted = False
                        st.success("Quiz generated successfully!")
                    else:
                        st.error("Failed to generate quiz.")
        
        with col2:
            if st.session_state.quiz_data:
                if st.button("🔄 Generate New Quiz"):
                    with st.spinner("Generating new quiz..."):
                        quiz_data = generate_quiz(st.session_state.summary)
                        if quiz_data:
                            st.session_state.quiz_data = quiz_data
                            st.session_state.quiz_attempted = False
                            st.success("New quiz generated!")
        
        # Display quiz
        if st.session_state.quiz_data:
            st.subheader("📝 Quiz Questions")
            
            # Multiple Choice Questions
            if 'mcq' in st.session_state.quiz_data:
                st.markdown("### Multiple Choice Questions")
                
                user_answers = {}
                for i, question in enumerate(st.session_state.quiz_data['mcq']):
                    st.markdown(f"**{i+1}. {question['question']}**")
                    answer = st.radio(
                        f"Options for question {i+1}:",
                        question['options'],
                        key=f"mcq_{i}",
                        label_visibility="collapsed"
                    )
                    user_answers[f"mcq_{i}"] = answer
            
            # Short Answer Questions
            if 'short_answer' in st.session_state.quiz_data:
                st.markdown("### Short Answer Questions")
                
                for i, question in enumerate(st.session_state.quiz_data['short_answer']):
                    st.markdown(f"**{i+1}. {question['question']}**")
                    user_answer = st.text_area(
                        f"Your answer for question {i+1}:",
                        key=f"sa_{i}",
                        height=100
                    )
                    user_answers[f"sa_{i}"] = user_answer
            
            # Submit and grade
            if st.button("📊 Submit Quiz", type="primary"):
                if 'mcq' in st.session_state.quiz_data:
                    # Grade MCQ questions
                    correct_mcq = 0
                    total_mcq = len(st.session_state.quiz_data['mcq'])
                    
                    for i, question in enumerate(st.session_state.quiz_data['mcq']):
                        if user_answers.get(f"mcq_{i}") == question['correct']:
                            correct_mcq += 1
                    
                    # Calculate score (MCQ worth 80%, short answer worth 20%)
                    mcq_score = (correct_mcq / total_mcq) * 80 if total_mcq > 0 else 0
                    short_answer_score = 20  # Give full points for attempting short answer
                    total_score = mcq_score + short_answer_score
                    
                    st.session_state.current_score = total_score
                    st.session_state.quiz_attempted = True
                    
                    st.success(f"Quiz submitted! Your score: {total_score:.1f}%")
                    
                    # Show correct answers
                    st.subheader("📋 Correct Answers")
                    for i, question in enumerate(st.session_state.quiz_data['mcq']):
                        user_answer = user_answers.get(f"mcq_{i}", "Not answered")
                        is_correct = user_answer == question['correct']
                        status = "✅" if is_correct else "❌"
                        st.markdown(f"{status} **Q{i+1}:** {question['question']}")
                        st.markdown(f"   Your answer: {user_answer}")
                        st.markdown(f"   Correct answer: {question['correct']}")
                        st.markdown("---")
    
    elif page == "🔍 Resources":
        st.title("🔍 Learning Resources")
        
        if not st.session_state.summary:
            st.warning("Please generate a summary first to get resource suggestions.")
            return
        
        st.subheader("📝 Summary")
        st.markdown(st.session_state.summary)
        
        if st.button("🔍 Generate Resource Suggestions"):
            with st.spinner("Generating resource suggestions..."):
                resources = suggest_resources(st.session_state.summary)
                
                if resources:
                    col1, col2 = st.columns(2)
                    
                    with col1:
                        st.markdown("### 📺 YouTube Search Queries")
                        for i, query in enumerate(resources['youtube'], 1):
                            st.markdown(f"{i}. **{query}**")
                            youtube_url = f"https://www.youtube.com/results?search_query={query.replace(' ', '+')}"
                            st.markdown(f"   [Search on YouTube]({youtube_url})")
                    
                    with col2:
                        st.markdown("### 🔍 Google Search Queries")
                        for i, query in enumerate(resources['google'], 1):
                            st.markdown(f"{i}. **{query}**")
                            google_url = f"https://www.google.com/search?q={query.replace(' ', '+')}"
                            st.markdown(f"   [Search on Google]({google_url})")
                else:
                    st.error("Failed to generate resource suggestions.")
    
    elif page == "📊 Progress":
        st.title("📊 Learning Progress")
        
        # Show recent quiz scores
        conn = sqlite3.connect('quiz_scores.db')
        cursor = conn.cursor()
        cursor.execute('''
            SELECT topic, score, difficulty, timestamp 
            FROM quiz_scores 
            ORDER BY timestamp DESC 
            LIMIT 10
        ''')
        recent_scores = cursor.fetchall()
        conn.close()
        
        if recent_scores:
            st.subheader("📈 Recent Quiz Scores")
            
            # Create a DataFrame-like display
            st.markdown("| Topic | Score | Difficulty | Date |")
            st.markdown("|-------|-------|------------|------|")
            
            for topic, score, difficulty, timestamp in recent_scores:
                # Format timestamp
                date_str = timestamp.split()[0] if timestamp else "N/A"
                
                # Color code based on score
                if score >= 80:
                    score_color = "🟢"
                elif score >= 50:
                    score_color = "🟡"
                else:
                    score_color = "🔴"
                
                st.markdown(f"| {topic[:30]}... | {score_color} {score:.1f}% | {difficulty.title()} | {date_str} |")
            
            # Statistics
            st.subheader("📊 Statistics")
            avg_score = sum(score for _, score, _, _ in recent_scores) / len(recent_scores)
            st.metric("Average Score", f"{avg_score:.1f}%")
            
            # Difficulty distribution
            difficulty_counts = {}
            for _, _, difficulty, _ in recent_scores:
                difficulty_counts[difficulty] = difficulty_counts.get(difficulty, 0) + 1
            
            st.markdown("**Difficulty Distribution:**")
            for difficulty, count in difficulty_counts.items():
                st.markdown(f"- {difficulty.title()}: {count} quizzes")
        
        else:
            st.info("No quiz attempts yet. Complete a quiz to see your progress!")
        
        # Adaptive quiz suggestion
        if st.session_state.quiz_attempted and st.session_state.current_score > 0:
            st.subheader("🎯 Next Steps")
            
            if st.session_state.current_score >= 80:
                st.success("🎉 Excellent performance! You're ready for more challenging material.")
                if st.button("🚀 Generate Advanced Quiz"):
                    with st.spinner("Generating advanced quiz..."):
                        new_quiz, message = adaptive_quiz(
                            st.session_state.quiz_data,
                            st.session_state.current_score,
                            st.session_state.summary[:100]  # Use first 100 chars as topic
                        )
                        if new_quiz:
                            st.session_state.quiz_data = new_quiz
                            st.session_state.quiz_attempted = False
                            st.success(message)
                            st.rerun()
            
            elif st.session_state.current_score < 50:
                st.warning("📚 You might benefit from reviewing the material. Let's try some easier questions.")
                if st.button("🔄 Generate Simplified Quiz"):
                    with st.spinner("Generating simplified quiz..."):
                        new_quiz, message = adaptive_quiz(
                            st.session_state.quiz_data,
                            st.session_state.current_score,
                            st.session_state.summary[:100]
                        )
                        if new_quiz:
                            st.session_state.quiz_data = new_quiz
                            st.session_state.quiz_attempted = False
                            st.success(message)
                            st.rerun()
            
            else:
                st.info("👍 Good work! You're making steady progress. Keep practicing!")

if __name__ == "__main__":
    main() 