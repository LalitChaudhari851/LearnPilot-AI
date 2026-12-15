# 🚀 LearnPilot AI

**Agentic AI-Powered Personalized Learning Platform**

LearnPilot AI uses multi-agent systems to analyze student performance, create personalized study plans, predict academic risk, and deliver adaptive learning experiences.

---

## 📁 Project Structure

```
learnpilot-ai
│
├── backend/
│   ├── agents/          # AI Agents (Performance, Planning, Orchestrator)
│   ├── api/             # FastAPI route handlers
│   ├── services/        # Business logic layer
│   ├── models/          # Data models & schemas
│   ├── utils/           # Utility functions
│   └── main.py          # FastAPI application entry point
│
├── ml/
│   ├── training/        # ML model training pipelines
│   └── inference/       # Model inference & prediction
│
├── data/                # Datasets & data files
├── config/              # Configuration files
├── tests/               # Test suite
├── requirements.txt     # Python dependencies
└── README.md
```

---

## ⚙️ Setup

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Run the Server

```bash
uvicorn backend.main:app --reload
```

### 3. Verify

Open [http://127.0.0.1:8000](http://127.0.0.1:8000) — you should see:

```json
{"message": "LearnPilot AI is running"}
```

---

## 🤖 AI Agents

| Agent | Purpose |
|-------|---------|
| **PerformanceAgent** | Analyzes student scores to identify weak & strong subjects |
| **PlanningAgent** | Uses GPT-4o-mini to generate personalized study schedules |
| **Orchestrator** | LangGraph workflow connecting agents in a pipeline |

---

## 🧪 Testing

```bash
python -m tests.test_performance_agent
```

---

## 🗺️ Roadmap

- [ ] Risk prediction ML model (XGBoost)
- [ ] Real student dataset integration
- [ ] Student dashboard
- [ ] Teacher analytics
- [ ] Full agentic autonomy (Risk → Planning → Intervention → Reflection)

---

## 📊 Future ML Model

**Student Risk Prediction** using XGBoost with features:
- Attendance
- Quiz scores
- Assignment completion
- Study hours

---

*Built with FastAPI, LangChain, LangGraph, and love ❤️*
