# 智能面试语音复盘与结构化分析系统

基于 LangGraph 的全链路自动化面试分析系统，实现从录音上传到复盘报告生成的完整流程。

## 🎯 项目简介

针对传统面试复盘低效、难以结构化的痛点，本系统以 LangGraph 状态机为核心，串联语音切分、ASR转写、问答提取、参考答案生成及综合建议等多个 AI 节点，实现复杂业务逻辑的自动化闭环。

## ✨ 核心特性

- **LangGraph 工作流编排**：使用有向图替代传统线性 Chain，实现任务流转可视化与状态精确控制
- **全局状态管理**：统一的 AnalysisState 在多节点间安全传递上下文
- **异步并发优化**：多进程并发执行，端到端耗时缩短 60%
- **全链路工程化**：从数据库设计到前端交互的完整实现

## 🛠️ 技术栈

| 模块 | 技术 | 版本 |
|------|------|------|
| 工作流编排 | LangGraph | ^0.2.0 |
| 大语言模型 | LangChain | ^0.1.0 |
| 后端框架 | FastAPI | ^0.104.0 |
| 数据库 | SQLAlchemy | ^2.0.0 |
| 前端界面 | Streamlit | ^1.30.0 |
| 音频处理 | pydub | ^0.25.1 |

## 📁 项目结构

```
├── src/
│   ├── workflow/           # LangGraph 工作流核心
│   │   ├── state.py        # 全局状态管理
│   │   ├── nodes.py        # 处理节点定义
│   │   ├── workflow.py     # 工作流编排
│   │   └── concurrent.py   # 并发执行器
│   ├── models/
│   │   └── database.py     # 数据库模型
│   ├── api/
│   │   ├── main.py         # FastAPI 接口
│   │   └── schemas.py      # 数据模型
│   ├── ui/
│   │   └── app.py          # Streamlit 前端
│   └── utils/              # 工具函数
├── .env                    # 环境变量
├── requirements.txt        # 依赖列表
├── start_backend.py        # 后端启动
└── start_frontend.py       # 前端启动
```

## 🚀 快速开始

### 1. 安装依赖

```bash
pip install -r requirements.txt
```

### 2. 配置环境变量

编辑 `.env` 文件：

```env
OPENAI_API_KEY=your_openai_api_key_here
API_BASE_URL=http://localhost:8000
DATABASE_URL=sqlite:///./interview_analysis.db
```

### 3. 启动服务

**启动后端：**
```bash
python start_backend.py
```

**启动前端：**
```bash
python start_frontend.py
```

### 4. 访问界面

打开浏览器访问：`http://localhost:8501`

## 🔄 工作流架构

```
音频上传 → 语音切分 → ASR转写 → 问答提取 → 参考答案生成 → 综合分析 → 报告生成
     │          │          │          │              │           │          │
     └──────────┴──────────┴──────────┴──────────────┴───────────┴──────────┘
                           AnalysisState (全局状态传递)
```

## 📊 分析维度

| 维度 | 说明 |
|------|------|
| **流利度** | 评估回答的流畅程度和表达连贯性 |
| **内容质量** | 评估回答的准确性和深度 |
| **结构完整性** | 评估回答的逻辑结构和组织形式 |

## 📝 API 接口

| 接口 | 方法 | 说明 |
|------|------|------|
| `/api/upload` | POST | 上传音频文件 |
| `/api/interviews` | GET | 获取分析列表 |
| `/api/interview/{id}` | GET | 获取详细报告 |
| `/api/interview/{id}` | DELETE | 删除记录 |
| `/api/health` | GET | 健康检查 |

## 📄 输出报告

系统生成的复盘报告包含：
- 面试问答完整记录
- 各维度评分（流利度、内容质量、结构完整性）
- 针对每个问题的参考回答
- 个性化改进建议

## 📁 数据存储

采用 SQLite 数据库存储：
- 面试记录（音频文件信息）
- 转写文本片段
- 问答对数据
- 参考回答
- 分析结果
- 生成的报告

## 📋 许可证

MIT License

## 🤝 贡献

欢迎提交 Issue 和 Pull Request！

---

**Author**: Developer  
**Email**: developer@example.com  
**Version**: 1.0.0
