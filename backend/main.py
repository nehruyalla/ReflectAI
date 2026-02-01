from fastapi import FastAPI, HTTPException, UploadFile, File
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import os
import shutil
import whisper
import tempfile
import logging
import sys
import random
from datetime import datetime

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    handlers=[
        logging.StreamHandler(sys.stdout)
    ]
)
logger = logging.getLogger(__name__)

# Local imports
try:
    from backend import db_manager, signals, ai_engine
except ImportError:
    # Handle running directly vs as methods
    import db_manager, signals, ai_engine

app = FastAPI()

# CORS configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], # Allow all for local dev convenience
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize DB
db_manager.init_db()

# --- Whisper Model Global ---
whisper_model = None

def get_whisper_model():
    """
    Lazily loads and returns the Whisper model instance.

    Returns:
        whisper.model.Whisper: The loaded Whisper model.
    """
    global whisper_model
    if whisper_model is None:
        logger.info("Loading Whisper model...")
        whisper_model = whisper.load_model("base")
    return whisper_model

# --- Schema ---
class EntryCreate(BaseModel):
    """
    Schema for creating a new journal entry.
    """
    content: str

class AnalyzeResponse(BaseModel):
    """
    Schema for the analysis response from the AI engine.
    """
    sentiment: float
    tags: list[str]
    reflection: str
    signals: dict

class ProfileUpdate(BaseModel):
    """
    Schema for updating user profile information.
    """
    name: str
    gender: str = None
    age: int = None
    relationship_status: str = None
    about: str = None

# --- API Endpoints ---

@app.get("/api/profile")
def get_profile():
    """
    Retrieves the current user's profile.

    Returns:
        dict: A dictionary containing profile data and an existence flag.
    """
    profile = db_manager.get_profile()
    if not profile:
        return {"exists": False}
    return {"exists": True, **profile}

@app.post("/api/profile")
def update_profile(data: ProfileUpdate):
    """
    Updates the user's profile with new data.

    Args:
        data (ProfileUpdate): The profile data to update.

    Returns:
        dict: The formatted profile data after update.
    """
    return db_manager.update_profile(
        name=data.name,
        gender=data.gender,
        age=data.age,
        relationship_status=data.relationship_status,
        about=data.about
    )

@app.get("/api/health")
def health():
    """
    Health check endpoint.

    Returns:
        dict: Status of the service.
    """
    return {"status": "ok"}

@app.get("/api/home")
def get_home_data():
    """
    Aggregates data for the Home Screen dashboard.
    
    Includes:
    1. Streak count.
    2. Environmental signals.
    3. Daily Question (deterministic based on day of year).
    4. Recent entry summaries.
    5. Journey/History data.

    Returns:
        dict: A composite dictionary of home screen data.
    """
    # 1. Streak
    streak = db_manager.get_streak()
    
    # 2. Signals (Weather, Date)
    env_signals = signals.get_env_signals()
    
    # 3. Question of the day
    questions = [
        "In the haste of your daily life, what are you not seeing?",
        "What is a small win you had today?",
        "What is draining your energy right now?",
        "Who did you connect with today?",
        "What are you grateful for right now?",
        "What is one thing you could have done better today?",
        "How are you feeling physically right now?",
        "What was the highlight of your day?",
        "What is a goal you are working towards?",
        "What made you smile today?",
        "What is a challenge you are currently facing?",
        "Who inspires you and why?",
        "What is a new thing you learned today?",
        "How did you take care of yourself today?",
        "What are you looking forward to tomorrow?",
        "What is a fear you want to overcome?",
        "How would you describe your current mood in one word?"
    ]
    # Simple deterministic selection based on day of year to keep it consistent for the day
    day_of_year = datetime.now().timetuple().tm_yday
    question = questions[day_of_year % len(questions)]
    
    # 4. Recent thoughts (Lite)
    recent_entries = db_manager.get_recent_entries_summary(limit=3)
    
    # 5. Journey Data
    journey_data = db_manager.get_recent_entries_journey(limit=7)
    
    return {
        "streak": streak,
        "signals": env_signals,
        "daily_question": question,
        "recent_entries": recent_entries,
        "journey": journey_data
    }

