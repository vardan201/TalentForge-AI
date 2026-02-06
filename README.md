# AI Mock Interview System 🎙️

A comprehensive AI-powered mock interview system that conducts realistic voice-based interviews with real-time feedback on content, emotion, and speech patterns.

## 🌟 Features

- **Resume & JD Parsing**: Automatically extracts information from resumes and job descriptions (PDF, DOCX, TXT)
- **Smart Question Generation**: Generates 10 tailored questions (4 Easy, 4 Medium, 2 Hard) based on your profile
- **Voice-Based Interview**: Natural conversation using speech-to-text and text-to-speech
- **Real-Time Analysis**: Evaluates answers on multiple criteria using Groq AI
- **Comprehensive Feedback**: Detailed performance report with actionable insights
- **STAR Method Compliance**: Checks behavioral answers for proper structure

## 📋 System Architecture

```
┌─────────────────────────────────────────┐
│  USER SPEAKS → Audio Recording          │
│  (sounddevice library)                  │
└──────────────┬──────────────────────────┘
               │
               ▼
┌─────────────────────────────────────────┐
│  GROQ WHISPER (Speech-to-Text)          │
│  - Converts speech to text              │
│  - 99%+ accuracy                        │
└──────────────┬──────────────────────────┘
               │
               ▼
┌─────────────────────────────────────────┐
│  INTERVIEW AGENT (Groq LLM)             │
│  - Analyzes answer quality              │
│  - Generates follow-up questions        │
│  - Scores: Clarity, Relevance, Detail   │
│  - Adapts difficulty based on responses │
└──────────────┬──────────────────────────┘
               │
               ▼
┌─────────────────────────────────────────┐
│  TTS (pyttsx3) → Speaks Next Question   │
│  - Natural-sounding voice               │
│  - Cross-platform offline TTS           │
└──────────────┬──────────────────────────┘
               │
               ▼
┌─────────────────────────────────────────┐
│  FEEDBACK GENERATOR                     │
│  - Overall score (0-100)                │
│  - Improvement suggestions              │
│  - Practice areas identification        │
│  - STAR method compliance check         │
└─────────────────────────────────────────┘
```

## 📊 Evaluation Criteria

| Metric              | Weight | Scoring Method           |
|---------------------|--------|--------------------------|
| Content Relevance   | 30%    | LLM-based analysis       |
| Clarity             | 20%    | Speech pattern analysis  |
| Completeness        | 20%    | Keyword coverage         |
| STAR Method         | 15%    | Structure detection      |
| Technical Depth     | 10%    | Domain expertise check   |
| Pace                | 5%     | Words per minute         |

## 🛠️ Installation

### Prerequisites
- Python 3.8+
- Microphone for audio input
- Groq API Key

### Setup

1. **Clone or download the repository**

2. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

3. **Configure environment variables**:
   Create a `.env` file in the project root:
   ```
   GROQ_API_KEY=your_groq_api_key_here
   ```

## 📁 Project Structure

```
AI_MOCK_INTERVIEW_SYSTEM/
├── interview_system.py      # Main integrated system
├── parser.py                # Resume & JD parsing
├── question_generator.py    # AI question generation
├── audio_recorder.py        # Voice recording
├── speech_to_text.py        # Groq Whisper transcription
├── interview_agent.py       # Answer analysis & scoring
├── text_to_speech.py        # Voice output (pyttsx3)
├── feedback_generator.py    # Report generation
├── requirements.txt         # Dependencies
├── .env                     # Environment variables
└── README.md               # Documentation
```

## 🚀 Usage

### Method 1: Run Complete Interview

```bash
python interview_system.py
```

Follow the prompts to:
1. Provide resume path
2. Provide job description path
3. Enter candidate name (optional)
4. Enter position/role (optional)
5. Start the interview

### Method 2: Use as a Module

```python
from interview_system import AIMockInterviewSystem

# Initialize
system = AIMockInterviewSystem()

# Setup interview
system.setup_interview(
    resume_path="path/to/resume.pdf",
    jd_path="path/to/job_description.pdf",
    candidate_name="John Doe",
    position="Software Engineer"
)

# Conduct interview (voice-based)
report = system.conduct_interview(max_answer_duration=60)

# View results
system.print_report()
system.save_report("my_interview_report.json")
```

### Method 3: Test Individual Components

```python
# Test question generation
from question_generator import QuestionGenerator

generator = QuestionGenerator()
questions = generator.generate_questions(resume_text, jd_text)
print(questions)
```

