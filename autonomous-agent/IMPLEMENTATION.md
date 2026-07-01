# Implementation Guide

Complete technical overview of the Autonomous AI Agent architecture and implementation details.

## System Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                     FastAPI Application                      │
│                        (app.py)                              │
└──────────────────────┬──────────────────────────────────────┘
                       │
           ┌───────────┴────────────┐
           │                        │
    ┌──────▼──────┐         ┌──────▼──────┐
    │   Planner   │         │   Executor  │
    │(planner.py)│         │ (executor.py)│
    └──────┬──────┘         └──────┬──────┘
           │                       │
           └───────────┬───────────┘
                       │
           ┌───────────▼────────────┐
           │    LLM Wrapper         │
           │  (llm.py with retry   │
           │  & fallback logic)    │
           └───────────┬────────────┘
                       │
           ┌───────────▼────────────┐
           │   Groq API Models      │
           │ - llama-3.3-70b        │
           │ - llama-3.1-70b        │
           │ - llama-3.1-8b         │
           │ - gemma2-9b            │
           └────────────────────────┘
```

## Data Flow

### Request Pipeline

```
1. HTTP Request (POST /agent)
   └─> AgentRequest validation
   
2. Planning Phase
   └─> Load prompts/planner.txt
   └─> Call LLM with system prompt
   └─> Parse JSON response
   └─> Get: document_type, assumptions, tasks
   
3. Execution Phase
   └─> For each task:
       └─> Load prompts/executor.txt
       └─> Call LLM with task context
       └─> Parse JSON response
       └─> Accumulate sections and content
   
4. Reflection Phase
   └─> Load prompts/reflection.txt
   └─> Call LLM with generated content
   └─> Get: is_complete, improvements, confidence
   
5. Document Generation
   └─> WordGenerator.generate()
   └─> Create .docx with all sections
   └─> Save to outputs/
   
6. Response
   └─> Return AgentResponse with all metadata
```

## Core Components

### 1. LLM Wrapper (`agent/llm.py`)

**Purpose**: Abstraction layer for Groq API with reliability features.

**Key Features**:
- Automatic retry on failure (max 3 attempts)
- Model fallback chain
- Exponential backoff (1s → 2s → 4s → 8s, max 10s)
- Rate limit and timeout handling
- JSON parsing with error handling

**Model Fallback Order**:
```python
MODELS = [
    "llama-3.3-70b-versatile",      # Primary - best reasoning
    "llama-3.1-70b-versatile",      # Secondary - strong alt
    "llama-3.1-8b-instant",         # Tertiary - faster
    "gemma2-9b-it",                 # Final - reliable backup
]
```

**Retry Logic**:
```python
# Each model gets MAX_RETRIES (3) attempts
# If all retries fail, move to next model
# If all models exhausted, raise error
# Exponential backoff between retries
```

### 2. Planner (`agent/planner.py`)

**Purpose**: Analyze user request and create execution plan.

**Process**:
1. Load `prompts/planner.txt` template
2. Format with user request
3. Call LLM with JSON mode enabled
4. Parse response to extract:
   - `document_type`: One of 7 supported types
   - `assumptions`: List of inferred facts
   - `tasks`: Sequential task list

**Document Types**:
- Business Proposal
- Meeting Minutes
- Project Plan
- Technical Design
- Product Specification
- SOP (Standard Operating Procedure)
- Business Report

**Example Assumptions**:
```json
[
  "Project uses Agile methodology",
  "Team includes QA and DevOps roles",
  "Budget allocation: 60% dev, 20% infra, 15% testing, 5% docs",
  "Timeline: 4 weeks analysis, 12 weeks dev, 2 weeks testing"
]
```

### 3. Executor (`agent/executor.py`)

**Purpose**: Execute tasks sequentially and generate content sections.

**Process**:
1. For each task in the plan:
   - Load `prompts/executor.txt`
   - Include task context and original request
   - Call LLM to generate section content
   - Parse JSON response
   - Accumulate in `sections` dict

2. Return structured content with:
   ```python
   {
     "section_title": "...",
     "content": "...",
     "subsections": ["...", "..."],
     "key_points": ["...", "..."],
     "task": "..."
   }
   ```

**Content Accumulation**:
- Build `sections` dict with all generated content
- Create `content_summary` by joining all sections
- Useful for reflection phase and document generation

### 4. Reflection (`agent/reflection.py`)

**Purpose**: Review generated content for quality and completeness.

**Checks**:
- Missing sections
- Professional tone
- Grammar and formatting
- Logical flow
- Specific details and metrics

**Output**:
```json
{
  "is_complete": true/false,
  "improvements": ["list of specific improvements"],
  "confidence_score": 0.0-1.0
}
```

### 5. Word Generator (`tools/word_generator.py`)

**Purpose**: Create professional .docx files with proper formatting.

**Features**:
- Professional title formatting
- Headings hierarchy (H1, H2, H3)
- Bullet point lists
- Metadata section with assumptions
- Execution plan with numbered list
- Main content sections with key points
- Professional footer with timestamp

**Structure**:
```
┌─────────────────────────────────┐
│   Document Title (28pt bold)    │
│   Generated Date (italic)       │
├─────────────────────────────────┤
│ Assumptions                     │
│  • Assumption 1                 │
│  • Assumption 2                 │
├─────────────────────────────────┤
│ Execution Plan                  │
│  1. Task 1                      │
│  2. Task 2                      │
├─────────────────────────────────┤
│ Document Content (page break)   │
│  Section 1                      │
│   [Content]                     │
│   Key Points:                   │
│    • Point 1                    │
│  Section 2                      │
│   [Content]                     │
├─────────────────────────────────┤
│ Footer: Type | Timestamp        │
└─────────────────────────────────┘
```

## Pydantic Schemas (`models/schemas.py`)

### Request Schema
```python
class AgentRequest(BaseModel):
    request: str  # Natural language request
