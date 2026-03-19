#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Parser hub and format-specific parsers for DigitalProfile."""

import os
import re
import json
from abc import ABC, abstractmethod
from typing import Dict, List, Optional, Any
from dataclasses import dataclass, field
import chardet


@dataclass
class ParsedDocument:
    """Parsed document content."""

    path: str
    content: str
    title: Optional[str] = None
    metadata: dict = field(default_factory=dict)
    sections: List[dict] = field(default_factory=list)
    links: List[str] = field(default_factory=list)
    code_blocks: List[str] = field(default_factory=list)

    def to_dict(self) -> dict:
        """Convert to dictionary."""
        return {
            "path": self.path,
            "content": self.content,
            "title": self.title,
            "metadata": self.metadata,
            "sections": self.sections,
            "links": self.links,
            "code_blocks": self.code_blocks,
        }


class BaseParser(ABC):
    """Base parser interface."""

    @abstractmethod
    def parse(self, file_path: str) -> ParsedDocument:
        """Parse file and return structured content."""
        pass

    def detect_encoding(self, file_path: str) -> str:
        """Detect file encoding.

        Args:
            file_path: Path to file

        Returns:
            Detected encoding (default: utf-8)
        """
        try:
            with open(file_path, "rb") as f:
                raw = f.read(10000)
                result = chardet.detect(raw)
                return result.get("encoding") or "utf-8"
        except Exception:
            return "utf-8"


class TextParser(BaseParser):
    """Plain text parser."""

    def parse(self, file_path: str) -> ParsedDocument:
        """Parse plain text file."""
        encoding = self.detect_encoding(file_path)

        try:
            with open(file_path, "r", encoding=encoding, errors="ignore") as f:
                content = f.read()
        except Exception as e:
            content = f"[Error reading file: {e}]"

        # Extract title from first line
        lines = content.strip().split("\n")
        title = lines[0][:100] if lines else os.path.basename(file_path)

        return ParsedDocument(
            path=file_path,
            content=content,
            title=title,
            metadata={"encoding": encoding, "lines": len(lines)},
        )


class MarkdownParser(BaseParser):
    """Markdown parser."""

    def parse(self, file_path: str) -> ParsedDocument:
        """Parse Markdown file."""
        encoding = self.detect_encoding(file_path)

        try:
            with open(file_path, "r", encoding=encoding, errors="ignore") as f:
                content = f.read()
        except Exception as e:
            content = f"[Error reading file: {e}]"

        # Extract title from first # heading
        title_match = re.search(r"^#\s+(.+)$", content, re.MULTILINE)
        title = title_match.group(1) if title_match else os.path.basename(file_path)

        # Extract sections
        sections = []
        for match in re.finditer(r"^(#{1,6})\s+(.+)$", content, re.MULTILINE):
            sections.append({
                "level": len(match.group(1)),
                "title": match.group(2),
            })

        # Extract code blocks
        code_blocks = re.findall(r"```[\w]*\n(.*?)```", content, re.DOTALL)

        # Extract links
        links = re.findall(r"\[([^\]]+)\]\(([^)]+)\)", content)

        return ParsedDocument(
            path=file_path,
            content=content,
            title=title,
            metadata={"encoding": encoding},
            sections=sections,
            links=[l[1] for l in links],
            code_blocks=code_blocks,
        )


class PDFParser(BaseParser):
    """PDF document parser."""

    def parse(self, file_path: str) -> ParsedDocument:
        """Parse PDF file."""
        content = ""

        try:
            import PyPDF2

            with open(file_path, "rb") as f:
                reader = PyPDF2.PdfReader(f)
                pages = len(reader.pages)

                for page in reader.pages:
                    text = page.extract_text()
                    if text:
                        content += text + "\n\n"

                title = (
                    reader.metadata.get("/Title", "")
                    if reader.metadata
                    else os.path.basename(file_path)
                )

                metadata = {
                    "pages": pages,
                    "title": title,
                }

        except ImportError:
            content = "[PyPDF2 not installed - install with: pip install PyPDF2]"
            title = os.path.basename(file_path)
            metadata = {"error": "PyPDF2 not installed"}
        except Exception as e:
            content = f"[Error parsing PDF: {e}]"
            title = os.path.basename(file_path)
            metadata = {"error": str(e)}

        return ParsedDocument(
            path=file_path,
            content=content.strip(),
            title=title or os.path.basename(file_path),
            metadata=metadata,
        )


class WordParser(BaseParser):
    """Word document parser."""

    def parse(self, file_path: str) -> ParsedDocument:
        """Parse Word document (.docx)."""
        content = ""
        metadata = {}

        try:
            from docx import Document

            doc = Document(file_path)

            # Extract text from paragraphs
            paragraphs = []
            for para in doc.paragraphs:
                if para.text.strip():
                    paragraphs.append(para.text)

            content = "\n\n".join(paragraphs)

            # Extract metadata
            core_props = doc.core_properties
            metadata = {
                "author": core_props.author or "",
                "title": core_props.title or "",
                "created": str(core_props.created) if core_props.created else "",
                "modified": str(core_props.modified) if core_props.modified else "",
            }

            title = metadata.get("title") or os.path.basename(file_path)

        except ImportError:
            content = "[python-docx not installed - install with: pip install python-docx]"
            title = os.path.basename(file_path)
            metadata = {"error": "python-docx not installed"}
        except Exception as e:
            content = f"[Error parsing Word document: {e}]"
            title = os.path.basename(file_path)
            metadata = {"error": str(e)}

        return ParsedDocument(
            path=file_path,
            content=content,
            title=title,
            metadata=metadata,
        )


