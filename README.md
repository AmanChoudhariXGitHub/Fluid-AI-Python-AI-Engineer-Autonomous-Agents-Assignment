# Autonomous AI Agent

A production-grade Python FastAPI application that implements an autonomous AI agent for generating professional documents. The agent understands natural language requests, creates execution plans, generates content, and produces professional Word documents.

## Features

- **Autonomous Planning**: Analyzes requests and creates structured execution plans
- **Multi-Stage Execution**: Plans → Executes → Reviews → Generates
- **Groq LLM Integration**: Uses Groq models with automatic retry and fallback logic
- **Professional Documents**: Generates polished .docx files with proper formatting
- **Error Handling**: Comprehensive error handling and logging
- **JSON Response**: Structured API responses with all metadata

## Supported Document Types

- Business Proposal
- Meeting Minutes
- Project Plan
- Technical Design
- Product Specification
- SOP (Standard Operating Procedure)
- Business Report

## Architecture

### Components

1. **Planner** (`agent/planner.py`)
   - Analyzes user request
   - Determines document type
   - Identifies assumptions
   - Creates task list

2. **Executor** (`agent/executor.py`)
   - Executes each task sequentially
   - Generates content sections
   - Provides key points and subsections

3. **Reflection** (`agent/reflection.py`)
   - Reviews generated content
   - Checks completeness
   - Identifies improvements
   - Validates professional tone

4. **LLM Wrapper** (`agent/llm.py`)
   - Groq API client
   - Automatic retry logic
   - Model fallback mechanism
   - Rate limit handling

5. **Word Generator** (`tools/word_generator.py`)
   - Creates professional .docx files
   - Formats sections with headings
   - Adds metadata and footer
   - Organizes content hierarchically

### Workflow

```
Request Validation
        ↓
    Planner (Analyze & Plan)
        ↓
    Executor (Generate Content)
        ↓
    Reflection (Review Quality)
        ↓
    Word Generator (Create DOCX)
        ↓
    Return API Response
```

## Installation

### Prerequisites

- Python 3.9+
- Groq API key

### Setup

1. **Clone the repository**
   ```bash
   cd autonomous-agent
   ```

2. **Create virtual environment**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Configure environment**
   ```bash
   cp .env.example .env
   # Edit .env and add your GROQ_API_KEY
   ```

5. **Run the application**
   ```bash
   uvicorn app:app --reload
   ```

The API will be available at `http://localhost:8000`

## API Usage

### Health Check

```bash
curl http://localhost:8000/health
```

### Generate Document

```bash
curl -X POST http://localhost:8000/agent \
  -H "Content-Type: application/json" \
  -d '{
    "request": "Create a project proposal for a mobile app development project. Budget is 100k, timeline is 6 months, team size is 5 developers."
  }'
```

### Response Example

```json
{
  "document_type": "Business Proposal",
  "assumptions": [
    "Project uses Agile methodology",
    "Team includes QA and DevOps resources",
    "Budget includes infrastructure costs"
  ],
  "tasks": [
    "Define project scope and objectives",
    "Outline technical architecture",
    "Create timeline and milestones",
    "Calculate resource requirements",
    "Identify risks and mitigation strategies"
  ],
  "summary": "Successfully generated a Business Proposal with 5 executed tasks. Document is complete.",
  "document": "outputs/business_proposal_20240630_143022.docx",
  "success": true
}
```

## Sample Requests

### Request 1: Simple Business Request

```json
{
  "request": "Create a business report on Q2 2024 sales performance. Include revenue trends, market analysis, and recommendations."
}
```

**Expected Output**: Business Report with sections on current state, findings, and recommendations.

### Request 2: Complex Multi-Step Request

```json
{
  "request": "I need to prepare for a critical project kickoff meeting next week. Generate meeting minutes from our last sync, a comprehensive project plan for the new platform migration, and a technical design document for the microservices architecture. We have 8 developers, 12-week timeline, and $250k budget. The client wants to reduce latency by 50% and ensure 99.9% uptime."
}
```

**Expected Output**: Agent will:
1. Parse the complex request
2. Create separate tasks for each deliverable
3. Make reasonable assumptions about architecture, team structure, and technical requirements
4. Generate a comprehensive Business Report containing all elements

