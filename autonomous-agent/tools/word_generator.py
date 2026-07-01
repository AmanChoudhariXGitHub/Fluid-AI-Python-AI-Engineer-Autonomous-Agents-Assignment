"""Generate professional Word documents (.docx)."""

import logging
from datetime import datetime
from typing import Dict, Any
from pathlib import Path
from docx import Document
from docx.shared import Pt, RGBColor, Inches
from docx.enum.text import WD_ALIGN_PARAGRAPH

logger = logging.getLogger(__name__)


class WordGenerator:
    """Generates professional Word documents."""

    def __init__(self, output_dir: str = "outputs"):
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(exist_ok=True)

    def generate(
        self,
        document_type: str,
        sections: Dict[str, Any],
        assumptions: list,
        tasks: list,
    ) -> str:
        """
        Generate a professional Word document.

        Args:
            document_type: Type of document
            sections: Dictionary of document sections
            assumptions: List of assumptions made
            tasks: List of tasks executed

        Returns:
            Path to generated document
        """
        logger.info(f"Generating {document_type} document")

        doc = Document()

        # Set default font
        style = doc.styles["Normal"]
        font = style.font
        font.name = "Calibri"
        font.size = Pt(11)

        # Title
        title = doc.add_paragraph()
        title_run = title.add_run(document_type)
        title_run.font.size = Pt(28)
        title_run.font.bold = True
        title_run.font.color.rgb = RGBColor(0, 51, 102)
        title.alignment = WD_ALIGN_PARAGRAPH.CENTER

        # Metadata
        metadata = doc.add_paragraph()
        metadata.add_run(f"Generated: {datetime.now().strftime('%B %d, %Y')}").italic = (
            True
        )
        metadata.alignment = WD_ALIGN_PARAGRAPH.CENTER

        # Assumptions section
        if assumptions:
            doc.add_heading("Assumptions", level=1)
            for assumption in assumptions:
                doc.add_paragraph(assumption, style="List Bullet")

        # Tasks section
        if tasks:
            doc.add_heading("Execution Plan", level=1)
            for idx, task in enumerate(tasks, 1):
                doc.add_paragraph(f"{task}", style="List Number")

        # Main content sections
        doc.add_page_break()
        doc.add_heading("Document Content", level=1)

        for section_title, section_data in sections.items():
            doc.add_heading(section_title, level=2)

            # Add main content
            if isinstance(section_data, dict):
                content = section_data.get("content", "")
                subsections = section_data.get("subsections", [])
                key_points = section_data.get("key_points", [])

                if content:
                    doc.add_paragraph(content)

                if key_points:
                    doc.add_heading("Key Points", level=3)
                    for point in key_points:
                        doc.add_paragraph(point, style="List Bullet")

                if subsections:
                    doc.add_heading("Details", level=3)
                    for subsection in subsections:
                        doc.add_paragraph(subsection, style="List Bullet")
            else:
                doc.add_paragraph(str(section_data))

        # Footer
        section = doc.sections[0]
        footer = section.footer
        footer_paragraph = footer.paragraphs[0]
        footer_paragraph.text = f"Document Type: {document_type} | Generated on {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"
        footer_paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER

        # Save document
        filename = (
            f"{document_type.lower().replace(' ', '_')}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.docx"
        )
        filepath = self.output_dir / filename

        doc.save(str(filepath))
        logger.info(f"Document saved to {filepath}")

        return str(filepath)
