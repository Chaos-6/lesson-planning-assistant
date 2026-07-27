from fastapi import FastAPI, HTTPException, Header
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from pydantic import BaseModel
from typing import Optional, List
import sqlite3
import json
import os
import time
import uuid
from anthropic import Anthropic
from docx import Document
from docx.shared import Inches, Pt
from docx.enum.text import WD_ALIGN_PARAGRAPH

# ============================================
# INITIALIZE FASTAPI APP
# ============================================
app = FastAPI(title="Lesson Planning Assistant API")

# Enable CORS (allows frontend to call backend)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],  # React default port
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize Claude API client
# Get API key from environment variable
api_key = os.environ.get("ANTHROPIC_API_KEY")

# Initialize Claude API client
api_key = os.environ.get("ANTHROPIC_API_KEY")

if not api_key:
    raise ValueError(
        "ANTHROPIC_API_KEY environment variable not set!\n"
        "Please set it with: export ANTHROPIC_API_KEY='your-key-here'"
    )

print(f"✓ API Key loaded: {api_key[:20]}...")
anthropic_client = Anthropic(api_key=api_key)

# ============================================
# PYDANTIC MODELS (Request/Response schemas)
# ============================================

class LoginRequest(BaseModel):
    username: str
    password: str

class LoginResponse(BaseModel):
    token: str
    user: dict

class GenerateLessonRequest(BaseModel):
    grade_level: str
    subject: str
    standard_code: str
    learning_objective: str
    duration: int
    student_context: Optional[str] = "General education classroom"
    resources: Optional[List[str]] = ["Standard classroom materials"]
    template: Optional[str] = None

class SaveLessonRequest(BaseModel):
    grade_level: str
    subject: str
    standard_code: str
    learning_objective: str
    duration: int
    lesson_content: str

# ============================================
# DATABASE HELPER FUNCTIONS
# ============================================

def get_db_connection():
    """Create a database connection"""
    conn = sqlite3.connect('database.db')
    conn.row_factory = sqlite3.Row  # Returns rows as dictionaries
    return conn

def get_user_by_username(username: str):
    """Fetch user from database"""
    conn = get_db_connection()
    user = conn.execute('SELECT * FROM users WHERE username = ?', (username,)).fetchone()
    conn.close()
    return dict(user) if user else None

def get_standard_by_code(code: str):
    """Fetch standard from JSON file"""
    with open('standards_db.json', 'r') as f:
        data = json.load(f)
    
    for standard in data['standards']:
        if standard['code'] == code:
            return standard
    return None

def get_template_prompt_addition(template_name: str):
    """Fetch template prompt addition from database"""
    if not template_name:
        return ""
    
    conn = get_db_connection()
    template = conn.execute('SELECT prompt_addition FROM templates WHERE name = ?', (template_name,)).fetchone()
    conn.close()
    
    return template['prompt_addition'] if template else ""

# ============================================
# CLAUDE API INTEGRATION
# ============================================

# Static system prompt shared by every lesson-generation request. Kept free
# of any per-request values (grade, subject, duration, etc.) so it forms a
# stable prefix that Anthropic can cache — see the cache_control marker on
# the `system` block in generate_lesson_with_claude(). The per-request
# prompt built by build_lesson_prompt() is NOT cached, since its content
# differs on every call.
SYSTEM_PROMPT = """You are an expert curriculum designer and instructional coach with over a decade of classroom teaching experience across multiple grade levels and subjects. You create complete, standards-aligned, developmentally appropriate lesson plans that classroom teachers can use immediately with minimal modification.

When writing lesson plans:
- Follow the exact output format and section headers specified in the user's request.
- Ensure all time allocations sum exactly to the total lesson duration provided.
- Make differentiation strategies specific and actionable, not generic placeholders.
- Assume only realistic, typical classroom materials and resources are available.
- Write in a clear, professional tone appropriate for sharing with fellow educators or administrators."""