## Groq Model Fallback

The agent uses automatic fallback logic:

1. **Primary**: `llama-3.3-70b-versatile` - Best for complex reasoning
2. **Secondary**: `llama-3.1-70b-versatile` - Strong alternative
3. **Tertiary**: `llama-3.1-8b-instant` - Faster, lighter
4. **Final**: `gemma2-9b-it` - Reliable backup

If a model fails due to timeout or rate limiting, the agent automatically tries the next model.

## Configuration

### Environment Variables

```
GROQ_API_KEY=your_api_key_here
LOG_LEVEL=INFO
```

### Logging

Logs are output to console with timestamps. Set `LOG_LEVEL` to:
- `DEBUG` - Verbose output
- `INFO` - Standard output
- `WARNING` - Warnings only
- `ERROR` - Errors only

## Project Structure

```
autonomous-agent/
│
├── app.py                          # Main FastAPI application
├── requirements.txt                 # Python dependencies
├── .env.example                     # Environment template
├── README.md                        # This file
│
├── agent/
│   ├── llm.py                      # Groq LLM wrapper with retry logic
│   ├── planner.py                  # Planning agent
│   ├── executor.py                 # Execution agent
│   └── reflection.py               # Review agent
│
├── tools/
│   ├── word_generator.py           # DOCX generation
│   └── knowledge_base.py           # Mock data
│
├── models/
│   └── schemas.py                  # Pydantic models
│
├── prompts/
│   ├── planner.txt                 # Planner prompt template
│   ├── executor.txt                # Executor prompt template
│   └── reflection.txt              # Reflection prompt template
│
└── outputs/                         # Generated documents
```

## Error Handling

The application includes comprehensive error handling:

- **Invalid requests**: Returns 400 Bad Request
- **Configuration errors**: Returns 500 with details
- **LLM failures**: Automatic retry and fallback
- **API errors**: Proper HTTP status codes
- **Parsing errors**: Graceful degradation

## Performance Considerations

- **Token limits**: Executor truncates content to prevent token overrun
- **Timeouts**: LLM calls have exponential backoff with max 10 second wait
- **Retry logic**: Up to 3 retries per model before fallback
- **Document size**: Suitable for 10-20 page documents

## Demo Script (8-10 minutes)

1. **Show the code structure** (1 min)
   - Explain the modular design
   - Point out key components

2. **Make a simple request** (2 min)
   - Call `/agent` with a straightforward request
   - Show the JSON response

3. **Make a complex request** (3 min)
   - Use the multi-step sample request
   - Show how agent creates plan, assumptions, and tasks
   - Display the generated Word document

4. **Explain retry logic** (1 min)
   - Show console logs during LLM calls
   - Explain the fallback mechanism

5. **Code walkthrough** (2-3 min)
   - Show Planner logic
   - Explain Executor's sequential task execution
   - Point out Word formatting

## Testing with cURL

```bash
# Health check
curl http://localhost:8000/health

# Simple request
curl -X POST http://localhost:8000/agent \
  -H "Content-Type: application/json" \
  -d '{"request": "Create a business proposal for a software project"}'

# Complex request
curl -X POST http://localhost:8000/agent \
  -H "Content-Type: application/json" \
  -d '{
    "request": "Generate a meeting agenda and minutes for Q3 planning session with 15 executives discussing budget allocation, 40% to infrastructure, 35% to development, 25% to operations"
  }'
```

## Troubleshooting

### Issue: GROQ_API_KEY not found

**Solution**: Check that `.env` file exists and contains your API key:
```bash
cp .env.example .env
# Edit .env with your actual Groq API key
```

### Issue: ModuleNotFoundError

**Solution**: Ensure all dependencies are installed:
```bash
pip install -r requirements.txt
```

### Issue: Document generation fails

**Solution**: Check that `outputs/` directory exists:
```bash
mkdir -p outputs
```

### Issue: LLM calls timing out

**Solution**: The agent will automatically retry and fallback to a lighter model. Check logs for details.

## License

MIT

## Author

Created as a production-grade autonomous agent implementation.
