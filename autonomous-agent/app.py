"""FastAPI application for autonomous AI agent with execution metrics."""

import logging
import os
import time
import uuid
from typing import Optional
from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware

from models.schemas import AgentRequest, AgentResponse, ExecutionMetrics, ExecutionStage
from agent.llm import GroqLLM
from agent.planner import Planner
from agent.executor import Executor
from agent.reflection import Reflection
from tools.word_generator import WordGenerator

# Load environment variables
load_dotenv()

# Configure logging
log_level = os.getenv("LOG_LEVEL", "INFO")
logging.basicConfig(
    level=log_level,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
)
logger = logging.getLogger(__name__)

# Initialize FastAPI app
app = FastAPI(
    title="Autonomous AI Agent",
    description="AI agent that generates professional documents",
    version="1.0.0",
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Initialize components
def get_llm() -> GroqLLM:
    """Get or create Groq LLM instance."""
    api_key = os.getenv("GROQ_API_KEY")
    if not api_key:
        raise ValueError("GROQ_API_KEY not set in environment variables")
    return GroqLLM(api_key=api_key)


@app.get("/health", tags=["Health"])
async def health_check():
    """Health check endpoint."""
    return {
        "status": "healthy",
        "service": "Autonomous AI Agent",
        "version": "1.0.0",
    }


@app.post("/agent", response_model=AgentResponse, tags=["Agent"])
async def run_agent(request: AgentRequest) -> AgentResponse:
    """
    Run the autonomous agent to generate a professional document.

    Args:
        request: User request containing the document generation prompt

    Returns:
        AgentResponse with generated document information and execution metrics
    """
    try:
        # Generate execution ID and start timing
        execution_id = str(uuid.uuid4())[:8]
        overall_start = time.time()

        logger.info(f"[{execution_id}] Received request: {request.request}")

        # Validate request
        if not request.request or len(request.request.strip()) == 0:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Request cannot be empty",
            )

        # Initialize components
        llm = get_llm()
        planner = Planner(llm=llm)
        executor = Executor(llm=llm)
        reflection = Reflection(llm=llm)
        word_gen = WordGenerator()

        stages = []

        # STAGE 1: PLANNING
        logger.info("=" * 60)
        logger.info("[1/4] PLANNING")
        logger.info("=" * 60)
        plan_start = time.time()

        plan = planner.plan(request.request)
        logger.info(f"✓ Document Type: {plan.document_type}")
        logger.info(f"✓ Generated {len(plan.tasks)} Tasks")
        logger.info(f"✓ Selected Tools: {', '.join(sorted(set(task.tool for task in plan.tasks)))}")

        planning_ms = int((time.time() - plan_start) * 1000)
        stages.append(ExecutionStage(stage="Planning", status="Completed", duration_ms=planning_ms))

        # STAGE 2: EXECUTION
        logger.info("=" * 60)
        logger.info("[2/4] EXECUTION")
        logger.info("=" * 60)
        exec_start = time.time()

        execution = executor.execute_tasks(
            original_request=request.request,
            document_type=plan.document_type,
            tasks=plan.tasks,
        )
        logger.info("✓ Content generation completed")
        logger.info(f"✓ Tools used: {', '.join(sorted(execution.get('tools_used', [])))}")

        execution_ms = int((time.time() - exec_start) * 1000)
        stages.append(ExecutionStage(stage="Execution", status="Completed", duration_ms=execution_ms))

        # STAGE 3: REFLECTION
        logger.info("=" * 60)
        logger.info("[3/4] REFLECTION")
        logger.info("=" * 60)
        reflection_start = time.time()

        review, updated_sections = reflection.review_and_improve(
            document_type=plan.document_type,
            sections=execution["sections"],
            content_summary=execution["content_summary"],
        )
        logger.info(f"✓ Confidence: {review['confidence_score']}")
        logger.info(f"✓ Complete: {review['is_complete']}")

        reflection_ms = int((time.time() - reflection_start) * 1000)
        stages.append(ExecutionStage(stage="Reflection", status="Completed", duration_ms=reflection_ms))

        # STAGE 4: DOCUMENT GENERATION
        logger.info("=" * 60)
        logger.info("[4/4] DOCX GENERATION")
        logger.info("=" * 60)
        doc_start = time.time()

        document_path = word_gen.generate(
            document_type=plan.document_type,
            sections=updated_sections,
            assumptions=plan.assumptions,
            tasks=plan.tasks,
        )
        logger.info(f"✓ Document saved to: {document_path}")

        doc_generation_ms = int((time.time() - doc_start) * 1000)
        stages.append(ExecutionStage(stage="DOCX Generation", status="Completed", duration_ms=doc_generation_ms))

        # Calculate totals
        total_ms = int((time.time() - overall_start) * 1000)

        logger.info("=" * 60)
        logger.info("[COMPLETE] AGENT EXECUTION SUCCESSFUL")
        logger.info("=" * 60)
        logger.info(f"Total execution time: {total_ms}ms")
        logger.info(f"Execution ID: {execution_id}")

        # Prepare summary
        summary = f"Successfully generated a {plan.document_type} with {len(plan.tasks)} executed tasks. Document is {'complete' if review['is_complete'] else 'needs improvement'}. Confidence: {review['confidence_score']:.2f}"

        # Create execution metrics
        metrics = ExecutionMetrics(
            execution_id=execution_id,
            planning_ms=planning_ms,
            execution_ms=execution_ms,
            reflection_ms=reflection_ms,
            doc_generation_ms=doc_generation_ms,
            total_ms=total_ms,
            stages=stages,
        )

        return AgentResponse(
            document_type=plan.document_type,
            assumptions=plan.assumptions,
            tasks=plan.tasks,
            summary=summary,
            document=document_path,
            success=True,
            execution_metrics=metrics,
        )

    except ValueError as e:
        logger.error(f"Validation error: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Configuration error: {str(e)}",
        )
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Unexpected error: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Agent execution failed: {str(e)}",
        )


@app.get("/", tags=["Root"])
async def root():
    """Root endpoint with API information."""
    return {
        "name": "Autonomous AI Agent",
        "description": "AI agent that autonomously generates professional documents",
        "version": "1.0.0",
        "endpoints": {
            "health": "/health",
            "agent": "/agent (POST)",
            "docs": "/docs",
        },
        "models_available": [
            "llama-3.3-70b-versatile",
            "llama-3.1-70b-versatile",
            "llama-3.1-8b-instant",
            "gemma2-9b-it",
        ],
    }


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="0.0.0.0", port=8000)