```

### Response Schema
```python
class AgentResponse(BaseModel):
    document_type: str
    assumptions: List[str]
    tasks: List[str]
    summary: str
    document: str  # File path
    success: bool
    error: Optional[str]
```

## Prompt Templates

### 1. Planner Prompt (`prompts/planner.txt`)

```
You are an expert document planning agent. Your task is to analyze
a user request and create a structured plan for document generation.

[Instructions for analysis]

Return a JSON response with:
{
  "document_type": "...",
  "assumptions": [],
  "tasks": []
}

User Request: {request}
```

### 2. Executor Prompt (`prompts/executor.txt`)

```
You are an expert document writer. Your task is to execute the
planned tasks and generate professional document content.

Context:
- Document Type: {document_type}
- Original Request: {original_request}
- Tasks to Execute: {tasks}
- Current Task: {current_task}

[Guidelines for content generation]

Return a JSON response with:
{
  "section_title": "...",
  "content": "...",
  "subsections": [],
  "key_points": []
}
```

### 3. Reflection Prompt (`prompts/reflection.txt`)

```
You are a document quality assurance expert. Your task is to
review generated document content and identify improvements.

[Quality checks]

Return a JSON response:
{
  "is_complete": true/false,
  "improvements": [],
  "confidence_score": 0.0-1.0
}
```

## Error Handling Strategy

### Request Validation
```python
# Empty request
if not request.request.strip():
    raise HTTPException(400, "Request cannot be empty")

# API Key missing
if not os.getenv("GROQ_API_KEY"):
    raise HTTPException(500, "GROQ_API_KEY not set")
```

### LLM Failures
```python
# Retry logic with exponential backoff
while retry_count < MAX_RETRIES:
    try:
        response = llm.call(...)
        return response
    except RateLimitError:
        retry_count += 1
        wait_time = min(backoff, MAX_BACKOFF)
        time.sleep(wait_time)
        backoff *= 2

# Model fallback
if all_retries_exhausted:
    use_next_model()
```

### JSON Parsing
```python
try:
    parsed = json.loads(response)
except JSONDecodeError as e:
    logger.error(f"Parse error: {e}")
    # Add placeholder or fallback content
```

## Logging

### Logging Levels
```
DEBUG   - Detailed execution flow
INFO    - Stage transitions, key milestones
WARNING - Retry attempts, fallbacks
ERROR   - Failures, exceptions
```

### Log Examples
```
INFO: ============================================================
INFO: STAGE 1: PLANNING
INFO: ============================================================
INFO: Planning for request: Create a business proposal...
INFO: Document Type: Business Proposal
INFO: Assumptions: [...]
INFO: Tasks: [...]

