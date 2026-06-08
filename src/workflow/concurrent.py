import asyncio
from multiprocessing import Pool, Manager
from typing import List, Dict, Any
from .workflow import InterviewAnalysisWorkflow
from .state import AnalysisState

class ConcurrentWorkflowExecutor:
    def __init__(self, openai_api_key: str, max_workers: int = 4):
        self.openai_api_key = openai_api_key
        self.max_workers = max_workers
    
    def _process_single_audio(self, args: Dict[str, Any]) -> AnalysisState:
        audio_path, api_key = args["audio_path"], args["api_key"]
        workflow = InterviewAnalysisWorkflow(api_key)
        try:
            result = workflow.run(audio_path)
            return result
        except Exception as e:
            return AnalysisState(error_message=str(e))
    
    def execute_parallel(self, audio_paths: List[str]) -> List[AnalysisState]:
        with Pool(processes=self.max_workers) as pool:
            args = [{"audio_path": path, "api_key": self.openai_api_key} for path in audio_paths]
            results = pool.map(self._process_single_audio, args)
        return results
    
    async def execute_async(self, audio_path: str) -> AnalysisState:
        workflow = InterviewAnalysisWorkflow(self.openai_api_key)
        result = await workflow.arun(audio_path)
        return result
    
    async def execute_batch_async(self, audio_paths: List[str]) -> List[AnalysisState]:
        tasks = [self.execute_async(path) for path in audio_paths]
        results = await asyncio.gather(*tasks)
        return results
