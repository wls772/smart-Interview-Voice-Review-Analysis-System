from pydantic import BaseModel
from typing import List, Optional

class TranscriptSegment(BaseModel):
    speaker: str
    content: str
    start_time: float
    end_time: float

class QAItem(BaseModel):
    question: str
    answer: str
    question_time: float
    answer_time: float

class ReferenceAnswer(BaseModel):
    question: str
    reference: str
    keywords: List[str]

class AnalysisResult(BaseModel):
    fluency_score: float
    content_score: float
    structure_score: float
    suggestions: List[str]

class AnalysisResponse(BaseModel):
    interview_id: int
    status: str
    message: str

class InterviewDetail(BaseModel):
    id: int
    audio_filename: str
    status: str
    created_at: str
    report_content: Optional[str] = None
    fluency_score: Optional[float] = None
    content_score: Optional[float] = None
    structure_score: Optional[float] = None
    transcriptions: List[TranscriptSegment] = []
    qa_pairs: List[QAItem] = []
    reference_answers: List[ReferenceAnswer] = []
