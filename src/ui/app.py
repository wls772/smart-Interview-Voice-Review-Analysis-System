import streamlit as st
import requests
import time
import os

API_BASE_URL = os.getenv("API_BASE_URL", "http://localhost:8000")

def main():
    st.set_page_config(page_title="智能面试语音复盘系统", layout="wide")
    
    st.title("🎤 智能面试语音复盘与结构化分析系统")
    
    tabs = st.tabs(["上传音频", "分析列表", "报告详情"])
    
    with tabs[0]:
        st.subheader("上传面试录音")
        uploaded_file = st.file_uploader("选择音频文件", type=["mp3", "wav", "ogg", "flac"])
        
        if uploaded_file is not None:
            st.audio(uploaded_file, format="audio/wav")
            
            if st.button("开始分析"):
                with st.spinner("正在上传并分析..."):
                    files = {"file": uploaded_file}
                    response = requests.post(f"{API_BASE_URL}/api/upload", files=files)
                    
                    if response.status_code == 200:
                        result = response.json()
                        st.success(f"上传成功！面试ID: {result['interview_id']}")
                        st.info("分析任务已提交，您可以在分析列表中查看进度")
                    else:
                        st.error("上传失败，请重试")
    
    with tabs[1]:
        st.subheader("分析任务列表")
        
        try:
            response = requests.get(f"{API_BASE_URL}/api/interviews")
            if response.status_code == 200:
                interviews = response.json()
                
                if not interviews:
                    st.info("暂无分析任务，请先上传音频文件")
                else:
                    for interview in interviews:
                        with st.expander(f"📝 {interview['audio_filename']}"):
                            col1, col2, col3 = st.columns(3)
                            col1.write(f"**ID:** {interview['id']}")
                            col2.write(f"**状态:** {get_status_badge(interview['status'])}")
                            col3.write(f"**创建时间:** {interview['created_at']}")
                            
                            if interview['status'] == 'completed':
                                if st.button(f"查看报告", key=f"view_{interview['id']}"):
                                    st.session_state['selected_interview'] = interview['id']
                                    st.session_state['active_tab'] = 2
                            elif interview['status'] == 'processing':
                                st.info("正在分析中，请稍候...")
                            elif interview['status'] == 'failed':
                                st.error("分析失败，请重新上传")
                                
                            if st.button(f"删除", key=f"delete_{interview['id']}"):
                                delete_response = requests.delete(f"{API_BASE_URL}/api/interview/{interview['id']}")
                                if delete_response.status_code == 200:
                                    st.success("删除成功")
                                    time.sleep(1)
                                    st.rerun()
                                else:
                                    st.error("删除失败")
            else:
                st.error("获取列表失败")
        except requests.exceptions.ConnectionError:
            st.error("无法连接到服务器，请确保后端服务已启动")
    
    with tabs[2]:
        st.subheader("面试复盘报告")
        
        selected_id = st.session_state.get('selected_interview')
        
        if selected_id:
            try:
                response = requests.get(f"{API_BASE_URL}/api/interview/{selected_id}")
                if response.status_code == 200:
                    interview = response.json()
                    
                    st.write(f"### 📄 {interview['audio_filename']}")
                    
                    if interview['report_content']:
                        st.markdown(interview['report_content'])
                    else:
                        st.info("报告生成中，请稍候...")
                else:
                    st.error("获取报告失败")
            except requests.exceptions.ConnectionError:
                st.error("无法连接到服务器")
        else:
            st.info("请从分析列表中选择一个已完成的分析任务")

def get_status_badge(status: str) -> str:
    badges = {
        'pending': '⏳ 待处理',
        'processing': '🔄 处理中',
        'completed': '✅ 已完成',
        'failed': '❌ 失败'
    }
    return badges.get(status, status)

if __name__ == "__main__":
    main()
