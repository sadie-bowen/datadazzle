# DataDazzle

A natural language data exploration tool. Upload a CSV, ask questions in plain English, and get back charts, tables, and explanations — no coding required.

Based on the DataDazzle paper (Xydas et al., SIGMOD 2025).

## Setup

### Prerequisites
- Python 3.10+
- Node.js 18+

### 1. Backend

```bash
cd backend
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

### 2. API Keys

Copy the example and add your keys:

```bash
cp .env.example .env
```

Edit `backend/.env` with your API keys:

```
ANTHROPIC_API_KEY=sk-ant-...
GOOGLE_API_KEY=AIza...
```

- **Anthropic key**: Get one at https://console.anthropic.com
- **Google Gemini key**: Get one at https://aistudio.google.com

You need at least one key. Both are needed for the side-by-side model comparison feature. 
note: The architecture supports any LLM provider. Currently configured for Anthropic (Claude) and Google (Gemini). Additional providers can be added in backend/services/llm_client.py. 

### 3. Frontend

```bash
cd frontend
npm install
```

## Running

Start both servers (in separate terminals):

**Backend:**
```bash
cd backend
source venv/bin/activate
uvicorn main:app --reload
```

**Frontend:**
```bash
cd frontend
npm run dev
```

Open the URL printed by Vite (usually http://localhost:5173).

## Usage

1. Upload a CSV file (a sample is included in `sample_data/sales.csv`)
2. Ask a question about your data (e.g. "What is the total revenue by region?")
3. For charts, ask visual questions (e.g. "Plot the monthly revenue trend")
4. Toggle **Compare Models** to see side-by-side results from different LLMs
5. Click **Show Code** to see the generated pandas code
6. Use the feedback buttons to rate which model gave better results