INFO: ============================================================
INFO: STAGE 2: EXECUTION
INFO: ============================================================
INFO: Executing 7 tasks for Business Proposal
INFO: Executing task 1/7: Executive Summary
INFO: Completed task: Executive Summary
...

INFO: ============================================================
INFO: STAGE 3: REFLECTION
INFO: ============================================================
INFO: Is Complete: True
INFO: Confidence: 0.92
```

## Performance Characteristics

### Token Usage
- Planner: ~500-800 tokens
- Per Task (Executor): ~300-600 tokens
- Reflection: ~200-400 tokens
- **Total per request**: ~2,000-5,000 tokens

### Latency (typical)
- Planning: 2-5 seconds
- Execution (7 tasks): 15-30 seconds
- Reflection: 3-5 seconds
- DOCX Generation: <1 second
- **Total**: 25-45 seconds

### Concurrency
- Single FastAPI instance can handle multiple concurrent requests
- No shared state between requests
- Each request gets its own LLM instance

## Security Considerations

### API Key Management
```python
# Use environment variables, never hardcode
api_key = os.getenv("GROQ_API_KEY")

# Keys never logged
logger.debug(f"Using model: llama-3.3-70b")  # ✓
logger.debug(f"API Key: {api_key}")  # ✗
```

### Request Validation
```python
# Validate request content
if len(request.request) < 10:
    raise HTTPException(400, "Request too short")

# Limit token consumption
response = response[:3000]  # Truncate for reflection
```

### CORS
```python
# Allow all origins (configure as needed)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Restrict in production
    allow_methods=["*"],
    allow_headers=["*"],
)
```

## Extension Points

### Adding New Document Type
1. Add type to planner prompt
2. Create specific executor logic (optional)
3. Add formatting to WordGenerator

### Customizing Prompts
Edit files in `prompts/`:
- `planner.txt` - Change planning logic
- `executor.txt` - Change content generation
- `reflection.txt` - Change quality checks

### Adding Mock Data
Extend `tools/knowledge_base.py`:
```python
CONTEXTUAL_DATA = {
    "industry": {...},
    "budget_ranges": {...},
}
```

### Changing Document Format
Modify `tools/word_generator.py`:
```python
def generate(self, ...):
    # Add custom formatting
    # Add tables, images, etc.
```

## Testing Strategy

### Unit Tests
```python
# Test planner plan creation
def test_planner():
    llm = MockGroqLLM()
    planner = Planner(llm)
    result = planner.plan("test request")
    assert result.document_type in VALID_TYPES
    assert len(result.tasks) > 0
```

### Integration Tests
```python
# Test full pipeline
def test_full_pipeline():
    response = client.post("/agent", 
        json={"request": "test request"})
    assert response.status_code == 200
    assert "document" in response.json()
```

### Load Tests
```python
# Test concurrent requests
import asyncio
tasks = [
    client.post("/agent", json={"request": "test"})
    for _ in range(10)
]
results = asyncio.run(asyncio.gather(*tasks))
```

## Production Deployment

### Environment Setup
```bash
export GROQ_API_KEY=gsk_...
export LOG_LEVEL=INFO
```

### Running with Gunicorn
```bash
gunicorn app:app \
  --workers 4 \
  --worker-class uvicorn.workers.UvicornWorker \
  --bind 0.0.0.0:8000
```

### Docker Deployment
```dockerfile
FROM python:3.11-slim

WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

CMD ["uvicorn", "app:app", "--host", "0.0.0.0", "--port", "8000"]
```

### Monitoring
- Monitor error rates
- Track LLM model fallbacks
- Monitor token usage
- Track response times
- Alert on failures

## Maintenance

### Regular Updates
- Update Groq model names as they change
- Review and refresh prompt templates
- Update dependencies periodically
- Monitor API rate limits

### Troubleshooting
- Check logs for LLM failures
- Verify API key validity
- Monitor token usage
- Check for rate limiting

## Demo Script (8-10 minutes)

See `QUICKSTART.md` for complete demo walkthrough.
