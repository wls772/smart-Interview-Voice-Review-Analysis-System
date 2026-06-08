from typing import List, Dict, Optional, Any
from langchain_core.documents import Document
from pydantic import BaseModel, Field

class TranscriptSegment(BaseModel):
    start_time: float = Field(description="语音片段开始时间（秒）")
    end_time: float = Field(description="语音片段结束时间（秒）")
    speaker: str = Field(description="说话者标识")
    content: str = Field(description="转写文本内容")

class QAItem(BaseModel):
    question: str = Field(description="问题内容")
    answer: str = Field(description="回答内容")
    question_time: float = Field(description="问题出现时间")
    answer_time: float = Field(description="回答出现时间")

class ReferenceAnswer(BaseModel):
    question: str = Field(description="原始问题")
    reference: str = Field(description="参考回答")
    keywords: List[str] = Field(description="关键词列表")

class AnalysisResult(BaseModel):
    fluency_score: float = Field(description="流利度评分")
    content_score: float = Field(description="内容质量评分")
    structure_score: float = Field(description="结构完整性评分")
    suggestions: List[str] = Field(description="改进建议")

class AnalysisState(BaseModel):
    audio_file_path: Optional[str] = Field(default=None, description="音频文件路径")
    audio_segments: List[Dict[str, Any]] = Field(default_factory=list, description="切分后的语音片段")
    transcripts: List[TranscriptSegment] = Field(default_factory=list, description="ASR转写结果")
    qa_pairs: List[QAItem] = Field(default_factory=list, description="提取的问答对")
    reference_answers: List[ReferenceAnswer] = Field(default_factory=list, description="生成的参考答案")
    analysis_results: AnalysisResult = Field(default_factory=lambda: AnalysisResult(
        fluency_score=0.0,
        content_score=0.0,
        structure_score=0.0,
        suggestions=[]
    ), description="分析结果")
    report_content: Optional[str] = Field(default=None, description="最终报告内容")
    current_step: str = Field(default="start", description="当前处理步骤")
    error_message: Optional[str] = Field(default=None, description="错误信息")
    
    class Config:
        arbitrary_types_allowed = True
