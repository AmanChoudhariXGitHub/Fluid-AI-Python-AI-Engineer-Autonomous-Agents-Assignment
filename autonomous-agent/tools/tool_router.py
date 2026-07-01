"""Tool router for selecting appropriate execution tools based on task type."""

import logging
from typing import Dict, Any
from abc import ABC, abstractmethod

logger = logging.getLogger(__name__)


class BaseTool(ABC):
    """Base class for all execution tools."""

    @abstractmethod
    def execute(self, task: Dict[str, Any], context: Dict[str, Any]) -> Dict[str, Any]:
        """
        Execute a task and return results.

        Args:
            task: Task object with id, name, tool, priority, etc.
            context: Execution context including request, document_type, etc.

        Returns:
            Dictionary with execution results
        """
        pass


class TimelineTool(BaseTool):
    """Deterministic tool for generating timeline information."""

    def execute(self, task: Dict[str, Any], context: Dict[str, Any]) -> Dict[str, Any]:
        """Generate timeline content deterministically."""
        logger.info(f"TimelineTool executing: {task['name']}")

        # Deterministic timeline generation based on context
        phases = [
            {
                "phase": "Planning & Design",
                "duration": "2-3 weeks",
                "activities": ["Requirements gathering", "Architecture design", "Resource allocation"],
            },
            {
                "phase": "Development",
                "duration": "4-6 weeks",
                "activities": ["Core development", "Module integration", "Code review"],
            },
            {
                "phase": "Testing & QA",
                "duration": "2-3 weeks",
                "activities": ["Unit testing", "Integration testing", "UAT", "Bug fixes"],
            },
            {
                "phase": "Deployment",
                "duration": "1-2 weeks",
                "activities": ["Production setup", "Data migration", "Rollout", "Monitoring"],
            },
        ]

        return {
            "section_title": "Implementation Timeline",
            "content": self._format_timeline(phases),
            "subsections": [p["phase"] for p in phases],
            "key_points": ["4-phase approach", "12-14 weeks total", "Iterative delivery"],
        }

    @staticmethod
    def _format_timeline(phases: list) -> str:
        """Format timeline phases into readable content."""
        lines = []
        for phase in phases:
            lines.append(f"**{phase['phase']}** ({phase['duration']})")
            for activity in phase['activities']:
                lines.append(f"  - {activity}")
        return "\n".join(lines)


class BudgetTool(BaseTool):
    """Deterministic tool for generating budget information."""

    def execute(self, task: Dict[str, Any], context: Dict[str, Any]) -> Dict[str, Any]:
        """Generate budget content deterministically."""
        logger.info(f"BudgetTool executing: {task['name']}")

        budget_breakdown = {
            "Personnel": {"percentage": 45, "description": "Development team, QA, PM"},
            "Infrastructure": {"percentage": 25, "description": "Cloud services, hosting, databases"},
            "Tools & Licenses": {"percentage": 15, "description": "Development tools, testing platforms"},
            "Contingency": {"percentage": 15, "description": "Buffer for unexpected costs"},
        }

        total_budget = "$500,000"

        return {
            "section_title": "Budget Breakdown",
            "content": self._format_budget(budget_breakdown, total_budget),
            "subsections": list(budget_breakdown.keys()),
            "key_points": ["Total: $500,000", "45% on personnel", "Clear cost allocation"],
        }

    @staticmethod
    def _format_budget(breakdown: dict, total: str) -> str:
        """Format budget breakdown into readable content."""
        lines = [f"**Total Project Budget: {total}**\n"]
        for category, details in breakdown.items():
            amount = (int(total.replace("$", "").replace(",", "")) * details["percentage"]) // 100
            lines.append(f"**{category}** ({details['percentage']}% - ${amount:,})")
            lines.append(f"  {details['description']}")
        return "\n".join(lines)


