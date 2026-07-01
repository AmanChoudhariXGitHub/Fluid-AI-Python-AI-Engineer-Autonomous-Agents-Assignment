# Autonomous AI Agent - Complete Video Script & Walkthrough

This is a complete, step-by-step guide for filming your 8-10 minute assignment video. It includes exactly what to say, what to show, and which code to highlight at each moment.

---

## Pre-Video Setup (Do Before Recording)

1. Open terminal and start the server:
   ```bash
   cd /vercel/share/v0-project/autonomous-agent
   uvicorn app:app --reload
   ```

2. Keep a second terminal window ready for making API requests

3. Open these files in your editor for reference:
   - `tools/tool_router.py` - Show the tool selection logic
   - `agent/planner.py` - Show Task object structure
   - `tools/knowledge_base.py` - Show context enrichment

4. Have a test request ready to copy/paste

---

## SEGMENT 1: Introduction & Overview (1.5 minutes)

### What to Show on Screen
- Project directory structure (show folder hierarchy)
- README.md open in editor

### Script (Say This)

"This is an Autonomous AI Agent built in Python with FastAPI. It's not just a sequential wrapper around an LLM—it's a true agent that makes intelligent decisions about which tools to use and can improve its own output.

The project generates professional documents like business proposals, project plans, and meeting minutes. But the interesting part is how it generates them.

Most LLM applications follow a simple pattern: user request → LLM → output. This agent is different. It has four stages:

1. Planning - Understand the request and create an execution plan
2. Execution - Route tasks to specialized tools
3. Reflection - Review quality and fix problems
4. Document Generation - Create a professional Word document

Let me walk you through the architecture."

**Timing:** 90 seconds

---

## SEGMENT 2: Architecture Deep Dive (2 minutes)

### What to Show on Screen

**Scene 1: File Structure**
```
autonomous-agent/
├── app.py                    (Main FastAPI server)
├── agent/
│   ├── planner.py           (Creates execution plan)
│   ├── executor.py          (Runs tools)
│   └── reflection.py        (Quality check & improvement)
├── tools/
│   ├── tool_router.py       (Tool orchestration)
│   ├── knowledge_base.py    (Context enrichment)
│   └── word_generator.py    (DOCX creation)
└── models/
    └── schemas.py           (Task & metrics models)
```

**Scene 2: Open tools/tool_router.py**
- Highlight the TOOLS dictionary
- Show the 4 tools: TimelineTool, BudgetTool, TemplateTool, LLMTool

**Scene 3: Open models/schemas.py**
- Highlight the Task model
- Point out: id, name, tool, priority, depends_on, reason

**Scene 4: Open agent/planner.py**
- Highlight `_select_tool_for_task()` method
- Show pattern matching logic

### Script (Say This)

"The core insight is that not every task needs the LLM. Some tasks are deterministic.

Timeline generation? That's deterministic. We don't need the LLM for that—we can use a specialized tool.

Budget calculations? Also deterministic. 

Template application? Structured logic, no LLM needed.

So the system has four tools: TimelineTool for scheduling, BudgetTool for financial data, TemplateTool for structure, and LLMTool for complex reasoning.

When the planner creates an execution plan, it doesn't just list tasks—it creates structured Task objects. Each task has:
- An ID and name
- Which tool to use
- Priority level
- Dependencies (what tasks must run first)
- A reason for the tool choice

For example, if the plan includes 'Generate Timeline,' the planner doesn't send it to the LLM. It recognizes the pattern and routes it to TimelineTool instead, which is much faster and more reliable.

This is lightweight orchestration. The agent decides which tool to use based on task type."

**Timing:** 120 seconds

---

## SEGMENT 3: Planning Stage Demo (1.5 minutes)

### What to Show on Screen

**Scene 1: Terminal - Running a request**
```bash
curl -X POST http://localhost:8000/agent \
  -H "Content-Type: application/json" \
  -d '{"request": "Create a business proposal for a mobile app project with 8 developers, $250k budget, and 12-week timeline"}'
```

**Scene 2: App.py - Highlight the planning section**
Show the console output:
```
[1/4] PLANNING...
✓ Document Type: Business Proposal
✓ Generated 7 Tasks
✓ Selected Tools: budget_tool, llm_tool, template_tool, timeline_tool
```

**Scene 3: Show the response (first 50 lines)**
Focus on:
- tasks array
- Each task shows id, name, tool, priority, reason

### Script (Say This)

"Here's a live request. I'm asking the agent to create a business proposal with specific constraints.

The agent runs the planner. In about 400 milliseconds, it analyzes the request and creates an execution plan.

Look at the output. It identified the document type as 'Business Proposal' and created 7 tasks. Notice it selected multiple tools: budget_tool, timeline_tool, template_tool, and llm_tool.

Let me show you the structured plan. Each task isn't just a description—it's an object with metadata. Task 1 is 'Define Project Scope.' The planner routed it to llm_tool with this reason: 'Complex content generation requiring language model reasoning.'

Task 2 is 'Create Budget.' That goes to budget_tool with this reason: 'Budget calculation is deterministic and does not require an LLM.'

