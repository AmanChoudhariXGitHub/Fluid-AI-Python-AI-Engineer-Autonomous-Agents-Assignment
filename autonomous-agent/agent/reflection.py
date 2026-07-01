"""Reflection agent that reviews and autonomously improves document content."""

import logging
from typing import Dict, Any, Tuple
from agent.llm import GroqLLM

logger = logging.getLogger(__name__)


class Reflection:
    """Reviews content and autonomously improves problematic sections."""

    def __init__(self, llm: GroqLLM):
        self.llm = llm
        self.max_iterations = 2  # Maximum regeneration iterations

    def review_and_improve(
        self,
        document_type: str,
        sections: Dict[str, Any],
        content_summary: str,
    ) -> Tuple[Dict[str, Any], Dict[str, Any]]:
        """
        Review content and autonomously regenerate problematic sections.

        Args:
            document_type: Type of document
            sections: Generated sections dictionary
            content_summary: The generated content

        Returns:
            Tuple of (review_results, updated_sections)
        """
        logger.info(f"Reviewing {document_type} content")

        # Initial review
        review = self._review_content(document_type, content_summary)
        logger.info(f"Review complete - Confidence: {review['confidence_score']}")

        if review["is_complete"] and review["confidence_score"] >= 0.85:
            logger.info("✓ Content is complete and high quality")
            return review, sections

        # Iteratively improve problematic sections
        updated_sections = sections.copy()
        iteration = 1

        while not review["is_complete"] and iteration <= self.max_iterations:
            logger.info(f"Starting improvement iteration {iteration}/{self.max_iterations}")

            problematic_sections = review.get("problematic_sections", [])
            if not problematic_sections:
                logger.info("No specific sections identified for improvement")
                break

            # Regenerate only affected sections
            for section_name in problematic_sections:
                if section_name in updated_sections:
                    logger.info(f"Regenerating: {section_name}")
                    improved_content = self._regenerate_section(
                        document_type,
                        section_name,
                        updated_sections[section_name],
                    )

                    # Merge improved content with existing
                    updated_sections[section_name].update(improved_content)
                    logger.info(f"✓ {section_name} improved")

            # Re-review after improvements
            updated_summary = "\n\n".join([
                f"{k}: {v.get('content', '')}"
                for k, v in updated_sections.items()
            ])
            review = self._review_content(document_type, updated_summary)
            logger.info(f"Re-review confidence: {review['confidence_score']}")

            iteration += 1

        logger.info(f"Reflection complete - Final confidence: {review['confidence_score']}")
        return review, updated_sections

    def _review_content(self, document_type: str, content_summary: str) -> Dict[str, Any]:
        """
        Review generated content for quality and completeness.

        Args:
            document_type: Type of document
            content_summary: The generated content

        Returns:
            Dictionary with review results
        """
        # Load reflection prompt template
        with open("prompts/reflection.txt", "r") as f:
            prompt_template = f.read()

        prompt = prompt_template.format(
            document_type=document_type,
            content=content_summary[:3000],  # Truncate for token limits
        )

        system_prompt = "You are a document quality assurance expert. Return valid JSON only with is_complete, improvements, confidence_score, and problematic_sections (list of section names)."
        response = self.llm.call(
            prompt=prompt,
            system_prompt=system_prompt,
            json_mode=True,
            temperature=0.5,
        )

        try:
            parsed = self.llm.parse_json(response)
            return {
                "is_complete": parsed.get("is_complete", True),
                "improvements": parsed.get("improvements", []),
                "confidence_score": parsed.get("confidence_score", 0.9),
                "problematic_sections": parsed.get("problematic_sections", []),
            }

        except ValueError as e:
            logger.error(f"Failed to parse reflection response: {e}")
            return {
                "is_complete": True,
                "improvements": [],
                "confidence_score": 0.8,
                "problematic_sections": [],
            }

    def _regenerate_section(
        self,
        document_type: str,
        section_name: str,
        section_data: Dict[str, Any],
    ) -> Dict[str, Any]:
        """
        Regenerate a specific section to improve quality.

        Args:
            document_type: Type of document
            section_name: Name of section to regenerate
            section_data: Current section data

        Returns:
            Improved section data
        """
        try:
            prompt = f"""Improve and expand the following {document_type} section:

Section: {section_name}
Current Content: {section_data.get('content', '')[:500]}

Please provide an improved version with better structure, more detail, and professional language.
Return valid JSON only with: improved_content, subsections, and key_points."""

            system_prompt = "You are an expert document writer. Return valid JSON only."
            response = self.llm.call(
                prompt=prompt,
                system_prompt=system_prompt,
                json_mode=True,
                temperature=0.6,
            )

            parsed = self.llm.parse_json(response)
            return {
                "content": parsed.get("improved_content", section_data.get("content", "")),
                "subsections": parsed.get("subsections", section_data.get("subsections", [])),
                "key_points": parsed.get("key_points", section_data.get("key_points", [])),
            }

        except Exception as e:
            logger.error(f"Failed to regenerate section {section_name}: {e}")
            return section_data

    def review(self, document_type: str, content_summary: str) -> Dict[str, Any]:
        """
        Simple review method for backwards compatibility.

        Args:
            document_type: Type of document
            content_summary: The generated content

        Returns:
            Dictionary with review results
        """
        return self._review_content(document_type, content_summary)