@app.post("/api/entries/analyze")
def analyze_entry(entry: EntryCreate):
    """
    Analyzes a journal entry using the AI engine.
    
    Process:
    1. Captures environmental signals.
    2. Fetches recent history context.
    3. Fetches user profile context.
    4. Sends combined context + entry to Local LLM.
    5. Stores result in DB.

    Args:
        entry (EntryCreate): The raw journal entry content.

    Returns:
        dict: The analysis result including tags, sentiment, and AI reflection.
    """
    # 1. Get Environmental Signals
    env_signals = signals.get_env_signals()
    context_str = f"Time: {env_signals['time_of_day']}, Phase: {env_signals['life_phase']}, Weather: {env_signals['weather']}. "
    
    # 2. Get Historical Context based on recent entries
    recent_entries = db_manager.get_entries(limit=5)
    history_summary = "Recent entries: " + "; ".join([f"[{e['date']}] {e['content'][:500]}..." for e in recent_entries])
    
    # 3. Get User Profile
    profile = db_manager.get_profile()
    profile_str = ""
    if profile:
        profile_str = f"USER PROFILE: Name: {profile['name']}, Age: {profile['age']}"
        if profile.get('gender'):
            profile_str += f", Gender: {profile['gender']}"
        if profile.get('relationship_status'):
            profile_str += f", Status: {profile['relationship_status']}"
        if profile.get('about'):
            profile_str += f", About: {profile['about']}"
    
    full_context = f"{context_str}\n{profile_str}\nHISTORY: {history_summary}"
    
    # 3. Call AI
    analysis = ai_engine.analyze_entry(entry.content, full_context)
    
    # 4. Save to DB
    db_manager.add_entry(
        content=entry.content,
        tags=analysis['tags'],
        sentiment=analysis['sentiment'],
        reflection=analysis['reflection'],
        title=analysis.get('title'),
        ai_summary=analysis.get('summary'),
        energy_level=analysis.get('energy'),
        stress_level=analysis.get('stress'),
        what_helped=analysis.get('what_helped'),
        entry_quote=analysis.get('quote')
    )
    
    # 5. Return result
    return {
        **analysis,
        "signals": env_signals
    }

@app.get("/api/entries/{entry_id}")
def get_entry(entry_id: int):
    """
    Fetches a single journal entry by ID.

    Args:
        entry_id (int): The ID of the entry to fetch.

    Returns:
        dict: The entry data.

    Raises:
        HTTPException: If the entry is not found.
    """
    entry = db_manager.get_entry(entry_id)
    if not entry:
        raise HTTPException(status_code=404, detail="Entry not found")
    return entry

@app.get("/api/entries")
def list_entries():
    """
    Lists all journal entries ordered by date descending.

    Returns:
        list[dict]: A list of all journal entries.
    """
    return db_manager.get_entries()

@app.get("/api/analytics/sentiment")
def sentiment_analytics():
    """
    Retrieves sentiment analytics data.

    Returns:
        list[dict]: Sentiment scores over time.
    """
    return db_manager.get_analytics_sentiment()

@app.get("/api/analytics/tags")
def tags_analytics():
    """
    Retrieves tag frequency analytics data.

    Returns:
        list[dict]: Top tags and their counts.
    """
    return db_manager.get_analytics_tags()

@app.get("/api/export/csv")
def export_csv():
    """
    Exports up to 1000 journal entries as a CSV file.

    Returns:
        StreamingResponse: A downloadable CSV file stream.
    """
    # Generate CSV string
    entries = db_manager.get_entries(limit=1000)
    import csv
    import io
    from fastapi.responses import StreamingResponse
    
    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(["id", "date", "content", "tags", "sentiment", "reflection"])
    
    for e in entries:
        writer.writerow([e['id'], e['date'], e['content'], str(e['tags']), e['sentiment'], e['reflection']])
        
    output.seek(0)
    return StreamingResponse(
        io.BytesIO(output.getvalue().encode()), 
        media_type="text/csv", 
        headers={"Content-Disposition": "attachment; filename=journal_export.csv"}
    )

@app.post("/api/transcribe")
async def transcribe_audio(file: UploadFile = File(...)):
    """
    Transcribes an uploaded audio file using Whisper.

    Args:
        file (UploadFile): The audio file to transcribe.

    Returns:
        dict: The transcribed text.

    Raises:
        HTTPException: If file is missing or transcription fails.
    """
    # Save temp file
    if not file:
        raise HTTPException(status_code=400, detail="No file received")
        
    try:
        # Create temp file
        with tempfile.NamedTemporaryFile(delete=False, suffix=".webm") as temp_audio:
            shutil.copyfileobj(file.file, temp_audio)
            temp_path = temp_audio.name
            
        # Transcribe
        model = get_whisper_model()
        result = model.transcribe(temp_path)
        text = result["text"]
        
        # Cleanup
        os.unlink(temp_path)
        
        return {"text": text.strip()}
        
    except Exception as e:
        logger.error(f"Transcription error: {e}")
        raise HTTPException(status_code=500, detail=str(e))

# Mount Static Files (Production Build)
# check if directory exists
frontend_dist = os.path.join(os.path.dirname(os.path.dirname(__file__)), "frontend", "dist")
if os.path.exists(frontend_dist):
    app.mount("/", StaticFiles(directory=frontend_dist, html=True), name="static")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