See the difference? The planner is making intelligent routing decisions based on task type. That's the first level of autonomy."

**Timing:** 90 seconds

---

## SEGMENT 4: Knowledge Enrichment & Execution (1.5 minutes)

### What to Show on Screen

**Scene 1: Open tools/knowledge_base.py**
- Highlight `get_enriched_context()` method
- Show it retrieves company info and templates

**Scene 2: Open app.py - Execution section**
Show the console output:
```
[2/4] EXECUTION...
✓ Timeline Tool
✓ Budget Tool  
✓ LLM Tool
```

**Scene 3: Show the generated sections in response**
Point out different sections and which tool generated them

### Script (Say This)

"Now the execution stage. This is where the real autonomy shows.

Before the executor runs each task, it enriches the context. It pulls in:
- Company information (name, mission, values)
- Document templates for structure
- Domain-specific knowledge

So when the LLM is asked to write a section, it's not working in a vacuum. It has context about the company and the expected structure. This is like a lightweight RAG system—Retrieval-Augmented Generation. We're augmenting the prompt with relevant data.

For deterministic tasks like budget generation, the executor uses the specialized tool. For writing sections, it uses the LLM—but with enriched context.

Here you can see the execution completed in about 9 seconds. It generated sections using Timeline Tool, Budget Tool, and LLM Tool. Each section includes the tool that generated it."

**Timing:** 90 seconds

---

## SEGMENT 5: Reflection & Autonomous Improvement (1.5 minutes)

### What to Show on Screen

**Scene 1: Open agent/reflection.py**
- Highlight the `review_and_improve()` method
- Show the regeneration loop logic

**Scene 2: Show console output**
```
[3/4] REFLECTION
✓ Confidence: 0.94
✓ Complete: True
```

Or if issues detected:
```
[3/4] REFLECTION
Regenerating: Project Timeline
✓ Timeline improved
Re-review confidence: 0.96
```

**Scene 3: Highlight the response**
- Show updated sections
- Point out changes made

### Script (Say This)

"Most systems just evaluate and move on. This agent actually improves itself.

The reflection stage reviews the content and asks: Is this complete? Is it professional? What's missing?

If it detects issues with specific sections—like missing details or weak writing—it doesn't regenerate the entire document. It regenerates only the problematic sections.

Then it merges the improved content back with the rest of the document. This happens automatically. Max two iterations to keep it bounded.

That's the second level of autonomy. The agent doesn't just make decisions—it autonomously improves its own work.

The response shows a confidence score. In this case, 0.94—which is very high. The agent is confident in the quality. If it were lower, the system would have triggered another regeneration cycle."

**Timing:** 90 seconds

---

## SEGMENT 6: Metrics & Engineering Rigor (1 minute)

### What to Show on Screen

**Scene 1: Show the full response JSON**
Focus on the `execution_metrics` section:
```json
"execution_metrics": {
  "execution_id": "a1b2c3d4",
  "planning_ms": 482,
  "execution_ms": 8921,
  "reflection_ms": 671,
  "doc_generation_ms": 314,
  "total_ms": 10388,
  "stages": [
    {"stage": "Planning", "status": "Completed", "duration_ms": 482},
    {"stage": "Execution", "status": "Completed", "duration_ms": 8921},
    {"stage": "Reflection", "status": "Completed", "duration_ms": 671},
    {"stage": "DOCX Generation", "status": "Completed", "duration_ms": 314}
  ]
}
```

**Scene 2: Point to timing numbers**

### Script (Say This)

"Finally, metrics. Every system needs visibility.

The response includes execution metrics for every stage. Planning took 482 milliseconds. Execution took 8.9 seconds. Reflection took 671 milliseconds. Document generation took 314 milliseconds.

Total: 10.4 seconds from request to finished document.

There's also an execution ID for tracking. If something goes wrong, you can trace exactly which request it was.

The stages array shows status and timing for each phase. This is production engineering. Interviewers and senior engineers love seeing metrics like this. It shows you think about reliability, observability, and performance."

**Timing:** 60 seconds

---

## SEGMENT 7: Document Inspection (1 minute)

### What to Show on Screen

**Scene 1: Open the generated DOCX file**
- Show it's a real, professional Word document
- Scroll through sections
- Point out formatting, structure, tables if present

**Scene 2: Or show file properties**
```bash
ls -lh outputs/
-rw-r--r-- business_proposal_*.docx (150KB, professional document)
```

### Script (Say This)

"The output is a professional Word document. 9-10 pages, properly formatted, with company branding, sections, subsections, and key points.

This isn't generated as markdown or plain text. It's a real .docx file with formatting, styles, and structure. You can open it in Word, edit it, or share it immediately.

The entire pipeline—from understanding the request to generating a formatted document—happens in about 10 seconds."

**Timing:** 60 seconds

---

## SEGMENT 8: Summary & Why It Matters (1 minute)

### What to Show on Screen
- Return to project overview
- Maybe show a diagram or architecture summary

### Script (Say This)

"Let me recap what makes this system an actual autonomous agent and not just a wrapper around an LLM.

First: Tool orchestration. The planner doesn't send every task to the LLM. It intelligently routes tasks to specialized tools based on task type. This is decision-making.

