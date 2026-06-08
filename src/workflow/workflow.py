from langgraph.graph import StateGraph, END
from langchain.schema import Document
from .state import AnalysisState
from .nodes import (
    AudioSplitNode,
    ASRTranscriptionNode,
    QAExtractionNode,
    ReferenceAnswerNode,
    AnalysisNode,
    ReportGenerationNode
)

class InterviewAnalysisWorkflow:
    def __init__(self, openai_api_key: str):
        self.openai_api_key = openai_api_key
        self.graph = self._build_graph()
    
    def _build_graph(self) -> StateGraph:
        workflow = StateGraph(AnalysisState)
        
        audio_split = AudioSplitNode()
        asr_transcription = ASRTranscriptionNode(self.openai_api_key)
        qa_extraction = QAExtractionNode(self.openai_api_key)
        reference_generation = ReferenceAnswerNode(self.openai_api_key)
        analysis = AnalysisNode(self.openai_api_key)
        report_generation = ReportGenerationNode(self.openai_api_key)
        
        workflow.add_node("audio_split", audio_split)
        workflow.add_node("asr_transcription", asr_transcription)
        workflow.add_node("qa_extraction", qa_extraction)
        workflow.add_node("reference_generation", reference_generation)
        workflow.add_node("analysis", analysis)
        workflow.add_node("report_generation", report_generation)
        
        workflow.set_entry_point("audio_split")
        
        workflow.add_edge("audio_split", "asr_transcription")
        workflow.add_edge("asr_transcription", "qa_extraction")
        workflow.add_edge("qa_extraction", "reference_generation")
        workflow.add_edge("reference_generation", "analysis")
        workflow.add_edge("analysis", "report_generation")
        workflow.add_edge("report_generation", END)
        
        return workflow.compile()
    
    def run(self, audio_file_path: str) -> AnalysisState:
        initial_state = AnalysisState(audio_file_path=audio_file_path)
        result = self.graph.invoke(initial_state)
        return result
    
    async def arun(self, audio_file_path: str) -> AnalysisState:
        initial_state = AnalysisState(audio_file_path=audio_file_path)
        result = await self.graph.ainvoke(initial_state)
        return result
