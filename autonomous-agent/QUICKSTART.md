# Quick Start Guide

Get the Autonomous AI Agent running in 5 minutes.

## Prerequisites

- Python 3.9+
- Groq API key (get it from https://console.groq.com)

## Installation & Setup

### Step 1: Navigate to the Project

```bash
cd autonomous-agent
```

### Step 2: Install Dependencies

```bash
pip install -r requirements.txt
```

### Step 3: Configure Your Groq API Key

Edit the `.env` file and replace the placeholder:

```bash
# .env
GROQ_API_KEY=your_actual_groq_api_key_here
LOG_LEVEL=INFO
```

### Step 4: Start the Server

```bash
uvicorn app:app --reload
```

You should see:

```
INFO:     Uvicorn running on http://127.0.0.1:8000
INFO:     Application startup complete
```

### Step 5: Test the Agent

Open a new terminal and run:

```bash
# Simple health check
curl http://localhost:8000/health

# Generate a document
curl -X POST http://localhost:8000/agent \
  -H "Content-Type: application/json" \
  -d '{"request": "Create a business proposal for a mobile app project"}'
```

## API Endpoints

### Health Check

```
GET /health
```

### Generate Document

```
POST /agent
Content-Type: application/json

{
  "request": "Your document request here"
}
```

## Example Requests

### Simple Request

```bash
curl -X POST http://localhost:8000/agent \
  -H "Content-Type: application/json" \
  -d '{
    "request": "Create a project plan for a 6-month software development project with a team of 8 engineers and a $300,000 budget."
  }'
```

### Complex Request

```bash
curl -X POST http://localhost:8000/agent \
  -H "Content-Type: application/json" \
  -d '{
    "request": "Generate comprehensive Q3 planning documentation including: 1) A project proposal for our cloud migration initiative, 2) Meeting minutes from yesterday'\''s executive sync, 3) A technical design for our new microservices architecture. Team has 10 engineers, $500k budget, 12-week timeline, and goals of 50% latency reduction and 99.9% uptime."
  }'
```

## Generated Documents

Documents are saved in the `outputs/` folder with names like:

```
outputs/business_proposal_20240630_143022.docx
outputs/project_plan_20240630_143045.docx
outputs/meeting_minutes_20240630_143108.docx
```

## View API Documentation

Interactive API docs available at:

```
http://localhost:8000/docs
```

## Project Structure

```
autonomous-agent/
├── app.py                 # Main FastAPI app
├── requirements.txt       # Dependencies
├── .env                   # Your config (add API key here)
├── agent/                 # Core agent modules
│   ├── llm.py            # Groq LLM wrapper
│   ├── planner.py        # Planning agent
│   ├── executor.py       # Execution agent
│   └── reflection.py     # Review agent
├── tools/                # Utilities
│   ├── word_generator.py # DOCX generation
│   └── knowledge_base.py # Mock data
├── models/               # Data schemas
│   └── schemas.py        # Pydantic models
├── prompts/              # LLM prompts
│   ├── planner.txt
│   ├── executor.txt
│   └── reflection.txt
└── outputs/              # Generated documents
```

## Common Issues

### Issue: "GROQ_API_KEY not found"

**Solution**: Check that `.env` file has your API key:

```bash
cat .env
# Should show: GROQ_API_KEY=gsk_...
```

### Issue: "ModuleNotFoundError: No module named 'groq'"

**Solution**: Reinstall dependencies:

```bash
pip install -r requirements.txt
```

### Issue: "Connection refused" on localhost:8000

**Solution**: Make sure the server is running in another terminal:

```bash
uvicorn app:app --reload
```

### Issue: LLM timeouts or rate limits

**Solution**: The agent automatically retries with fallback models. Check the console output for details. This is normal behavior and will self-resolve.

## Demo (8-10 minutes)

1. **Show health check** (30 sec)
   ```bash
   curl http://localhost:8000/health
   ```

2. **Make simple request** (2 min)
   ```bash
   curl -X POST http://localhost:8000/agent \
     -H "Content-Type: application/json" \
     -d '{"request": "Create a business report on Q2 performance"}'
   ```

3. **Make complex request** (4 min)
   ```bash
   curl -X POST http://localhost:8000/agent \
     -H "Content-Type: application/json" \
     -d '{"request": "Generate meeting minutes, project plan, and technical design for our platform migration project with 8 engineers, $250k budget, 12 weeks, targeting 50% latency reduction and 99.9% uptime"}'
   ```

4. **Show generated document** (1 min)
   ```bash
   ls -lh outputs/
   ```

5. **Code walkthrough** (2 min)
   - Show `app.py` main endpoint
   - Show `agent/planner.py` - how it creates the plan
   - Show `agent/executor.py` - sequential task execution
   - Show `tools/word_generator.py` - DOCX formatting

## Next Steps

- Check `README.md` for complete documentation
- See `SAMPLE_RESPONSES.md` for example outputs
- Run `bash test_requests.sh` for automated testing
- Explore the code in `agent/` for implementation details

## Support

For issues or questions:

1. Check the logs in the console output
2. Review `README.md` for troubleshooting
3. Verify your Groq API key is valid
4. Ensure all dependencies are installed

Happy coding! 🚀