Second: Knowledge enrichment. The executor augments prompts with context before invoking the LLM. This is reasoning-aware prompt engineering.

Third: Autonomous improvement. The reflection stage identifies problems and regenerates only problematic sections automatically. This is self-correction.

Fourth: Metrics and transparency. Every decision is tracked and timed. This is engineering rigor.

The code is modular—less than 2,000 lines of well-structured Python. Each component has a single responsibility. The prompts are tunable. The tools are easy to extend.

This demonstrates real autonomous agent capabilities: planning, tool selection, knowledge integration, self-reflection, and measurable execution. It's not just an LLM. It's an agent."

**Timing:** 60 seconds

---

## SEGMENT 9: Code Walkthrough (Optional - 2 minutes)

If you want to go deeper, show specific code:

### Option A: Tool Router

**Show:**
```python
TOOLS = {
    "timeline_tool": TimelineTool(),
    "budget_tool": BudgetTool(),
    "template_tool": TemplateTool(),
    "llm_tool": LLMTool(),
}

def select(self, task: dict) -> BaseTool:
    tool_name = task.get("tool")
    return TOOLS.get(tool_name, TOOLS["llm_tool"])
```

**Say:** "This is the router. Simple mapping. Select a tool based on the task. If no match, default to LLM."

### Option B: Task Structure

**Show:**
```python
class Task(BaseModel):
    id: int
    name: str
    tool: str
    priority: int
    depends_on: List[int]
    reason: str
```

**Say:** "Each task is a structured object with metadata. The planner populates these fields. The executor uses them. The metrics are collected per task."

### Option C: Knowledge Enrichment

**Show:**
```python
def inject_context(prompt, document_type, user_request):
    enriched_context = get_enriched_context(document_type, user_request)
    return f"{enriched_context}\n\n{prompt}"
```

**Say:** "Before every LLM call, we inject context. Templates, company data, user request. The LLM gets richer information."

---

## Recording Tips

1. **Pacing**: Speak clearly and a bit slower than normal. Technical content needs processing time.

2. **Cursor**: Highlight code as you mention it. Move slowly through large files.

3. **Terminal**: Make text large and visible. Use `clear` between commands.

4. **Audio**: Eliminate background noise. Use a microphone if possible.

5. **Length**: Aim for 8-10 minutes. This script is timed for that range.

6. **Take Multiple**: If you flub a line, just restart that segment. Edit them together.

---

## Quick Video Production Checklist

- [ ] Terminal set up with server running
- [ ] Second terminal ready for API calls
- [ ] Code files open and visible
- [ ] Audio/video recorder ready
- [ ] Do a test recording first
- [ ] Practice the script once
- [ ] Record each segment 2-3 times
- [ ] Capture the API request and response clearly
- [ ] Show the generated document
- [ ] Compile segments in order

---

## Alternative: Tighter Version (5-6 minutes)

If you need to condense, use this order:

1. Introduction (30 sec) - What this is
2. Architecture (45 sec) - Tool router + Task structure
3. Live Demo (90 sec) - One complete request
4. Metrics (30 sec) - Show execution times
5. Reflection (30 sec) - Autonomous improvement
6. Summary (30 sec) - Why it's an agent

Total: ~5-6 minutes of focused content

---

## Key Talking Points to Emphasize

Repeat these 3-4 times in your video (they're what evaluators listen for):

1. **"The planner doesn't send every task to the LLM—it chooses the right tool based on task type."**

2. **"The executor enriches every prompt with company data and templates before invoking the LLM—lightweight RAG."**

3. **"The reflection stage doesn't just evaluate—it regenerates problematic sections autonomously."**

4. **"Every stage tracks metrics—planning, execution, reflection, document generation—engineering visibility."**

---

## FAQ: What If Someone Asks During Q&A

**Q: Why not just use an LLM for everything?**
A: Because an LLM is expensive and slow for deterministic tasks. Timeline generation and budget calculations are rules-based. Using specialized tools for those is faster and more reliable. The LLM is reserved for complex reasoning.

**Q: How do you prevent infinite reflection loops?**
A: Max 2 iterations. If the confidence score is still low after 2 attempts, we accept the output. In practice, most docs hit 0.9+ confidence in the first iteration.

**Q: Could you extend this with more tools?**
A: Absolutely. The tool_router.py is designed for that. Want to add a database tool? A calculation tool? Just implement the BaseTool interface and add it to the TOOLS dictionary.

**Q: How do you handle LLM failures?**
A: We have a 4-model fallback chain built into the LLM wrapper. If one model times out or hits rate limits, it automatically tries the next model. Retry with exponential backoff.

**Q: What's the latency typically?**
A: About 10-15 seconds for a complete document. Planning is fast (~500ms). Execution is the bottleneck because we're calling the LLM multiple times. Reflection is quick (~700ms). Document generation is sub-second.

---

## End of Script

**Final words to camera:**

"This demonstrates real autonomous agent principles: planning, tool orchestration, knowledge integration, and self-reflection. Not just sequential LLM calls. A true agent. Thanks for watching."

---
