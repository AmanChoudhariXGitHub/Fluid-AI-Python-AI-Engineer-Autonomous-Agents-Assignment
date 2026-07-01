"""Executor agent that generates document content with tool orchestration."""

import logging
from typing import Dict, List, Any
from agent.llm import GroqLLM
from tools.tool_router import ToolRouter
from tools.knowledge_base import KnowledgeBase

logger = logging.getLogger(__name__)


class Executor:
    """Executes tasks to generate document content using orchestrated tools."""

    def __init__(self, llm: GroqLLM):
        self.llm = llm
        self.tool_router = ToolRouter(llm)
        self.kb = KnowledgeBase()

    def execute_tasks(
        self,
        original_request: str,
        document_type: str,
        tasks: List[Any],  # Now accepts structured Task objects
    ) -> Dict[str, Any]:
        """
        Execute structured tasks using appropriate tools with knowledge enrichment.

        Args:
            original_request: The original user request
            document_type: Type of document to generate
            tasks: List of Task objects with metadata

        Returns:
            Dictionary containing all generated sections
        """
        logger.info(f"Executing {len(tasks)} structured tasks for {document_type}")

        sections = {}
        content_parts = []
        tools_used = set()

        # Prepare execution context
        context = {
            "original_request": original_request,
            "document_type": document_type,
            "tasks": [task.name for task in tasks],
            "company_info": self.kb.get_company_info(),
            "template": self.kb.get_template(document_type),
        }

        for idx, task in enumerate(tasks):
            logger.info(f"[{idx + 1}/{len(tasks)}] Executing: {task.name} → {task.tool}")

            # Execute task with selected tool
            try:
                result = self.tool_router.execute(task.dict(), context)
                tools_used.add(task.tool)

                section_title = result.get("section_title", f"Section {idx + 1}")
                content = result.get("content", "")
                subsections = result.get("subsections", [])
                key_points = result.get("key_points", [])

                sections[section_title] = {
                    "content": content,
                    "subsections": subsections,
                    "key_points": key_points,
                    "task": task.name,
                    "tool_used": task.tool,
                }

                content_parts.append(f"{section_title}: {content}")
                logger.info(f"✓ {section_title} (via {task.tool})")

            except Exception as e:
                logger.error(f"Failed to execute task {task.name}: {e}")
                sections[f"Section {idx + 1}"] = {
                    "content": f"Error: {str(e)}",
                    "subsections": [],
                    "key_points": [],
                    "task": task.name,
                    "tool_used": task.tool,
                }

        content_summary = "\n\n".join(content_parts)

        # Log tool usage statistics
        logger.info(f"Tools used: {', '.join(sorted(tools_used))}")

        return {
            "sections": sections,
            "content_summary": content_summary,
            "tools_used": list(tools_used),
        }
