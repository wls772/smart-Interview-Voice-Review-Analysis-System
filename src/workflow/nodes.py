import os
import json
import re
from typing import Dict, Any, List
from pydub import AudioSegment
from langchain.chat_models import ChatOpenAI
from langchain.prompts import ChatPromptTemplate
from langchain.schema import StrOutputParser
from .state import AnalysisState, TranscriptSegment, QAItem, ReferenceAnswer, AnalysisResult

class AudioSplitNode:
    def __init__(self):
        self.chunk_duration = 60000
    
    def __call__(self, state: AnalysisState) -> Dict[str, Any]:
        try:
            audio = AudioSegment.from_file(state.audio_file_path)
            chunks = []
            for i, start in enumerate(range(0, len(audio), self.chunk_duration)):
                chunk = audio[start:start + self.chunk_duration]
                chunk_path = f"{state.audio_file_path}_chunk_{i}.wav"
                chunk.export(chunk_path, format="wav")
                chunks.append({
                    "index": i,
                    "path": chunk_path,
                    "start_time": start / 1000,
                    "end_time": min(start + self.chunk_duration, len(audio)) / 1000
                })
            return {"audio_segments": chunks, "current_step": "audio_split"}
        except Exception as e:
            return {"error_message": f"音频切分失败: {str(e)}", "current_step": "error"}

class ASRTranscriptionNode:
    def __init__(self, openai_api_key: str):
        self.llm = ChatOpenAI(model="gpt-4", api_key=openai_api_key, temperature=0)
    
    def __call__(self, state: AnalysisState) -> Dict[str, Any]:
        try:
            transcripts = []
            for segment in state.audio_segments:
                prompt = ChatPromptTemplate.from_messages([
                    ("system", "你是一个专业的语音转写助手。请将语音内容准确转写成文字，区分说话者，并保留时间戳信息。"),
                    ("human", "请转写以下语音片段内容：{audio_info}")
                ])
                
                chain = prompt | self.llm | StrOutputParser()
                result = chain.invoke({"audio_info": f"语音片段 {segment['index']}, 时间范围: {segment['start_time']}-{segment['end_time']}秒"})
                
                segments = self._parse_transcript(result, segment["start_time"])
                transcripts.extend(segments)
                
                os.remove(segment["path"])
            
            return {"transcripts": transcripts, "current_step": "asr_transcription"}
        except Exception as e:
            return {"error_message": f"ASR转写失败: {str(e)}", "current_step": "error"}
    
    def _parse_transcript(self, text: str, base_time: float) -> List[TranscriptSegment]:
        segments = []
        lines = text.split("\n")
        current_speaker = "未知"
        
        for line in lines:
            speaker_match = re.match(r"(面试官|应聘者|Speaker\d+|说话者\d+):", line)
            if speaker_match:
                current_speaker = speaker_match.group(1)
                content = line[len(speaker_match.group(0)):].strip()
            else:
                content = line.strip()
            
            if content:
                segments.append(TranscriptSegment(
                    start_time=base_time,
                    end_time=base_time + 10,
                    speaker=current_speaker,
                    content=content
                ))
        
        return segments

class QAExtractionNode:
    def __init__(self, openai_api_key: str):
        self.llm = ChatOpenAI(model="gpt-4", api_key=openai_api_key, temperature=0)
    
    def __call__(self, state: AnalysisState) -> Dict[str, Any]:
        try:
            all_text = "\n".join([f"{t.speaker}: {t.content}" for t in state.transcripts])
            
            prompt = ChatPromptTemplate.from_messages([
                ("system", "你是一个专业的面试分析助手。请从面试对话中提取问题和回答对。"),
                ("human", "请从以下面试对话中提取问答对，格式为JSON数组：\n{dialogue}")
            ])
            
            chain = prompt | self.llm | StrOutputParser()
            result = chain.invoke({"dialogue": all_text})
            
            qa_data = json.loads(result)
            qa_pairs = [QAItem(**item) for item in qa_data]
            
            return {"qa_pairs": qa_pairs, "current_step": "qa_extraction"}
        except Exception as e:
            return {"error_message": f"问答提取失败: {str(e)}", "current_step": "error"}