## 📝 Example Workflow

1. **Setup Phase**:
   - Upload resume and job description
   - System parses both documents
   - AI generates 10 customized questions

2. **Interview Phase**:
   - AI interviewer introduces the session
   - For each question:
     - AI asks the question (voice)
     - Candidate has thinking time (3 seconds)
     - Candidate responds (voice, max 60 seconds)
     - System transcribes and analyzes answer
     - Provides immediate feedback score

3. **Report Phase**:
   - Comprehensive performance analysis
   - Score breakdown by criteria
   - Performance by difficulty level
   - Strengths and improvement areas
   - Practice recommendations
   - Detailed question-by-question feedback

## 📊 Sample Report Output

```
============================================================
📊 INTERVIEW PERFORMANCE REPORT
============================================================

Candidate: John Doe
Position: Software Engineer
Date: 2024-02-07 15:30:00

OVERALL SCORE:                 78.5/100
GRADE:                         C (Average)

------------------------------------------------------------
DETAILED SCORES:
------------------------------------------------------------
Content Relevance              82.0/100
Clarity                        75.0/100
Completeness                   73.0/100
Star Method Compliance         68.0/100
Technical Depth                81.0/100
Pace                          85.0/100

------------------------------------------------------------
PERFORMANCE BY DIFFICULTY:
------------------------------------------------------------
Easy                          85.0/100
Medium                        76.0/100
Hard                          72.0/100

------------------------------------------------------------
✅ STRENGTHS:
------------------------------------------------------------
1. Strong technical knowledge demonstrated
2. Clear communication clarity and structure
3. Well-paced delivery
4. Good use of specific examples

------------------------------------------------------------
📈 AREAS FOR IMPROVEMENT:
------------------------------------------------------------
1. Practice using the STAR method for behavioral questions
2. Provide more comprehensive answers
3. Add more specific metrics and outcomes
4. Structure complex answers better

------------------------------------------------------------
💡 PRACTICE RECOMMENDATIONS:
------------------------------------------------------------
1. Practice behavioral questions using STAR method
2. Study advanced topics and complex technical scenarios
3. Work on providing detailed context in answers
4. Practice speaking clearly at a moderate pace
============================================================
```

## 🎯 Question Difficulty Distribution

- **Easy (4 questions)**: Basic concepts, general experience, background questions
- **Medium (4 questions)**: Practical scenarios, problem-solving, technical discussions
- **Hard (2 questions)**: Complex scenarios, deep technical knowledge, leadership challenges

## 🔧 Configuration Options

### Audio Recording
```python
recorder = AudioRecorder(
    sample_rate=16000,  # Audio quality
    channels=1          # Mono audio
)
```

### Text-to-Speech
```python
tts = TextToSpeech(
    rate=150,    # Speech speed (words per minute)
    volume=0.9   # Volume level (0.0 to 1.0)
)
```

### Interview Duration
```python
# Maximum time per answer (in seconds)
system.conduct_interview(max_answer_duration=60)
```

## 🐛 Troubleshooting

### Audio Issues
- **No sound output**: Check system speakers and TTS engine installation
- **Recording fails**: Verify microphone permissions and sounddevice installation

### API Issues
- **Groq API errors**: Check API key in `.env` file
- **Rate limiting**: Wait a moment and retry

### File Parsing Issues
- **PDF errors**: Ensure PyPDF2 is installed and PDF is not encrypted
- **DOCX errors**: Verify docx2txt installation

## 📦 Dependencies

```
groq>=0.4.0
sounddevice>=0.4.6
soundfile>=0.12.1
pyttsx3>=2.90
PyPDF2>=3.0.0
docx2txt>=0.8
python-dotenv>=1.0.0
numpy>=1.24.0
```

## 🔐 Security Notes

- Never commit your `.env` file with API keys
- Keep your Groq API key secure
- Audio files are automatically cleaned up after transcription

## 🤝 Contributing

Feel free to:
- Report bugs
- Suggest new features
- Submit pull requests
- Improve documentation

## 📄 License

This project is provided as-is for educational and personal use.

## 🙏 Credits

- **Groq AI**: For Whisper speech-to-text and LLM capabilities
- **pyttsx3**: For offline text-to-speech
- **sounddevice**: For audio recording

## 📞 Support

For issues or questions:
1. Check the troubleshooting section
2. Review the code documentation
3. Test individual components first
4. Verify all dependencies are installed

---

**Built with ❤️ using Groq AI and Python**