class TemplateTool(BaseTool):
    """Deterministic tool for applying document templates."""

    def execute(self, task: Dict[str, Any], context: Dict[str, Any]) -> Dict[str, Any]:
        """Apply template structure to document."""
        logger.info(f"TemplateTool executing: {task['name']}")

        from tools.knowledge_base import KnowledgeBase

        doc_type = context.get("document_type", "Business Report")
        template = KnowledgeBase.get_template(doc_type)

        return {
            "section_title": "Document Structure",
            "content": f"This {doc_type} follows a proven structure with {len(template['sections'])} key sections: {', '.join(template['sections'][:3])}... ensuring comprehensive coverage.",
            "subsections": template.get("sections", []),
            "key_points": [f"{len(template['sections'])} sections", "Standard structure", "Best practices"],
        }


class LLMTool(BaseTool):
    """LLM-based tool for complex content generation."""

    def __init__(self, llm):
        """Initialize with LLM instance."""
        self.llm = llm

    def execute(self, task: Dict[str, Any], context: Dict[str, Any]) -> Dict[str, Any]:
        """Generate content using LLM."""
        logger.info(f"LLMTool executing: {task['name']}")

        from tools.knowledge_base import KnowledgeBase

        # Enrich context with knowledge base data
        company_info = KnowledgeBase.get_company_info()
        template = KnowledgeBase.get_template(context.get("document_type", "Business Report"))

        # Load executor prompt
        with open("prompts/executor.txt", "r") as f:
            prompt_template = f.read()

        prompt = prompt_template.format(
            document_type=context.get("document_type", "Business Report"),
            original_request=context.get("original_request", ""),
            tasks="\n- ".join(context.get("tasks", [])),
            current_task=task.get("name", ""),
        )

        # Call LLM with enriched context
        system_prompt = "You are an expert document writer. Return valid JSON only with section_title, content, subsections, and key_points."
        response = self.llm.call(
            prompt=prompt,
            system_prompt=system_prompt,
            json_mode=True,
            temperature=0.7,
        )

        try:
            parsed = self.llm.parse_json(response)
            return {
                "section_title": parsed.get("section_title", task.get("name", "Section")),
                "content": parsed.get("content", ""),
                "subsections": parsed.get("subsections", []),
                "key_points": parsed.get("key_points", []),
            }
        except ValueError as e:
            logger.error(f"Failed to parse LLM response: {e}")
            return {
                "section_title": task.get("name", "Section"),
                "content": "Error generating content",
                "subsections": [],
                "key_points": [],
            }


class ToolRouter:
    """Routes tasks to appropriate execution tools."""

    def __init__(self, llm):
        """Initialize router with available tools."""
        self.tools: Dict[str, BaseTool] = {
            "timeline_tool": TimelineTool(),
            "budget_tool": BudgetTool(),
            "template_tool": TemplateTool(),
            "llm_tool": LLMTool(llm),
        }
        self.llm = llm

    def select_tool(self, task: Dict[str, Any]) -> BaseTool:
        """
        Select appropriate tool based on task type.

        Args:
            task: Task object with tool field

        Returns:
            Selected BaseTool instance
        """
        tool_name = task.get("tool", "llm_tool").lower()

        if tool_name not in self.tools:
            logger.warning(f"Unknown tool '{tool_name}', defaulting to LLM")
            return self.tools["llm_tool"]

        logger.info(f"Selected tool: {tool_name} for task: {task.get('name', 'unknown')}")
        return self.tools[tool_name]

    def execute(self, task: Dict[str, Any], context: Dict[str, Any]) -> Dict[str, Any]:
        """
        Execute a task using the selected tool.

        Args:
            task: Task to execute
            context: Execution context

        Returns:
            Task execution result
        """
        tool = self.select_tool(task)
        result = tool.execute(task, context)

        # Add task metadata to result
        result["task_id"] = task.get("id")
        result["task_name"] = task.get("name")
        result["tool_used"] = task.get("tool")

        return result
