# SimplifyAI: Smart Learning and Adaptive Quiz Generator

A comprehensive Streamlit application that transforms educational content into interactive learning experiences through AI-powered summarization, quiz generation, and adaptive learning.

## 🚀 Features

### 📚 Content Input
- **PDF Upload**: Extract text from PDF files using PyMuPDF and pdfplumber
- **Manual Input**: Direct text input for quick content processing
- **Text Preprocessing**: Clean and optimize text using spaCy and NLTK

### 📝 AI-Powered Summarization
- **OpenAI Integration**: Generate concise, student-friendly summaries using GPT-3.5
- **Educational Focus**: Tailored summaries optimized for learning
- **Smart Processing**: Intelligent text cleaning and sentence segmentation

### ❓ Intelligent Quiz Generation
- **Multiple Choice Questions**: 5 MCQs with 4 options each
- **Short Answer Questions**: 2 open-ended questions with sample answers
- **Difficulty Levels**: Easy, Medium, and Hard question generation

### 🎯 Adaptive Learning System
- **Performance Tracking**: Store quiz scores in SQLite database
- **Difficulty Adjustment**: 
  - Score ≥ 80%: Generate more challenging questions
  - Score < 50%: Provide simplified questions
  - Score 50-79%: Maintain standard difficulty
- **Progress Monitoring**: Track learning progress over time

### 🔍 Resource Suggestions
- **YouTube Queries**: 3 relevant video search suggestions
- **Google Search**: 3 targeted web search recommendations
- **Keyword Extraction**: Intelligent topic identification using NLP

### 🎨 User Interface
- **Responsive Design**: Clean, modern interface with sidebar navigation
- **Interactive Elements**: Real-time feedback and progress indicators
- **Mobile-Friendly**: Optimized for various screen sizes

## 🛠️ Installation

### Prerequisites
- Python 3.8 or higher
- OpenAI API key

### Step-by-Step Setup

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd SimplifyAI
   ```

2. **Create a virtual environment**
   ```bash
   python -m venv venv
   
   # On Windows
   venv\Scripts\activate
   
   # On macOS/Linux
   source venv/bin/activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Install spaCy English model**
   ```bash
   python -m spacy download en_core_web_sm
   ```

5. **Set up environment variables**
   Create a `.env` file in the project root:
   ```env
   OPENAI_API_KEY=your_openai_api_key_here
   ```

6. **Run the application**
   ```bash
   streamlit run app.py
   ```

## 🔑 Configuration

### OpenAI API Setup
1. Visit [OpenAI Platform](https://platform.openai.com/)
2. Create an account and obtain an API key
3. Add the key to your `.env` file
4. Ensure you have sufficient API credits

### Database
The app automatically creates a `quiz_scores.db` SQLite database to store:
- Quiz scores and performance data
- Difficulty levels and learning progress
- Timestamps for tracking

## 📱 Usage Guide

### 1. Upload & Input
- **PDF Upload**: Drag and drop or browse for PDF files
- **Text Input**: Paste or type content directly
- **Preprocessing**: Clean and optimize text for better results

### 2. Summarization
- Click "Generate Summary" to create AI-powered summaries
- Summaries are optimized for educational purposes
- Word count is displayed for reference

### 3. Quiz Generation
- Generate quizzes based on the summary
- Answer multiple choice and short answer questions
- Submit for instant grading and feedback

### 4. Adaptive Learning
- View your performance and difficulty recommendations
- Get personalized quiz suggestions based on scores
- Track progress over time

### 5. Resources
- Discover relevant YouTube videos and web resources
- Get targeted search queries for further learning
- Expand your knowledge with curated suggestions

## 🏗️ Architecture

### Core Functions
- `extract_text()`: PDF text extraction with fallback methods
- `preprocess_text()`: NLP-based text cleaning and optimization
- `summarize_text()`: OpenAI-powered summarization
- `generate_quiz()`: Intelligent quiz generation
- `adaptive_quiz()`: Performance-based difficulty adjustment
- `suggest_resources()`: Keyword-based resource recommendations

### Data Flow
```
PDF/Text Input → Preprocessing → Summarization → Quiz Generation → Adaptive Learning → Progress Tracking
```

### Database Schema
```sql
CREATE TABLE quiz_scores (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    topic TEXT,
    score REAL,
    difficulty TEXT,
    timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
);
```

## 🔧 Customization

### Adding New Question Types
Modify the `generate_quiz()` function to include:
- True/False questions
- Fill-in-the-blank questions
- Matching exercises
- Essay questions

### Custom Difficulty Levels
Extend the adaptive system by:
- Adding more granular difficulty categories
- Implementing subject-specific difficulty metrics
- Creating personalized learning paths

### Additional AI Models
Integrate alternative AI services:
- Google PaLM API
- Anthropic Claude
- Local LLM models

## 🚨 Troubleshooting

### Common Issues

1. **spaCy Model Not Found**
   ```bash
   python -m spacy download en_core_web_sm
   ```

2. **OpenAI API Errors**
   - Verify API key in `.env` file
   - Check API credit balance
   - Ensure proper internet connection

3. **PDF Extraction Issues**
   - Try alternative extraction method
   - Check PDF file integrity
   - Ensure PDF is not password-protected

4. **Database Errors**
   - Check file permissions
   - Verify SQLite installation
   - Restart the application

### Performance Optimization
- Limit text length for API calls
- Use appropriate batch sizes
- Implement caching for repeated operations

## 📊 Performance Metrics

- **Text Processing**: Handles documents up to 50MB
- **API Response**: Average 2-5 seconds for summaries
- **Quiz Generation**: Average 3-7 seconds for full quizzes
- **Database Operations**: Sub-second response times

## 🔒 Security Considerations

- API keys stored in environment variables
- No sensitive data logged or stored
- Secure file handling with temporary storage
- Input validation and sanitization

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🙏 Acknowledgments

- OpenAI for providing the GPT API
- Streamlit for the excellent web framework
- spaCy and NLTK for NLP capabilities
- PyMuPDF and pdfplumber for PDF processing

## 📞 Support

For questions, issues, or contributions:
- Create an issue on GitHub
- Check the troubleshooting section
- Review the documentation

---

**SimplifyAI** - Making learning smarter, one quiz at a time! 🎓✨ 