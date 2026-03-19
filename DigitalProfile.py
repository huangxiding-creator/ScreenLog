#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
DigitalProfile.py - AI-Powered Personal Digital Profile Analyzer

A privacy-first, 100% local personal digital profiling system that:
- Scans all your files intelligently
- Understands content semantics
- Profiles your knowledge, skills, projects, and assets
- Answers questions about your digital life
- Generates comprehensive personal insight reports

Usage:
    python DigitalProfile.py --scan                    # Scan default paths
    python DigitalProfile.py --scan --paths ~/Documents ~/Projects
    python DigitalProfile.py --profile                 # Generate profile report
    python DigitalProfile.py --ask "What projects did I work on?"
    python DigitalProfile.py --qa                      # Interactive Q&A mode

Author: Super-Skill V3.10
License: MIT
Repository: https://github.com/huangxiding-creator/ScreenLog
"""

import os
import sys
import argparse
import logging
from datetime import datetime
from typing import List, Optional

# Add parent directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from digitalprofile.config import Config
from digitalprofile.scanner import FileScanner, FileInfo
from digitalprofile.parser_hub import ParserHub, ParsedDocument
from digitalprofile.vector_db import VectorDatabase, DocumentChunk
from digitalprofile.embedder import DocumentChunker, Embedder
from digitalprofile.llm import ZhipuClient
from digitalprofile.profiler import ProfileGenerator, PersonalProfile
from digitalprofile.reporter import ReportGenerator
from digitalprofile.qa_engine import QAEngine

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
)
logger = logging.getLogger("DigitalProfile")


class DigitalProfile:
    """Main application class for DigitalProfile."""

    def __init__(self, config_path: Optional[str] = None):
        """Initialize DigitalProfile.

        Args:
            config_path: Path to configuration file
        """
        # Load configuration
        self.config = Config(config_path)

        # Initialize components
        self._init_components()

    def _init_components(self):
        """Initialize all components."""
        # Scanner
        self.scanner = FileScanner(
            exclude_patterns=self.config.get("scanner", "exclude_patterns", default=[]),
            max_file_size_mb=self.config.get("scanner", "max_file_size_mb", default=50),
            workers=self.config.get("scanner", "workers", default=4),
        )

        # Parser
        self.parser = ParserHub(
            ocr_enabled=self.config.get("parser", "ocr", "enabled", default=True),
            ocr_language=self.config.get("parser", "ocr", "language", default="chi_sim+eng"),
        )

        # Chunker
        self.chunker = DocumentChunker(
            chunk_size=self.config.get("embedding", "chunk_size", default=500),
            chunk_overlap=self.config.get("embedding", "chunk_overlap", default=50),
        )

        # Vector Database
        self.vector_db = VectorDatabase(
            db_path=self.config.get("vector_db", "path", default="profile_output/database/chroma"),
            collection_name=self.config.get("vector_db", "collection", default="personal_files"),
            embedding_model=self.config.get("embedding", "model", default="all-MiniLM-L6-v2"),
        )

        # LLM Client
        api_key = self.config.get("llm", "zhipu", "api_key", default=None)
        if api_key:
            self.llm_client = ZhipuClient(
                api_key=api_key,
                model=self.config.get("llm", "zhipu", "model", default="glm-4-flash"),
                temperature=self.config.get("llm", "zhipu", "temperature", default=0.7),
            )
        else:
            self.llm_client = None
            logger.warning("No Zhipu API key configured. LLM features disabled.")

        # Profile Generator
        if self.llm_client:
            self.profiler = ProfileGenerator(
                llm_client=self.llm_client,
                vector_db=self.vector_db,
                min_confidence=self.config.get("profile", "min_confidence", default=0.5),
            )
        else:
            self.profiler = None

        # Report Generator
        self.reporter = ReportGenerator(
            output_dir=self.config.get("report", "output_dir", default="profile_output/reports"),
        )

        # Q&A Engine
        if self.llm_client:
            self.qa_engine = QAEngine(
                vector_db=self.vector_db,
                llm_client=self.llm_client,
            )
        else:
            self.qa_engine = None

    def scan(self, paths: List[str], show_progress: bool = True) -> dict:
        """Scan files from given paths.

        Args:
            paths: List of paths to scan
            show_progress: Whether to show progress

        Returns:
            Scan summary
        """
        logger.info(f"Starting scan of {len(paths)} path(s)...")

        all_files = list(self.scanner.scan_paths(paths, show_progress=show_progress))
        summary = self.scanner.get_scan_summary(all_files)

        logger.info(f"Scan complete: {summary['total_files']} files found")
        return {
            "files": all_files,
            "summary": summary,
        }

    def index(self, files: List[FileInfo], show_progress: bool = True) -> int:
        """Index files into vector database.

        Args:
            files: List of files to index
            show_progress: Whether to show progress

        Returns:
            Number of chunks indexed
        """
        logger.info(f"Indexing {len(files)} files...")

        indexed_count = 0
        total_chunks = 0

        for file_info in files:
            try:
                # Parse file
                parsed = self.parser.parse(file_info.path)

                if not parsed.content or len(parsed.content.strip()) < 50:
                    continue

                # Chunk content
                chunks = self.chunker.chunk_text(
                    text=parsed.content,
                    source=file_info.path,
                    metadata={
                        "file_type": file_info.file_type,
                        "extension": file_info.extension,
                        **parsed.metadata,
                    },
                )

                # Convert to DocumentChunk
                doc_chunks = [
                    DocumentChunk(
                        id=f"{file_info.path}_{c.chunk_index}",
                        content=c.content,
                        source=c.source,
                        chunk_index=c.chunk_index,
                        metadata=c.metadata,
                    )
                    for c in chunks
                ]

                # Add to vector database
                added = self.vector_db.add_documents(doc_chunks)
                total_chunks += added
                indexed_count += 1

                if show_progress and indexed_count % 100 == 0:
                    logger.info(f"Indexed {indexed_count} files ({total_chunks} chunks)")

            except Exception as e:
                logger.error(f"Error indexing {file_info.path}: {e}")

        logger.info(f"Indexing complete: {indexed_count} files, {total_chunks} chunks")
        return total_chunks

    def generate_profile(self, show_progress: bool = True) -> dict:
        """Generate personal profile.

        Args:
            show_progress: Whether to show progress

        Returns:
            Profile data
        """
        if not self.profiler:
            raise RuntimeError("LLM client not configured. Set ZHIPU_API_KEY.")

        logger.info("Generating personal profile...")

        def progress_callback(msg):
            if show_progress:
                logger.info(msg)

        profile = self.profiler.generate(progress_callback=progress_callback)
        profile_data = profile.to_dict()

        logger.info("Profile generation complete")
        return profile_data

    def generate_report(self, profile_data: dict, open_browser: bool = True) -> dict:
        """Generate profile reports.

        Args:
            profile_data: Profile data dictionary
            open_browser: Whether to open report in browser

        Returns:
            Dictionary with paths to generated files
        """
        logger.info("Generating reports...")

        reports = self.reporter.generate_all(profile_data)

        logger.info(f"Reports generated:")
        logger.info(f"  HTML: {reports['html']}")
        logger.info(f"  Markdown: {reports['markdown']}")
        logger.info(f"  JSON: {reports['json']}")

        if open_browser and self.config.get("report", "auto_open", default=True):
            self.reporter.open_in_browser(reports["html"])

        return reports

    def ask(self, question: str) -> dict:
        """Ask a question.

        Args:
            question: User question

        Returns:
            Answer dictionary
        """
        if not self.qa_engine:
            raise RuntimeError("LLM client not configured. Set ZHIPU_API_KEY.")

        answer = self.qa_engine.ask(question)
        return answer.to_dict()

    def interactive_qa(self):
        """Start interactive Q&A session."""
        if not self.qa_engine:
            raise RuntimeError("LLM client not configured. Set ZHIPU_API_KEY.")

        self.qa_engine.interactive_session()

    def full_pipeline(
        self,
        paths: List[str],
        show_progress: bool = True,
        open_browser: bool = True,
    ) -> dict:
        """Run full pipeline: scan, index, profile, report.

        Args:
            paths: Paths to scan
            show_progress: Whether to show progress
            open_browser: Whether to open report in browser

        Returns:
            Dictionary with all results
        """
        results = {}

        # Step 1: Scan
        if show_progress:
            logger.info("=" * 60)
            logger.info("STEP 1: SCANNING FILES")
            logger.info("=" * 60)

        scan_result = self.scan(paths, show_progress)
        results["scan"] = scan_result["summary"]

        # Step 2: Index
        if show_progress:
            logger.info("=" * 60)
            logger.info("STEP 2: INDEXING CONTENT")
            logger.info("=" * 60)

        chunks = self.index(scan_result["files"], show_progress)
        results["index"] = {"total_chunks": chunks}

        # Step 3: Generate Profile
        if show_progress:
            logger.info("=" * 60)
            logger.info("STEP 3: GENERATING PROFILE")
            logger.info("=" * 60)

        profile_data = self.generate_profile(show_progress)
        results["profile"] = profile_data

        # Step 4: Generate Reports
        if show_progress:
            logger.info("=" * 60)
            logger.info("STEP 4: GENERATING REPORTS")
            logger.info("=" * 60)

        reports = self.generate_report(profile_data, open_browser)
        results["reports"] = reports

        return results


def main():
    """Main entry point."""
    parser = argparse.ArgumentParser(
        description="DigitalProfile.py - AI-Powered Personal Digital Profile Analyzer",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python DigitalProfile.py --scan                     # Quick scan
  python DigitalProfile.py --scan --paths ~/Documents # Scan specific path
  python DigitalProfile.py --profile                  # Generate profile only
  python DigitalProfile.py --full                     # Full pipeline
  python DigitalProfile.py --ask "What are my skills?" # Ask a question
  python DigitalProfile.py --qa                       # Interactive Q&A
        """,
    )

    # Action arguments
    action_group = parser.add_argument_group("Actions")
    action_group.add_argument(
        "--scan",
        action="store_true",
        help="Scan files and index into vector database",
    )
    action_group.add_argument(
        "--profile",
        action="store_true",
        help="Generate personal profile from indexed data",
    )
    action_group.add_argument(
        "--full",
        action="store_true",
        help="Run full pipeline (scan + index + profile + report)",
    )
    action_group.add_argument(
        "--ask",
        type=str,
        metavar="QUESTION",
        help="Ask a question about your files",
    )
    action_group.add_argument(
        "--qa",
        action="store_true",
        help="Start interactive Q&A session",
    )
    action_group.add_argument(
        "--stats",
        action="store_true",
        help="Show database statistics",
    )

    # Configuration arguments
    config_group = parser.add_argument_group("Configuration")
    config_group.add_argument(
        "--paths",
        nargs="+",
        default=["~/Documents", "~/Projects"],
        help="Paths to scan (default: ~/Documents ~/Projects)",
    )
    config_group.add_argument(
        "--config",
        type=str,
        help="Path to configuration file",
    )
    config_group.add_argument(
        "--output",
        type=str,
        default="profile_output/reports",
        help="Output directory for reports",
    )
    config_group.add_argument(
        "--no-browser",
        action="store_true",
        help="Don't open report in browser",
    )

    args = parser.parse_args()

    # Expand paths
    paths = [os.path.expanduser(p) for p in args.paths]

    # Initialize DigitalProfile
    try:
        app = DigitalProfile(config_path=args.config)
    except Exception as e:
        logger.error(f"Failed to initialize: {e}")
        sys.exit(1)

    # Execute action
    try:
        if args.scan:
            result = app.scan(paths)
            print(f"\n📊 Scan Summary:")
            print(f"   Total files: {result['summary']['total_files']}")
            print(f"   Total size: {result['summary']['total_size_mb']} MB")

        elif args.profile:
            profile_data = app.generate_profile()
            reports = app.generate_report(
                profile_data,
                open_browser=not args.no_browser,
            )
            print(f"\n📄 Reports generated:")
            print(f"   HTML: {reports['html']}")
            print(f"   Markdown: {reports['markdown']}")

        elif args.full:
            results = app.full_pipeline(
                paths,
                open_browser=not args.no_browser,
            )
            print(f"\n✅ Full pipeline complete!")
            print(f"   Files scanned: {results['scan']['total_files']}")
            print(f"   Chunks indexed: {results['index']['total_chunks']}")
            print(f"   Report: {results['reports']['html']}")

        elif args.ask:
            answer = app.ask(args.ask)
            print(f"\n💡 Answer (confidence: {answer['confidence']:.0%}):")
            print(f"   {answer['answer']}")
            if answer.get("sources"):
                print(f"\n📚 Sources:")
                for src in answer["sources"][:3]:
                    print(f"   - {src['source']}")

        elif args.qa:
            app.interactive_qa()

        elif args.stats:
            stats = app.vector_db.get_stats()
            print(f"\n📊 Database Statistics:")
            print(f"   Total chunks: {stats['total_chunks']}")
            print(f"   Collection: {stats['collection_name']}")
            print(f"   Embedding model: {stats['embedding_model']}")

        else:
            parser.print_help()

    except KeyboardInterrupt:
        print("\n\n👋 Interrupted by user")
        sys.exit(0)
    except Exception as e:
        logger.error(f"Error: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
