from fastapi import FastAPI, File, UploadFile, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
import os
import asyncio
from ..workflow.workflow import InterviewAnalysisWorkflow
from ..models.database import DatabaseManager
from dotenv import load_dotenv

load_dotenv()

app = FastAPI(title="智能面试语音复盘系统", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

UPLOAD_DIR = "uploads"
os.makedirs(UPLOAD_DIR, exist_ok=True)

db_manager = DatabaseManager()
openai_api_key = os.getenv("OPENAI_API_KEY", "")

class AnalysisResponse(BaseModel):
    interview_id: int
    status: str
    message: str

class InterviewDetailResponse(BaseModel):
    id: int
    audio_filename: str
    status: str
    created_at: str
    report_content: str = None
    fluency_score: float = None
    content_score: float = None
    structure_score: float = None

async def process_audio_task(audio_path: str, record_id: int):
    try:
        workflow = InterviewAnalysisWorkflow(openai_api_key)
        result = await workflow.arun(audio_path)
        
        if result.error_message:
            db_manager.update_status(record_id, "failed")
            return
        
        db_manager.update_status(record_id, "processing")
        
        db_manager.add_transcriptions(record_id, [
            {"speaker": t.speaker, "content": t.content, "start_time": t.start_time, "end_time": t.end_time}
            for t in result.transcripts
        ])
        
        db_manager.add_qa_pairs(record_id, [
            {"question": qa.question, "answer": qa.answer, "question_time": qa.question_time, "answer_time": qa.answer_time}
            for qa in result.qa_pairs
        ])
        
        db_manager.add_analysis_result(record_id, {
            "fluency_score": result.analysis_results.fluency_score,
            "content_score": result.analysis_results.content_score,
            "structure_score": result.analysis_results.structure_score,
            "suggestions": result.analysis_results.suggestions
        })
        
        if result.report_content:
            db_manager.add_report(record_id, result.report_content)
        
        db_manager.update_status(record_id, "completed")
        
    except Exception as e:
        db_manager.update_status(record_id, "failed")

@app.post("/api/upload", response_model=AnalysisResponse)
async def upload_audio(file: UploadFile = File(...), background_tasks: BackgroundTasks = None):
    file_path = os.path.join(UPLOAD_DIR, file.filename)
    with open(file_path, "wb") as buffer:
        buffer.write(await file.read())
    
    record = db_manager.add_interview_record(file.filename, file_path)
    
    if background_tasks:
        background_tasks.add_task(process_audio_task, file_path, record.id)
    
    return {"interview_id": record.id, "status": "processing", "message": "文件上传成功，正在分析中"}

@app.get("/api/interviews")
async def get_interviews():
    records = db_manager.get_all_interviews()
    return [{
        "id": r.id,
        "audio_filename": r.audio_filename,
        "status": r.status,
        "created_at": r.created_at.isoformat()
    } for r in records]

@app.get("/api/interview/{interview_id}", response_model=InterviewDetailResponse)
async def get_interview_detail(interview_id: int):
    record = db_manager.get_interview_by_id(interview_id)
    if not record:
        return {"error": "面试记录不存在"}
    
    response = {
        "id": record.id,
        "audio_filename": record.audio_filename,
        "status": record.status,
        "created_at": record.created_at.isoformat()
    }
    
    if record.analysis:
        response["fluency_score"] = record.analysis.fluency_score
        response["content_score"] = record.analysis.content_score
        response["structure_score"] = record.analysis.structure_score
    
    if record.report:
        response["report_content"] = record.report.content
    
    return response

@app.delete("/api/interview/{interview_id}")
async def delete_interview(interview_id: int):
    record = db_manager.get_interview_by_id(interview_id)
    if not record:
        return {"error": "面试记录不存在"}
    
    if os.path.exists(record.audio_path):
        os.remove(record.audio_path)
    
    db_manager.delete_interview(interview_id)
    return {"message": "删除成功"}

@app.get("/api/health")
async def health_check():
    return {"status": "ok"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
