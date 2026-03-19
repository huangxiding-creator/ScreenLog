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

Author: Super-Skill V3.10
License: MIT
"""

__version__ = "1.0.0"
__author__ = "huangxiding-creator"

from .scanner import FileScanner
from .parser_hub import ParserHub
from .vector_db import VectorDatabase
from .embedder import Embedder
from .profiler import ProfileGenerator
from .llm import ZhipuClient
from .reporter import ReportGenerator
from .qa_engine import QAEngine
from .config import Config

__all__ = [
    "FileScanner",
    "ParserHub",
    "VectorDatabase",
    "Embedder",
    "ProfileGenerator",
    "ZhipuClient",
    "ReportGenerator",
    "QAEngine",
    "Config",
]
