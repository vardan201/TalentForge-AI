"""
FastAPI Application for AI Mock Interview System
Complete end-to-end interview system with REST API
"""

from fastapi import FastAPI, File, UploadFile, HTTPException, Form, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse, FileResponse
from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any
import os
import json
import uuid
import shutil
from datetime import datetime
from pathlib import Path
import sys

# Add current directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

# Import interview system components
from parser import ResumeJDParser
from question_generator import QuestionGenerator
from interview_agent import InterviewAgent
from feedback_generator import FeedbackGenerator
from speech_to_text import SpeechToText
from text_to_speech import TextToSpeech

# Initialize FastAPI app
app = FastAPI(
    title="AI Mock Interview System API",
    description="Complete AI-powered mock interview system",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# CORS configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize directories
UPLOAD_DIR = Path("uploads")
REPORTS_DIR = Path("reports")
AUDIO_DIR = Path("audio_files")

for directory in [UPLOAD_DIR, REPORTS_DIR, AUDIO_DIR]:
    directory.mkdir(exist_ok=True)

# Initialize components
parser = ResumeJDParser()
question_gen = QuestionGenerator()
interview_agent = InterviewAgent()
feedback_gen = FeedbackGenerator()
stt = SpeechToText()
tts = TextToSpeech()

# Session storage
sessions: Dict[str, Dict[str, Any]] = {}

# ===========================
# Pydantic Models (Fixed UUID issue)
# ===========================

class InterviewSetupResponse(BaseModel):
    session_id: str = Field(..., description="UUID session identifier")
    message: str
    questions_count: int
    questions_preview: List[Dict[str, str]]

class QuestionResponse(BaseModel):
    question_number: int
    total_questions: int
    question: str
    difficulty: str

class AnswerRequest(BaseModel):
    session_id: str = Field(..., description="Session UUID as string")
    question_number: int
    answer_text: str
    duration_seconds: Optional[float] = 0

class AnswerAnalysisResponse(BaseModel):
    question_number: int
    analysis: Dict[str, Any]
    speech_metrics: Dict[str, Any]
    feedback: str

class SessionStatus(BaseModel):
    session_id: str
    candidate_name: str
    position: str
    total_questions: int
    answered_questions: int
    status: str

class HealthCheck(BaseModel):
    status: str
    timestamp: str
    components: Dict[str, bool]

# ===========================
# Helper Functions
# ===========================

def create_session(candidate_name: str, position: str, resume_text: str, jd_text: str, questions: List[Dict]) -> str:
    """Create a new interview session"""
    session_id = str(uuid.uuid4())
    sessions[session_id] = {
        'session_id': session_id,
        'candidate_name': candidate_name,
        'position': position,
        'resume_text': resume_text,
        'jd_text': jd_text,
        'questions': questions,
        'current_question': 0,
        'answers': [],
        'created_at': datetime.now().isoformat(),
        'status': 'active'
    }
    return session_id

def get_session(session_id: str) -> Dict[str, Any]:
    """Get session data"""
    if session_id not in sessions:
        raise HTTPException(status_code=404, detail=f"Session not found: {session_id}")
    return sessions[session_id]

def save_uploaded_file(upload_file: UploadFile, directory: Path) -> Path:
    """Save uploaded file"""
    file_path = directory / f"{uuid.uuid4()}_{upload_file.filename}"
    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(upload_file.file, buffer)
    return file_path

# ===========================
# API Endpoints
# ===========================

@app.get("/", tags=["Health"])
async def root():
    """Root endpoint"""
    return {
        "message": "AI Mock Interview System API",
        "version": "1.0.0",
        "status": "active",
        "documentation": "/docs",
        "endpoints": {
            "setup": "POST /api/interview/setup",
            "get_question": "GET /api/interview/questions/{session_id}",
            "submit_answer": "POST /api/interview/answer",
            "get_report": "GET /api/interview/report/{session_id}",
            "transcribe": "POST /api/interview/transcribe"
        }
    }

@app.get("/health", response_model=HealthCheck, tags=["Health"])
async def health_check():
    """Health check endpoint"""
    return HealthCheck(
        status="healthy",
        timestamp=datetime.now().isoformat(),
        components={
            "parser": True,
            "question_generator": True,
            "interview_agent": True,
            "feedback_generator": True,
            "speech_to_text": True,
            "text_to_speech": True
        }
    )

@app.post("/api/interview/setup", response_model=InterviewSetupResponse, tags=["Interview"])
async def setup_interview(
    resume: UploadFile = File(...),
    job_description: UploadFile = File(...),
    candidate_name: str = Form(...),
    position: str = Form(...)
):
    """
    Setup interview session
    Upload resume and JD, generate questions
    """
    try:
        # Save files
        resume_path = save_uploaded_file(resume, UPLOAD_DIR)
        jd_path = save_uploaded_file(job_description, UPLOAD_DIR)
        
        # Parse
        resume_text, jd_text = parser.parse_resume_and_jd(str(resume_path), str(jd_path))
        
        # Generate questions
        questions = question_gen.generate_questions(resume_text, jd_text)
        
        # Create session
        session_id = create_session(candidate_name, position, resume_text, jd_text, questions)
        
        # Cleanup
        os.remove(resume_path)
        os.remove(jd_path)
        
        # Preview
        questions_preview = [
            {
                "difficulty": q["difficulty"],
                "question": q["question"][:100] + "..." if len(q["question"]) > 100 else q["question"]
            }
            for q in questions
        ]
        
        return InterviewSetupResponse(
            session_id=session_id,
            message="Interview setup successful",
            questions_count=len(questions),
            questions_preview=questions_preview
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Setup failed: {str(e)}")

@app.get("/api/interview/questions/{session_id}", response_model=QuestionResponse, tags=["Interview"])
async def get_next_question(session_id: str):
    """Get next question"""
    try:
        session = get_session(session_id)
        
        current_idx = session['current_question']
        questions = session['questions']
        
        if current_idx >= len(questions):
            raise HTTPException(status_code=400, detail="All questions completed")
        
        question = questions[current_idx]
        
        return QuestionResponse(
            question_number=current_idx + 1,
            total_questions=len(questions),
            question=question['question'],
            difficulty=question['difficulty']
        )
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/interview/answer", response_model=AnswerAnalysisResponse, tags=["Interview"])
async def submit_answer(answer_request: AnswerRequest):
    """Submit answer and get feedback"""
    try:
        session = get_session(answer_request.session_id)
        
        question_idx = answer_request.question_number - 1
        if question_idx >= len(session['questions']):
            raise HTTPException(status_code=400, detail="Invalid question number")
        
        question_data = session['questions'][question_idx]
        
        # Analyze
        analysis = interview_agent.analyze_answer(
            question=question_data['question'],
            answer=answer_request.answer_text,
            difficulty=question_data['difficulty'],
            resume_context=session['resume_text'],
            jd_context=session['jd_text']
        )
        
        # Speech metrics
        speech_metrics = interview_agent.calculate_speech_metrics(
            answer_request.answer_text,
            answer_request.duration_seconds
        )
        
        # Store
        session['answers'].append({
            'question_number': answer_request.question_number,
            'question': question_data['question'],
            'difficulty': question_data['difficulty'],
            'answer': answer_request.answer_text,
            'analysis': analysis,
            'speech_metrics': speech_metrics,
            'duration': answer_request.duration_seconds
        })
        
        # Move to next
        session['current_question'] = answer_request.question_number
        
        return AnswerAnalysisResponse(
            question_number=answer_request.question_number,
            analysis=analysis,
            speech_metrics=speech_metrics,
            feedback=analysis.get('feedback', 'Answer received')
        )
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/interview/status/{session_id}", response_model=SessionStatus, tags=["Interview"])
async def get_session_status(session_id: str):
    """Get session status"""
    try:
        session = get_session(session_id)
        
        return SessionStatus(
            session_id=session_id,
            candidate_name=session['candidate_name'],
            position=session['position'],
            total_questions=len(session['questions']),
            answered_questions=len(session['answers']),
            status=session['status']
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/interview/report/{session_id}", tags=["Interview"])
async def get_interview_report(session_id: str, format: str = "json"):
    """Generate final report"""
    try:
        session = get_session(session_id)
        
        if len(session['answers']) == 0:
            raise HTTPException(status_code=400, detail="No answers submitted")
        
        # Prepare data
        interview_data = {
            'candidate_name': session['candidate_name'],
            'position': session['position'],
            'date': session['created_at'],
            'questions_and_answers': session['answers']
        }
        
        # Generate report
        report = feedback_gen.generate_final_report(interview_data)
        
        if format == "file":
            report_filename = f"interview_report_{session_id}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
            report_path = REPORTS_DIR / report_filename
            
            with open(report_path, 'w') as f:
                json.dump(report, f, indent=2)
            
            return FileResponse(
                path=report_path,
                filename=report_filename,
                media_type='application/json'
            )
        
        return JSONResponse(content=report)
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/interview/transcribe", tags=["Audio"])
async def transcribe_audio(
    audio: UploadFile = File(...),
    session_id: str = Form(...)
):
    """Transcribe audio to text"""
    try:
        get_session(session_id)
        
        audio_path = save_uploaded_file(audio, AUDIO_DIR)
        
        transcription = stt.transcribe(str(audio_path))
        
        os.remove(audio_path)
        
        if not transcription:
            raise HTTPException(status_code=400, detail="Could not transcribe")
        
        return {
            "transcription": transcription,
            "word_count": len(transcription.split())
        }
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.delete("/api/interview/session/{session_id}", tags=["Interview"])
async def end_session(session_id: str):
    """End session"""
    try:
        session = get_session(session_id)
        session['status'] = 'completed'
        
        return {
            "message": "Session ended",
            "session_id": session_id,
            "total_questions": len(session['questions']),
            "answered_questions": len(session['answers'])
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/sessions", tags=["Session Management"])
async def list_sessions():
    """List all sessions"""
    active_sessions = [
        {
            "session_id": sid,
            "candidate_name": data['candidate_name'],
            "position": data['position'],
            "status": data['status'],
            "created_at": data['created_at'],
            "progress": f"{len(data['answers'])}/{len(data['questions'])}"
        }
        for sid, data in sessions.items()
    ]
    
    return {
        "total_sessions": len(active_sessions),
        "sessions": active_sessions
    }

# ===========================
# Startup/Shutdown
# ===========================

@app.on_event("startup")
async def startup_event():
    print("🚀 AI Mock Interview System API Started")
    print(f"📁 Upload: {UPLOAD_DIR}")
    print(f"📊 Reports: {REPORTS_DIR}")
    print(f"🎤 Audio: {AUDIO_DIR}")

@app.on_event("shutdown")
async def shutdown_event():
    print("🛑 Shutting down API")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("app:app", host="0.0.0.0", port=8000, reload=True)