def build_lesson_prompt(context: dict) -> str:
    """Build the prompt for Claude API"""
    standard = get_standard_by_code(context['standard_code'])
    if not standard:
        raise ValueError(f"Standard {context['standard_code']} not found")
    
    template_addition = get_template_prompt_addition(context.get('template'))
    
    return f"""You are an experienced {context['grade_level']}th grade {context['subject']} teacher with 10+ years of experience.

CREATE A COMPLETE {context['duration']}-MINUTE LESSON PLAN

LEARNING STANDARD:
{context['standard_code']}: {standard['description']}

LEARNING OBJECTIVE:
{context['learning_objective']}

STUDENT CONTEXT:
{context.get('student_context', 'General education classroom')}

AVAILABLE RESOURCES:
{', '.join(context.get('resources', ['Standard classroom materials']))}

{template_addition}

REQUIRED OUTPUT FORMAT:

LEARNING OBJECTIVE:
[Student-friendly, measurable objective]

MATERIALS NEEDED:
- Item 1
- Item 2
- Item 3

LESSON SEQUENCE:

Warm-Up/Hook ({int(context['duration'] * 0.10)} minutes):
[Engaging opening activity]

Direct Instruction/Modeling ({int(context['duration'] * 0.25)} minutes):
[Teacher demonstration and explanation]

Guided Practice ({int(context['duration'] * 0.30)} minutes):
[Teacher and students work together]

Independent Practice ({int(context['duration'] * 0.25)} minutes):
[Students apply learning independently]

Closure/Assessment ({int(context['duration'] * 0.10)} minutes):
[Quick check for understanding]

FORMATIVE ASSESSMENT STRATEGY:
[Specific strategy to check if students learned]

DIFFERENTIATION:

For Struggling Learners:
- Strategy 1
- Strategy 2

For Advanced Learners:
- Challenge 1
- Challenge 2

For ELL Students:
- Support 1
- Support 2

EXTENSION ACTIVITY:
[Meaningful activity for early finishers]

TEACHER NOTES:
[Common misconceptions, discussion prompts, management tips]

STUDENT WORKSHEET:
[1-page worksheet with 5-8 problems, clear instructions]

CRITICAL REQUIREMENTS:
1. Time allocations MUST sum to exactly {context['duration']} minutes
2. Activities must be age-appropriate for grade {context['grade_level']}
3. Differentiation must be specific (not generic)
4. Materials must be realistic for a typical classroom"""

async def generate_lesson_with_claude(lesson_context: dict) -> dict:
    """Call Claude API to generate lesson plan"""
    prompt = build_lesson_prompt(lesson_context)
    
    try:
        start_time = time.time()
        
        # Try multiple models in order of preference
        models_to_try = [
            "claude-3-5-sonnet-20241022",  # Most common
            "claude-3-sonnet-20240229",     # Fallback 1
            "claude-3-haiku-20240307"       # Fallback 2 (fastest)
        ]
        
        last_error = None
        for model in models_to_try:
            try:
                print(f"Trying model: {model}")
                response = anthropic_client.messages.create(
                    model=model,
                    max_tokens=4000,
                    temperature=0.7,
                    system=[
                        {
                            "type": "text",
                            "text": SYSTEM_PROMPT,
                            "cache_control": {"type": "ephemeral"},
                        }
                    ],
                    messages=[{"role": "user", "content": prompt}]
                )
                
                generation_time = time.time() - start_time
                lesson_text = response.content[0].text
                
                print(f"✓ Success with model: {model}")
                
                return {
                    "lesson_text": lesson_text,
                    "generation_time_seconds": round(generation_time, 2)
                }
            except Exception as e:
                last_error = e
                print(f"✗ Failed with {model}: {str(e)}")
                continue
        
        # If all models failed
        raise last_error
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Claude API error: {str(e)}")

# ============================================
# DOCX EXPORT FUNCTION
# ============================================

def create_lesson_docx(lesson_data: dict, filename: str):
    """Create a Word document from lesson data"""
    doc = Document()
    
    # Title
    title = doc.add_heading('Lesson Plan', 0)
    title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    
    # Add the lesson content
    doc.add_paragraph(lesson_data.get('lesson_text', 'No content available'))
    
    # Add metadata at the end
    doc.add_page_break()
    doc.add_heading('Lesson Metadata', 2)
    doc.add_paragraph(f"Grade Level: {lesson_data.get('grade_level', 'N/A')}")
    doc.add_paragraph(f"Subject: {lesson_data.get('subject', 'N/A')}")
    doc.add_paragraph(f"Standard: {lesson_data.get('standard_code', 'N/A')}")
    doc.add_paragraph(f"Duration: {lesson_data.get('duration', 'N/A')} minutes")
    doc.add_paragraph(f"Generated: {lesson_data.get('created_at', 'N/A')}")
    
    # Save document
    doc.save(filename)

# ============================================
# API ENDPOINTS
# ============================================

@app.get("/")
async def root():
    """Health check endpoint"""
    return {"status": "Lesson Planning Assistant API is running"}

# ============================================
# ENDPOINT 1: LOGIN
# ============================================
@app.post("/api/login", response_model=LoginResponse)
async def login(request: LoginRequest):
    """Authenticate user and return token"""
    user = get_user_by_username(request.username)
    
    if not user:
        raise HTTPException(status_code=401, detail="Invalid username or password")
    
    if user['password'] != request.password:
        raise HTTPException(status_code=401, detail="Invalid username or password")
    
    # Create simple token (in production, use JWT)
    token = f"simple_token_{user['username']}"
    
    return LoginResponse(
        token=token,
        user={
            "id": user['id'],
            "username": user['username'],
            "display_name": user['display_name'],
            "grade_level": user['grade_level'],
            "subject": user['subject']
        }
    )

