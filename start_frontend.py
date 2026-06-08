import subprocess
import sys
import os

def main():
    os.chdir(os.path.dirname(os.path.abspath(__file__)))
    
    print("🚀 启动智能面试语音复盘系统前端服务...")
    
    subprocess.run([
        sys.executable, "-m", "streamlit",
        "run", "src/ui/app.py",
        "--server.port", "8501",
        "--server.address", "0.0.0.0"
    ])

if __name__ == "__main__":
    main()
