#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Test suite for DigitalProfile.py
"""

import unittest
import os
import sys
import tempfile
import json
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


class TestConfig(unittest.TestCase):
    """Test configuration module."""

    def test_config_initialization(self):
        """Test configuration initialization."""
        from digitalprofile.config import Config
        config = Config()
        self.assertIsNotNone(config)

    def test_config_defaults(self):
        """Test default configuration values."""
        from digitalprofile.config import Config
        config = Config()
        self.assertEqual(config.get("embedding", "chunk_size", default=500), 500)


class TestFileScanner(unittest.TestCase):
    """Test file scanner module."""

    def test_scanner_initialization(self):
        """Test scanner initialization."""
        from digitalprofile.scanner import FileScanner
        scanner = FileScanner()
        self.assertIsNotNone(scanner)

    def test_should_exclude(self):
        """Test exclusion patterns."""
        from digitalprofile.scanner import FileScanner
        scanner = FileScanner()

        # Should exclude system directories
        self.assertTrue(scanner.should_exclude("C:\\Windows\\System32"))
        self.assertTrue(scanner.should_exclude("/usr/bin/test"))

        # Should not exclude user directories
        self.assertFalse(scanner.should_exclude("/home/user/Documents/test.txt"))

    def test_is_supported(self):
        """Test supported extensions."""
        from digitalprofile.scanner import FileScanner
        scanner = FileScanner()

        self.assertTrue(scanner.is_supported(".txt"))
        self.assertTrue(scanner.is_supported(".pdf"))
        self.assertTrue(scanner.is_supported(".py"))
        self.assertFalse(scanner.is_supported(".exe"))


class TestParserHub(unittest.TestCase):
    """Test parser hub module."""

    def test_parser_hub_initialization(self):
        """Test parser hub initialization."""
        from digitalprofile.parser_hub import ParserHub
        parser = ParserHub(ocr_enabled=False)
        self.assertIsNotNone(parser)

    def test_supported_extensions(self):
        """Test supported extensions list."""
        from digitalprofile.parser_hub import ParserHub
        parser = ParserHub(ocr_enabled=False)

        self.assertIn(".txt", parser.supported_extensions)
        self.assertIn(".md", parser.supported_extensions)
        self.assertIn(".pdf", parser.supported_extensions)

    def test_text_parser(self):
        """Test text file parsing."""
        from digitalprofile.parser_hub import ParserHub, TextParser

        with tempfile.NamedTemporaryFile(mode='w', suffix='.txt', delete=False) as f:
            f.write("Test content\nLine 2\nLine 3")
            temp_path = f.name

        try:
            parser = ParserHub(ocr_enabled=False)
            doc = parser.parse(temp_path)

            self.assertIn("Test content", doc.content)
            self.assertIsNotNone(doc.title)
        finally:
            os.unlink(temp_path)

    def test_markdown_parser(self):
        """Test markdown file parsing."""
        from digitalprofile.parser_hub import ParserHub

        with tempfile.NamedTemporaryFile(mode='w', suffix='.md', delete=False) as f:
            f.write("# Test Title\n\nContent here")
            temp_path = f.name

        try:
            parser = ParserHub(ocr_enabled=False)
            doc = parser.parse(temp_path)

            self.assertIn("Test Title", doc.content)
            self.assertEqual(doc.title, "Test Title")
        finally:
            os.unlink(temp_path)


class TestDocumentChunker(unittest.TestCase):
    """Test document chunker."""

    def test_chunker_initialization(self):
        """Test chunker initialization."""
        from digitalprofile.embedder import DocumentChunker
        chunker = DocumentChunker()
        self.assertIsNotNone(chunker)

    def test_chunk_text(self):
        """Test text chunking."""
        from digitalprofile.embedder import DocumentChunker

        chunker = DocumentChunker(chunk_size=100, chunk_overlap=20)

        long_text = "This is a test sentence. " * 50
        chunks = chunker.chunk_text(long_text, "test.txt")

        self.assertGreater(len(chunks), 1)
        self.assertEqual(chunks[0].source, "test.txt")


class TestProfileGenerator(unittest.TestCase):
    """Test profile generator."""

    def test_data_classes(self):
        """Test profile data classes."""
        from digitalprofile.profiler import (
            KnowledgeDomain, Skill, Project, Resource, PersonalProfile
        )

        domain = KnowledgeDomain(
            name="Python",
            level="expert",
            keywords=["programming", "code"],
            confidence=0.9,
        )
        self.assertEqual(domain.name, "Python")

        skill = Skill(
            name="FastAPI",
            category="framework",
            level="advanced",
            confidence=0.8,
        )
        self.assertEqual(skill.category, "framework")


class TestReportGenerator(unittest.TestCase):
    """Test report generator."""

    def test_reporter_initialization(self):
        """Test report generator initialization."""
        from digitalprofile.reporter import ReportGenerator

        with tempfile.TemporaryDirectory() as tmpdir:
            reporter = ReportGenerator(output_dir=tmpdir)
            self.assertIsNotNone(reporter)

    def test_generate_html(self):
        """Test HTML report generation."""
        from digitalprofile.reporter import ReportGenerator

        with tempfile.TemporaryDirectory() as tmpdir:
            reporter = ReportGenerator(output_dir=tmpdir)

            profile_data = {
                "generated_at": "2024-01-01T00:00:00",
                "summary": "Test summary",
                "statistics": {
                    "total_knowledge_domains": 5,
                    "total_skills": 10,
                    "total_projects": 3,
                    "total_resources": 20,
                },
                "knowledge_domains": [
                    {"name": "Python", "level": "expert", "keywords": ["code"], "confidence": 0.9}
                ],
                "skills": [
                    {"name": "FastAPI", "category": "framework", "level": "advanced", "confidence": 0.8}
                ],
                "projects": [],
                "resources": [],
            }

            filepath = reporter.generate_html(profile_data)
            self.assertTrue(os.path.exists(filepath))

    def test_generate_markdown(self):
        """Test Markdown report generation."""
        from digitalprofile.reporter import ReportGenerator

        with tempfile.TemporaryDirectory() as tmpdir:
            reporter = ReportGenerator(output_dir=tmpdir)

            profile_data = {
                "generated_at": "2024-01-01T00:00:00",
                "summary": "Test summary",
                "statistics": {},
                "knowledge_domains": [],
                "skills": [],
                "projects": [],
                "resources": [],
            }

            filepath = reporter.generate_markdown(profile_data)
            self.assertTrue(os.path.exists(filepath))


class TestQAEngine(unittest.TestCase):
    """Test Q&A engine."""

    def test_answer_dataclass(self):
        """Test Answer dataclass."""
        from digitalprofile.qa_engine import Answer

        answer = Answer(
            question="What is Python?",
            answer="Python is a programming language.",
            sources=[{"source": "test.txt", "score": 0.9}],
            confidence=0.85,
        )

        self.assertEqual(answer.question, "What is Python?")
        self.assertEqual(len(answer.sources), 1)


def run_tests():
    """Run all tests."""
    print("=" * 60)
    print("DigitalProfile.py Test Suite")
    print("=" * 60)

    loader = unittest.TestLoader()
    suite = unittest.TestSuite()

    suite.addTests(loader.loadTestsFromTestCase(TestConfig))
    suite.addTests(loader.loadTestsFromTestCase(TestFileScanner))
    suite.addTests(loader.loadTestsFromTestCase(TestParserHub))
    suite.addTests(loader.loadTestsFromTestCase(TestDocumentChunker))
    suite.addTests(loader.loadTestsFromTestCase(TestProfileGenerator))
    suite.addTests(loader.loadTestsFromTestCase(TestReportGenerator))
    suite.addTests(loader.loadTestsFromTestCase(TestQAEngine))

    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)

    print()
    print("=" * 60)
    if result.wasSuccessful():
        print("✅ All tests passed!")
    else:
        print(f"❌ Tests failed: {len(result.failures)}")
        print(f"   Errors: {len(result.errors)}")
    print("=" * 60)

    return result.wasSuccessful()


if __name__ == "__main__":
    success = run_tests()
    sys.exit(0 if success else 1)