# ============================================
# ENDPOINT 2: GET STANDARDS
# ============================================
@app.get("/api/standards")
async def get_standards(grade: Optional[str] = None, subject: Optional[str] = None):
    """Retrieve standards with optional filtering"""
    with open('standards_db.json', 'r') as f:
        data = json.load(f)
    
    standards = data['standards']
    
    # Filter by grade if provided
    if grade:
        standards = [s for s in standards if s['grade'] == grade]
    
    # Filter by subject if provided
    if subject:
        standards = [s for s in standards if s['subject'] == subject]
    
    return {
        "standards": standards,
        "count": len(standards)
    }

# ============================================
# ENDPOINT 3: GENERATE LESSON
# ============================================
@app.post("/api/generate_lesson")
async def generate_lesson(request: GenerateLessonRequest, authorization: Optional[str] = Header(None)):
    """Generate lesson plan using Claude API"""
    
    # Simple token validation
    if not authorization or not authorization.startswith("simple_token_"):
        raise HTTPException(status_code=401, detail="Unauthorized")
    
    lesson_context = request.dict()
    
    # Generate lesson with Claude
    result = await generate_lesson_with_claude(lesson_context)
    
    # Create unique lesson ID
    lesson_id = str(uuid.uuid4())
    
    return {
        "lesson_id": lesson_id,
        "lesson_plan": {
            "lesson_text": result['lesson_text'],
            "grade_level": request.grade_level,
            "subject": request.subject,
            "standard_code": request.standard_code,
            "duration": request.duration
        },
        "generation_time_seconds": result['generation_time_seconds']
    }

# ============================================
# ENDPOINT 4: SAVE LESSON
# ============================================
@app.post("/api/save_lesson")
async def save_lesson(request: SaveLessonRequest, authorization: Optional[str] = Header(None)):
    """Save lesson to database"""
    
    if not authorization or not authorization.startswith("simple_token_"):
        raise HTTPException(status_code=401, detail="Unauthorized")
    
    # Extract username from token
    username = authorization.replace("simple_token_", "")
    user = get_user_by_username(username)
    
    if not user:
        raise HTTPException(status_code=401, detail="User not found")
    
    conn = get_db_connection()
    cursor = conn.cursor()
    
    cursor.execute('''
        INSERT INTO lessons (user_id, grade_level, subject, standard_code, learning_objective, duration, lesson_content)
        VALUES (?, ?, ?, ?, ?, ?, ?)
    ''', (
        user['id'],
        request.grade_level,
        request.subject,
        request.standard_code,
        request.learning_objective,
        request.duration,
        request.lesson_content
    ))
    
    conn.commit()
    lesson_id = cursor.lastrowid
    conn.close()
    
    return {
        "message": "Lesson saved successfully",
        "lesson_id": lesson_id
    }

# ============================================
# ENDPOINT 5: GET MY LESSONS
# ============================================
@app.get("/api/my_lessons")
async def get_my_lessons(authorization: Optional[str] = Header(None)):
    """Retrieve user's saved lessons"""
    
    if not authorization or not authorization.startswith("simple_token_"):
        raise HTTPException(status_code=401, detail="Unauthorized")
    
    username = authorization.replace("simple_token_", "")
    user = get_user_by_username(username)
    
    if not user:
        raise HTTPException(status_code=401, detail="User not found")
    
    conn = get_db_connection()
    lessons = conn.execute(
        'SELECT * FROM lessons WHERE user_id = ? ORDER BY created_at DESC',
        (user['id'],)
    ).fetchall()
    conn.close()
    
    return {
        "lessons": [dict(lesson) for lesson in lessons],
        "count": len(lessons)
    }

# ============================================
# ENDPOINT 6: EXPORT DOCX
# ============================================
@app.get("/api/export_docx/{lesson_id}")
async def export_docx(lesson_id: int, authorization: Optional[str] = Header(None)):
    """Export lesson to DOCX format"""
    
    if not authorization or not authorization.startswith("simple_token_"):
        raise HTTPException(status_code=401, detail="Unauthorized")
    
    username = authorization.replace("simple_token_", "")
    user = get_user_by_username(username)
    
    if not user:
        raise HTTPException(status_code=401, detail="User not found")
    
    # Fetch lesson from database
    conn = get_db_connection()
    lesson = conn.execute(
        'SELECT * FROM lessons WHERE id = ? AND user_id = ?',
        (lesson_id, user['id'])
    ).fetchone()
    conn.close()
    
    if not lesson:
        raise HTTPException(status_code=404, detail="Lesson not found")
    
    # Create DOCX file
    filename = f"lesson_{lesson_id}.docx"
    lesson_data = dict(lesson)
    create_lesson_docx(lesson_data, filename)
    
    return FileResponse(
        filename,
        media_type="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
        filename=f"lesson_plan_{lesson['grade_level']}_{lesson['subject']}.docx"
    )

# ============================================
# RUN SERVER
# ============================================
if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)