class ExcelParser(BaseParser):
    """Excel spreadsheet parser."""

    def parse(self, file_path: str) -> ParsedDocument:
        """Parse Excel file (.xlsx)."""
        content = ""
        metadata = {}

        try:
            from openpyxl import load_workbook

            wb = load_workbook(file_path, data_only=True)

            all_content = []

            for sheet_name in wb.sheetnames:
                sheet = wb[sheet_name]
                sheet_content = [f"## Sheet: {sheet_name}"]

                for row in sheet.iter_rows(values_only=True):
                    if any(cell is not None for cell in row):
                        row_text = " | ".join(
                            str(cell) if cell is not None else ""
                            for cell in row
                        )
                        sheet_content.append(row_text)

                all_content.append("\n".join(sheet_content))

            content = "\n\n".join(all_content)
            metadata = {"sheets": wb.sheetnames}
            title = os.path.basename(file_path)

        except ImportError:
            content = "[openpyxl not installed - install with: pip install openpyxl]"
            title = os.path.basename(file_path)
            metadata = {"error": "openpyxl not installed"}
        except Exception as e:
            content = f"[Error parsing Excel file: {e}]"
            title = os.path.basename(file_path)
            metadata = {"error": str(e)}

        return ParsedDocument(
            path=file_path,
            content=content,
            title=title,
            metadata=metadata,
        )


class PowerPointParser(BaseParser):
    """PowerPoint presentation parser."""

    def parse(self, file_path: str) -> ParsedDocument:
        """Parse PowerPoint file (.pptx)."""
        content = ""
        metadata = {}

        try:
            from pptx import Presentation

            prs = Presentation(file_path)

            slides_content = []

            for i, slide in enumerate(prs.slides, 1):
                slide_content = [f"## Slide {i}"]

                for shape in slide.shapes:
                    if hasattr(shape, "text") and shape.text.strip():
                        slide_content.append(shape.text)

                slides_content.append("\n".join(slide_content))

            content = "\n\n".join(slides_content)
            metadata = {"slides": len(prs.slides)}
            title = os.path.basename(file_path)

        except ImportError:
            content = "[python-pptx not installed - install with: pip install python-pptx]"
            title = os.path.basename(file_path)
            metadata = {"error": "python-pptx not installed"}
        except Exception as e:
            content = f"[Error parsing PowerPoint file: {e}]"
            title = os.path.basename(file_path)
            metadata = {"error": str(e)}

        return ParsedDocument(
            path=file_path,
            content=content,
            title=title,
            metadata=metadata,
        )


class CodeParser(BaseParser):
    """Source code parser."""

    # Language-specific patterns
    LANGUAGE_PATTERNS = {
        "python": {
            "function": r"def\s+(\w+)\s*\([^)]*\)",
            "class": r"class\s+(\w+)",
            "import": r"import\s+(\w+)|from\s+(\w+)\s+import",
            "comment": r"#\s*(.+)$",
            "docstring": r'"""([\s\S]*?)"""|\'\'\'([\s\S]*?)\'\'\'',
        },
        "javascript": {
            "function": r"function\s+(\w+)|(\w+)\s*=\s*(?:async\s*)?\(",
            "class": r"class\s+(\w+)",
            "import": r"import\s+.*?from\s+['\"](.+?)['\"]",
            "comment": r"//\s*(.+)$",
        },
        "java": {
            "function": r"(?:public|private|protected)?\s+\w+\s+(\w+)\s*\(",
            "class": r"class\s+(\w+)",
            "import": r"import\s+([\w.]+)",
            "comment": r"//\s*(.+)$",
        },
    }

    def __init__(self, language: str = "python"):
        """Initialize code parser.

        Args:
            language: Programming language
        """
        self.language = language

    def parse(self, file_path: str) -> ParsedDocument:
        """Parse source code file."""
        encoding = self.detect_encoding(file_path)

        try:
            with open(file_path, "r", encoding=encoding, errors="ignore") as f:
                content = f.read()
        except Exception as e:
            content = f"[Error reading file: {e}]"

        # Extract title from class or filename
        title = os.path.basename(file_path)

        # Extract code elements
        patterns = self.LANGUAGE_PATTERNS.get(self.language, {})
        sections = []

        # Extract functions
        if "function" in patterns:
            for match in re.finditer(patterns["function"], content, re.MULTILINE):
                func_name = match.group(1) or match.group(2)
                if func_name:
                    sections.append({"type": "function", "name": func_name})

        # Extract classes
        if "class" in patterns:
            for match in re.finditer(patterns["class"], content, re.MULTILINE):
                sections.append({"type": "class", "name": match.group(1)})

        # Extract imports
        imports = []
        if "import" in patterns:
            for match in re.finditer(patterns["import"], content, re.MULTILINE):
                imp = match.group(1) or match.group(2)
                if imp:
                    imports.append(imp)

        return ParsedDocument(
            path=file_path,
            content=content,
            title=title,
            metadata={
                "language": self.language,
                "encoding": encoding,
                "imports": imports[:20],  # Limit imports
            },
            sections=sections,
        )