class ReferenceAnswerNode:
    def __init__(self, openai_api_key: str):
        self.llm = ChatOpenAI(model="gpt-4", api_key=openai_api_key, temperature=0.7)
    
    def __call__(self, state: AnalysisState) -> Dict[str, Any]:
        try:
            references = []
            for qa in state.qa_pairs:
                prompt = ChatPromptTemplate.from_messages([
                    ("system", "你是一个资深的技术面试官和职业指导专家。请针对面试问题提供专业的参考回答。"),
                    ("human", "针对以下面试问题，提供一个优秀的参考回答，并列出关键知识点：\n问题：{question}")
                ])
                
                chain = prompt | self.llm | StrOutputParser()
                result = chain.invoke({"question": qa.question})
                
                parts = result.split("关键知识点：")
                reference = parts[0].strip()
                keywords = [k.strip() for k in parts[1].split("、")] if len(parts) > 1 else []
                
                references.append(ReferenceAnswer(
                    question=qa.question,
                    reference=reference,
                    keywords=keywords
                ))
            
            return {"reference_answers": references, "current_step": "reference_generation"}
        except Exception as e:
            return {"error_message": f"参考答案生成失败: {str(e)}", "current_step": "error"}

class AnalysisNode:
    def __init__(self, openai_api_key: str):
        self.llm = ChatOpenAI(model="gpt-4", api_key=openai_api_key, temperature=0.7)
    
    def __call__(self, state: AnalysisState) -> Dict[str, Any]:
        try:
            qa_text = "\n".join([f"问题: {qa.question}\n回答: {qa.answer}" for qa in state.qa_pairs])
            ref_text = "\n".join([f"问题: {ref.question}\n参考: {ref.reference}" for ref in state.reference_answers])
            
            prompt = ChatPromptTemplate.from_messages([
                ("system", "你是一个专业的面试评估专家。请从流利度、内容质量、结构完整性三个维度评估面试表现。"),
                ("human", "请分析以下面试表现：\n\n面试问答：\n{qa_text}\n\n参考回答：\n{ref_text}\n\n请输出JSON格式的分析结果，包含fluency_score(0-100)、content_score(0-100)、structure_score(0-100)和suggestions数组。")
            ])
            
            chain = prompt | self.llm | StrOutputParser()
            result = chain.invoke({"qa_text": qa_text, "ref_text": ref_text})
            
            analysis_data = json.loads(result)
            analysis_result = AnalysisResult(**analysis_data)
            
            return {"analysis_results": analysis_result, "current_step": "analysis"}
        except Exception as e:
            return {"error_message": f"分析失败: {str(e)}", "current_step": "error"}

class ReportGenerationNode:
    def __init__(self, openai_api_key: str):
        self.llm = ChatOpenAI(model="gpt-4", api_key=openai_api_key, temperature=0.7)
    
    def __call__(self, state: AnalysisState) -> Dict[str, Any]:
        try:
            prompt = ChatPromptTemplate.from_messages([
                ("system", "你是一个专业的面试报告撰写专家。请根据分析结果生成结构化的面试复盘报告。"),
                ("human", "请根据以下分析结果生成一份详细的面试复盘报告：\n\n问答对：\n{qa_text}\n\n参考回答：\n{ref_text}\n\n分析结果：\n流利度: {fluency}\n内容质量: {content}\n结构完整性: {structure}\n建议: {suggestions}")
            ])
            
            qa_text = "\n".join([f"Q: {qa.question}\nA: {qa.answer}" for qa in state.qa_pairs])
            ref_text = "\n".join([f"Q: {ref.question}\n参考: {ref.reference}" for ref in state.reference_answers])
            
            chain = prompt | self.llm | StrOutputParser()
            result = chain.invoke({
                "qa_text": qa_text,
                "ref_text": ref_text,
                "fluency": state.analysis_results.fluency_score,
                "content": state.analysis_results.content_score,
                "structure": state.analysis_results.structure_score,
                "suggestions": "\n".join(state.analysis_results.suggestions)
            })
            
            return {"report_content": result, "current_step": "report_generation"}
        except Exception as e:
            return {"error_message": f"报告生成失败: {str(e)}", "current_step": "error"}
