# AI Mock Interview System - Setup & Fix Guide

## Issue Fixed: UUID Error

The UUID error you were experiencing is caused by an outdated version of the Groq SDK.

### Solution:

1. **Upgrade Groq SDK**
   ```bash
   pip install --upgrade groq
   ```
   
   Or install from requirements.txt:
   ```bash
   pip install -r requirements.txt
   ```

2. **Updated requirements.txt**
   The requirements.txt has been updated to use `groq>=0.14.0` instead of `groq==0.11.0`

## Complete System Architecture

The system consists of these modules:

1. **parser.py** - Parses resume and JD from PDF/DOCX/TXT
2. **question_generator.py** - Generates 10 questions (4 easy, 4 medium, 2 hard)
3. **audio_recorder.py** - Records voice answers
4. **speech_to_text.py** - Transcribes using Groq Whisper
5. **interview_agent.py** - Analyzes answers with LLM
6. **text_to_speech.py** - Speaks questions using pyttsx3
7. **feedback_generator.py** - Creates comprehensive report
8. **interview_system.py** - Integrates everything

## How to Use

### Installation

```bash
# Install dependencies
pip install -r requirements.txt

# Set up environment variables
# Create .env file with:
GROQ_API_KEY=your_api_key_here
```

### Running the Interview

```bash
python interview_system.py
```

### Interview Flow

1. **Setup Phase**
   - Provide resume path
   - Provide job description path
   - Enter candidate name and position
   - System generates 10 questions

2. **Interview Phase**
   - System asks each question via TTS
   - Records your voice answer (60 seconds max)
   - Transcribes answer using Whisper
   - Analyzes answer quality
   - Provides immediate score

3. **Report Phase**
   - Overall score (0-100)
   - Performance by difficulty
   - Strengths and improvements
   - Practice recommendations
   - Detailed breakdown per question

## Evaluation Metrics

| Metric | Weight | Description |
|--------|--------|-------------|
| Content Relevance | 30% | How well answer addresses question |
| Clarity | 20% | Communication structure |
| Completeness | 20% | Coverage of all aspects |
| STAR Method | 15% | Behavioral question structure |
| Technical Depth | 10% | Understanding depth |
| Pace | 5% | Speaking speed (130-170 wpm ideal) |

## Testing Modes

### Voice Mode (Production)
- Full voice-based interview
- Requires microphone
- Uses TTS for questions
- Records and transcribes answers

### Text Mode (Testing)
- Text input instead of voice
- Faster for debugging
- Same analysis and scoring

To use text mode, select option 2 when prompted.

## Troubleshooting

### UUID Error
- **Cause**: Old Groq SDK version
- **Fix**: Run `pip install --upgrade groq`

### Microphone Not Working
- Check system permissions
- Test with: `python audio_recorder.py`
- Ensure sounddevice is installed

### Transcription Fails
- Check audio quality
- Ensure GROQ_API_KEY is set
- Test STT module separately

### TTS Not Speaking
- Check system audio
- Try different voice: modify text_to_speech.py
- Test with: `python text_to_speech.py`

## Sample Usage

```python
from interview_system import AIMockInterviewSystem

# Initialize
system = AIMockInterviewSystem()

# Setup
system.setup_interview(
    resume_path="path/to/resume.pdf",
    jd_path="path/to/jd.pdf",
    candidate_name="John Doe",
    position="Software Engineer"
)

# Conduct interview
report = system.conduct_interview(
    max_answer_duration=60,
    preview_mode=False  # True for text mode
)

# Print and save report
system.print_report()
system.save_report("my_interview_report.json")
```

## Output Files

- `interview_report_YYYYMMDD_HHMMSS.json` - Detailed JSON report
- Console output with formatted feedback
- Temporary audio files (auto-deleted)

## Question Distribution

Always generates exactly:
- **4 Easy questions** - Basic concepts, general experience
- **4 Medium questions** - Practical scenarios, problem-solving
- **2 Hard questions** - Complex scenarios, deep technical knowledge

Questions are tailored to:
- Candidate's resume content
- Job description requirements
- Relevant skills and experience
