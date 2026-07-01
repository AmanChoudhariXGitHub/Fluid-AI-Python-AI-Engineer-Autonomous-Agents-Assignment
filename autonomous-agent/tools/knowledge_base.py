"""Mock knowledge base and utility functions for content generation."""

import logging

logger = logging.getLogger(__name__)


class KnowledgeBase:
    """Provides mock data and context for document generation."""

    # Default business context
    COMPANY_INFO = {
        "name": "Acme Corporation",
        "industry": "Technology Consulting",
        "founded": "2015",
        "location": "San Francisco, CA",
        "employees": "250+",
        "mission": "Delivering innovative solutions that drive business transformation",
    }

    # Common document templates
    DOCUMENT_TEMPLATES = {
        "Business Proposal": {
            "sections": [
                "Executive Summary",
                "Problem Statement",
                "Proposed Solution",
                "Implementation Timeline",
                "Investment Required",
                "Expected ROI",
                "Terms and Conditions",
            ]
        },
        "Meeting Minutes": {
            "sections": [
                "Meeting Overview",
                "Attendees",
                "Agenda Items",
                "Discussion Summary",
                "Action Items",
                "Next Steps",
                "Follow-up Date",
            ]
        },
        "Project Plan": {
            "sections": [
                "Project Overview",
                "Objectives and Scope",
                "Deliverables",
                "Timeline and Milestones",
                "Resource Allocation",
                "Risk Assessment",
                "Success Metrics",
            ]
        },
        "Technical Design": {
            "sections": [
                "Overview",
                "Architecture",
                "System Components",
                "Data Flow",
                "Security Considerations",
                "Performance Optimization",
                "Deployment Strategy",
            ]
        },
        "Product Specification": {
            "sections": [
                "Product Vision",
                "Target Audience",
                "Core Features",
                "User Stories",
                "Technical Requirements",
                "Success Criteria",
                "Roadmap",
            ]
        },
        "SOP": {
            "sections": [
                "Purpose",
                "Scope",
                "Definitions",
                "Step-by-Step Procedure",
                "Responsibilities",
                "Quality Control",
                "Documentation",
            ]
        },
        "Business Report": {
            "sections": [
                "Executive Summary",
                "Introduction",
                "Current State Analysis",
                "Findings and Insights",
                "Recommendations",
                "Implementation Plan",
                "Conclusion",
            ]
        },
    }

    @classmethod
    def get_company_info(cls) -> dict:
        """Get mock company information."""
        return cls.COMPANY_INFO

    @classmethod
    def get_template(cls, document_type: str) -> dict:
        """Get template for document type."""
        return cls.DOCUMENT_TEMPLATES.get(
            document_type,
            {"sections": ["Overview", "Details", "Conclusion"]},
        )

    @classmethod
    def get_contextual_data(cls, keyword: str) -> dict:
        """Get mock data based on keyword."""
        mock_data = {
            "budget": {
                "total": "$500,000",
                "allocation": "40% Development, 30% Infrastructure, 20% Testing, 10% Deployment",
            },
            "timeline": {
                "start": "Q3 2024",
                "end": "Q2 2025",
                "duration": "12 months",
            },
            "team": {
                "size": "8-10 members",
                "roles": "Project Manager, Tech Lead, 2 Senior Developers, 3 Junior Developers, QA Engineer, DevOps",
            },
            "metrics": {
                "success_rate": "95%",
                "customer_satisfaction": "4.8/5.0",
                "performance_improvement": "40% faster",
            },
        }

        return mock_data.get(keyword.lower(), {})

    @classmethod
    def get_enriched_context(cls, document_type: str, user_request: str) -> str:
        """
        Get enriched context for LLM prompts (lightweight RAG).

        Args:
            document_type: Type of document being generated
            user_request: The user's original request

        Returns:
            Enriched context string with templates and company data
        """
        company = cls.get_company_info()
        template = cls.get_template(document_type)

        context_parts = [
            f"## Document Context",
            f"Company: {company['name']}",
            f"Industry: {company['industry']}",
            f"Mission: {company['mission']}",
            f"",
            f"## Template Structure",
            f"Document Type: {document_type}",
            f"Expected Sections: {', '.join(template['sections'])}",
            f"",
            f"## User Request",
            f"{user_request}",
        ]

        return "\n".join(context_parts)

    @classmethod
    def inject_context(
        cls,
        prompt: str,
        document_type: str,
        user_request: str,
    ) -> str:
        """
        Inject enriched context into LLM prompt (lightweight RAG system).

        Args:
            prompt: Original prompt
            document_type: Type of document
            user_request: User's request

        Returns:
            Prompt enriched with context
        """
        enriched_context = cls.get_enriched_context(document_type, user_request)

        return f"""{enriched_context}

---

{prompt}"""