class ImageOCRParser(BaseParser):
    """Image OCR parser."""

    def __init__(self, language: str = "chi_sim+eng"):
        """Initialize OCR parser.

        Args:
            language: Tesseract language codes
        """
        self.language = language

    def parse(self, file_path: str) -> ParsedDocument:
        """Parse image with OCR."""
        content = ""
        metadata = {}

        try:
            import pytesseract
            from PIL import Image

            image = Image.open(file_path)
            content = pytesseract.image_to_string(image, lang=self.language)

            metadata = {
                "format": image.format,
                "size": image.size,
                "mode": image.mode,
            }

        except ImportError:
            content = "[pytesseract/Pillow not installed - install with: pip install pytesseract Pillow]"
            metadata = {"error": "pytesseract not installed"}
        except Exception as e:
            content = f"[Error in OCR: {e}]"
            metadata = {"error": str(e)}

        return ParsedDocument(
            path=file_path,
            content=content.strip(),
            title=os.path.basename(file_path),
            metadata=metadata,
        )


class JSONParser(BaseParser):
    """JSON file parser."""

    def parse(self, file_path: str) -> ParsedDocument:
        """Parse JSON file."""
        encoding = self.detect_encoding(file_path)

        try:
            with open(file_path, "r", encoding=encoding, errors="ignore") as f:
                data = json.load(f)

            content = json.dumps(data, indent=2, ensure_ascii=False)

            # Try to extract meaningful title
            if isinstance(data, dict):
                if "name" in data:
                    title = str(data["name"])
                elif "title" in data:
                    title = str(data["title"])
                else:
                    title = os.path.basename(file_path)
            else:
                title = os.path.basename(file_path)

            metadata = {"type": type(data).__name__}

        except Exception as e:
            content = f"[Error parsing JSON: {e}]"
            title = os.path.basename(file_path)
            metadata = {"error": str(e)}

        return ParsedDocument(
            path=file_path,
            content=content,
            title=title,
            metadata=metadata,
        )


class ParserHub:
    """Multi-format document parser hub."""

    def __init__(self, ocr_enabled: bool = True, ocr_language: str = "chi_sim+eng"):
        """Initialize parser hub.

        Args:
            ocr_enabled: Whether to enable OCR for images
            ocr_language: OCR language codes
        """
        self.parsers: Dict[str, BaseParser] = {
            ".txt": TextParser(),
            ".log": TextParser(),
            ".md": MarkdownParser(),
            ".markdown": MarkdownParser(),
            ".rst": TextParser(),
            ".pdf": PDFParser(),
            ".docx": WordParser(),
            ".xlsx": ExcelParser(),
            ".xls": ExcelParser(),
            ".pptx": PowerPointParser(),
            ".json": JSONParser(),
            # Code parsers
            ".py": CodeParser("python"),
            ".js": CodeParser("javascript"),
            ".ts": CodeParser("javascript"),
            ".java": CodeParser("java"),
            ".c": CodeParser("c"),
            ".cpp": CodeParser("cpp"),
            ".h": CodeParser("c"),
            ".hpp": CodeParser("cpp"),
            ".go": CodeParser("go"),
            ".rs": CodeParser("rust"),
            ".rb": CodeParser("ruby"),
            ".php": CodeParser("php"),
        }

        # OCR parser (optional)
        self.ocr_enabled = ocr_enabled
        self.ocr_language = ocr_language
        if ocr_enabled:
            self.parsers[".png"] = ImageOCRParser(ocr_language)
            self.parsers[".jpg"] = ImageOCRParser(ocr_language)
            self.parsers[".jpeg"] = ImageOCRParser(ocr_language)

    def get_parser(self, extension: str) -> Optional[BaseParser]:
        """Get parser for file extension.

        Args:
            extension: File extension (with dot)

        Returns:
            Parser instance or None if not supported
        """
        return self.parsers.get(extension.lower())

    def parse(self, file_path: str) -> ParsedDocument:
        """Parse file with appropriate parser.

        Args:
            file_path: Path to file

        Returns:
            ParsedDocument with extracted content
        """
        extension = os.path.splitext(file_path)[1].lower()
        parser = self.get_parser(extension)

        if parser is None:
            # Default to text parser
            parser = TextParser()

        return parser.parse(file_path)

    def is_supported(self, extension: str) -> bool:
        """Check if extension is supported.

        Args:
            extension: File extension (with dot)

        Returns:
            True if supported
        """
        return extension.lower() in self.parsers

    @property
    def supported_extensions(self) -> List[str]:
        """Get list of supported extensions."""
        return list(self.parsers.keys())
