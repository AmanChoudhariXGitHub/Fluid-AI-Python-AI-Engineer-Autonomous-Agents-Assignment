"""Planner agent that creates execution plan for document generation."""

import logging
from typing import List
from agent.llm import GroqLLM
from models.schemas import PlannerOutput, Task

logger = logging.getLogger(__name__)


class Planner:
    """Plans document generation based on user request."""

    def __init__(self, llm: GroqLLM):
        self.llm = llm

    def plan(self, request: str) -> PlannerOutput:
        """
        Create structured execution plan for document generation.

        Args:
            request: User's natural language request

        Returns:
            PlannerOutput with document type, assumptions, and structured tasks
        """
        logger.info(f"Planning for request: {request}")

        # Load planner prompt
        with open("prompts/planner.txt", "r", encoding="utf-8") as f:
            prompt_template = f.read()

        print("\n================ PROMPT TEMPLATE ================\n")
        print(prompt_template)
        print("\n=================================================\n")

        try:
            prompt = prompt_template.format(request=request)
        except Exception as e:
            print("=" * 80)
            print(type(e))
            print(repr(e))
            print("Prompt repr:")
            print(repr(prompt_template))
            print("=" * 80)
            raise

        # Call LLM
        system_prompt = "You are an expert document planning agent. Return valid JSON only with document_type, assumptions, and task_specs (list of objects with name, tool, reason)."
        response = self.llm.call(
            prompt=prompt,
            system_prompt=system_prompt,
            json_mode=True,
            temperature=0.5,
        )

        # Parse response
        try:
            parsed = self.llm.parse_json(response)
            document_type = self._extract_document_type(parsed, request)
            assumptions = self._extract_assumptions(parsed)
            task_specs = self._extract_task_specs(parsed)

            # Convert task specs to structured Task objects with tool selection
            tasks = self._create_tasks_from_specs(task_specs)

            logger.info(f"Plan created: {document_type}")
            logger.info(f"Generated {len(tasks)} structured tasks")
            for task in tasks:
                logger.info(f"  Task {task.id}: {task.name} → {task.tool}")

            return PlannerOutput(
                document_type=document_type,
                assumptions=assumptions,
                tasks=tasks,
            )
        except ValueError as e:
            logger.error(f"Failed to parse planner response: {e}")
            return self._fallback_plan(request)

    def _create_tasks_from_specs(self, task_specs: List[dict]) -> List[Task]:
        """
        Convert task specs from LLM into structured Task objects with tool selection.

        Args:
            task_specs: List of task specifications from planner

        Returns:
            List of Task objects with metadata
        """
        tasks = []

        for idx, spec in enumerate(task_specs, 1):
            if isinstance(spec, dict):
                task_name = spec.get("name", f"Task {idx}")
                reason = spec.get("reason", "")
                tool = spec.get("tool")
            else:
                task_name = str(spec)
                reason = ""
                tool = None

            # Intelligent tool selection based on task name
            selected_tool = tool or self._select_tool_for_task(task_name, reason)

            task = Task(
                id=idx,
                name=task_name,
                tool=selected_tool,
                priority=self._calculate_priority(idx, len(task_specs)),
                estimated_time=self._estimate_time(selected_tool),
                depends_on=self._infer_dependencies(idx, len(task_specs)),
                status="pending",
                reason=reason or self._default_reason(selected_tool),
            )
            tasks.append(task)

        return tasks

    def _extract_document_type(self, parsed: dict, request: str) -> str:
        """Extract a document type from parsed planner output or infer a fallback."""
        document_type = parsed.get("document_type") or parsed.get("doc_type") or parsed.get("documentType")
        if isinstance(document_type, str) and document_type.strip():
            return document_type.strip()
        return self._infer_document_type(request)

    def _infer_document_type(self, request: str) -> str:
        """Infer a document type from the request text."""
        request_lower = request.lower()
        if "proposal" in request_lower:
            return "Business Proposal"
        if "plan" in request_lower:
            return "Project Plan"
        if "minutes" in request_lower:
            return "Meeting Minutes"
        if "spec" in request_lower or "specification" in request_lower:
            return "Product Specification"
        if "design" in request_lower:
            return "Technical Design"
        if "sop" in request_lower:
            return "SOP"
        return "Business Report"

    def _extract_assumptions(self, parsed: dict) -> List[str]:
        """Extract assumptions from planner output."""
        assumptions = parsed.get("assumptions", [])
        if isinstance(assumptions, str):
            return [assumptions]
        if isinstance(assumptions, list):
            return [str(item) for item in assumptions if item]
        return []

    def _extract_task_specs(self, parsed: dict) -> List[dict]:
        """Extract task specs from planner output regardless of schema variant."""
        raw_tasks = parsed.get("task_specs")
        if raw_tasks is None:
            raw_tasks = parsed.get("tasks", [])

        if not isinstance(raw_tasks, list):
            return []

        normalized_tasks = []
        for item in raw_tasks:
            if isinstance(item, dict):
                normalized_tasks.append(
                    {
                        "name": item.get("name") or item.get("task") or item.get("title") or "Untitled task",
                        "reason": item.get("reason") or item.get("description") or "",
                        "tool": item.get("tool"),
                    }
                )
            elif isinstance(item, str) and item.strip():
                normalized_tasks.append({"name": item.strip(), "reason": "", "tool": None})

        return normalized_tasks

    def _fallback_plan(self, request: str) -> PlannerOutput:
        """Create a deterministic fallback plan when the LLM response is unusable."""
        document_type = self._infer_document_type(request)
        fallback_tasks = [
            {"name": f"Define the {document_type.lower()} objectives", "reason": "Establish the document purpose and scope.", "tool": "llm_tool"},
            {"name": "Gather supporting details and assumptions", "reason": "Collect the required business context.", "tool": "llm_tool"},
            {"name": "Draft the document structure and content", "reason": "Create the core narrative and sections.", "tool": "llm_tool"},
        ]
        return PlannerOutput(
            document_type=document_type,
            assumptions=["Assumptions were inferred from the user request because the planner response was malformed."],
            tasks=self._create_tasks_from_specs(fallback_tasks),
        )

    def _select_tool_for_task(self, task_name: str, reason: str) -> str:
        """Select appropriate tool based on task name and content."""
        task_lower = task_name.lower()
        reason_lower = reason.lower() if reason else ""

        # Pattern-based tool selection
        if any(word in task_lower for word in ["timeline", "schedule", "milestone", "phase", "deadline"]):
            return "timeline_tool"
        elif any(word in task_lower for word in ["budget", "cost", "investment", "financial", "pricing"]):
            return "budget_tool"
        elif any(word in task_lower for word in ["template", "structure", "format", "layout", "outline"]):
            return "template_tool"
        elif "deterministic" in reason_lower or "structured data" in reason_lower:
            # Use deterministic tools when reason indicates structured content
            if "timeline" in reason_lower:
                return "timeline_tool"
            elif "budget" in reason_lower:
                return "budget_tool"

        # Default to LLM for complex content
        return "llm_tool"

    def _calculate_priority(self, task_idx: int, total_tasks: int) -> int:
        """Calculate task priority based on position."""
        if task_idx == 1:
            return 1  # First task is highest priority
        elif task_idx <= total_tasks // 2:
            return 2
        else:
            return 3

    def _estimate_time(self, tool: str) -> str:
        """Estimate execution time based on tool."""
        estimates = {
            "timeline_tool": "2s",
            "budget_tool": "2s",
            "template_tool": "1s",
            "llm_tool": "5-8s",
        }
        return estimates.get(tool, "5s")

    def _infer_dependencies(self, task_idx: int, total_tasks: int) -> List[int]:
        """Infer task dependencies based on position."""
        # First task has no dependencies
        if task_idx == 1:
            return []
        # Most tasks depend on previous tasks
        return [task_idx - 1]

    def _default_reason(self, tool: str) -> str:
        """Generate default reason for tool selection."""
        reasons = {
            "timeline_tool": "Timeline generation is deterministic and does not require an LLM.",
            "budget_tool": "Budget calculation is deterministic and does not require an LLM.",
            "template_tool": "Template application is structural and does not require an LLM.",
            "llm_tool": "Complex content generation requiring language model reasoning.",
        }
        return reasons.get(tool, "Appropriate tool selected for this task.")
