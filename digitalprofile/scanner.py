#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""File scanner module for DigitalProfile."""

import os
import fnmatch
import hashlib
from pathlib import Path
from typing import Iterator, List, Optional, Set
from dataclasses import dataclass, field
from datetime import datetime
import concurrent.futures
from tqdm import tqdm


@dataclass
class FileInfo:
    """Information about a scanned file."""

    path: str
    size: int
    extension: str
    created_at: datetime
    modified_at: datetime
    file_type: str
    hash: Optional[str] = None
    metadata: dict = field(default_factory=dict)

    def to_dict(self) -> dict:
        """Convert to dictionary."""
        return {
            "path": self.path,
            "size": self.size,
            "extension": self.extension,
            "created_at": self.created_at.isoformat(),
            "modified_at": self.modified_at.isoformat(),
            "file_type": self.file_type,
            "hash": self.hash,
            "metadata": self.metadata,
        }


class FileScanner:
    """Intelligent file scanner with exclusion patterns."""

    # OS and system directories to always exclude
    SYSTEM_PATTERNS = [
        "C:\\Windows\\*",
        "C:\\Program Files\\*",
        "C:\\Program Files (x86)\\*",
        "/usr/*",
        "/bin/*",
        "/sbin/*",
        "/etc/*",
        "/var/*",
        "/proc/*",
        "/sys/*",
        "/dev/*",
    ]

    # Development directories to exclude
    DEV_PATTERNS = [
        "*/.git/*",
        "*/.svn/*",
        "*/.hg/*",
        "*/node_modules/*",
        "*/__pycache__/*",
        "*/.venv/*",
        "*/venv/*",
        "*/env/*",
        "*/.env/*",
        "*/build/*",
        "*/dist/*",
        "*/target/*",
        "*/.gradle/*",
        "*/.idea/*",
        "*/.vscode/*",
        "*/.vs/*",
    ]

    # Cache/temp directories to exclude
    CACHE_PATTERNS = [
        "*/AppData/Local/Temp/*",
        "*/AppData/Local/Cache/*",
        "*/.cache/*",
        "*/.npm/*",
        "*/.yarn/*",
        "*/.pip/*",
        "*/.nuget/*",
        "*/.m2/*",
    ]

    # File patterns to exclude
    FILE_PATTERNS = [
        "*.tmp",
        "*.temp",
        "*.log",
        "*.bak",
        "*.swp",
        "*.swo",
        "*~",
        "*.pyc",
        "*.pyo",
        "*.class",
        "*.exe",
        "*.dll",
        "*.so",
        "*.dylib",
    ]

    # Supported file extensions
    SUPPORTED_EXTENSIONS = {
        # Text
        ".txt": "text",
        ".md": "markdown",
        ".rst": "text",
        ".log": "text",
        # Documents
        ".pdf": "pdf",
        ".doc": "word",
        ".docx": "word",
        ".xls": "excel",
        ".xlsx": "excel",
        ".ppt": "powerpoint",
        ".pptx": "powerpoint",
        # Code
        ".py": "python",
        ".js": "javascript",
        ".ts": "typescript",
        ".jsx": "jsx",
        ".tsx": "tsx",
        ".java": "java",
        ".c": "c",
        ".cpp": "cpp",
        ".h": "header",
        ".hpp": "header",
        ".cs": "csharp",
        ".go": "go",
        ".rs": "rust",
        ".rb": "ruby",
        ".php": "php",
        ".swift": "swift",
        ".kt": "kotlin",
        ".scala": "scala",
        ".lua": "lua",
        ".r": "r",
        ".m": "matlab",
        ".sh": "shell",
        ".bash": "shell",
        ".ps1": "powershell",
        ".bat": "batch",
        # Web
        ".html": "html",
        ".htm": "html",
        ".css": "css",
        ".scss": "scss",
        ".less": "less",
        ".vue": "vue",
        ".svelte": "svelte",
        # Data
        ".json": "json",
        ".yaml": "yaml",
        ".yml": "yaml",
        ".xml": "xml",
        ".toml": "toml",
        ".ini": "ini",
        ".csv": "csv",
        ".tsv": "csv",
        # Config
        ".conf": "config",
        ".cfg": "config",
        ".env": "config",
        ".gitignore": "config",
        ".dockerignore": "config",
        # Images (for OCR)
        ".png": "image",
        ".jpg": "image",
        ".jpeg": "image",
        ".gif": "image",
        ".bmp": "image",
        ".tiff": "image",
        ".webp": "image",
    }

    def __init__(
        self,
        exclude_patterns: Optional[List[str]] = None,
        include_extensions: Optional[List[str]] = None,
        max_file_size_mb: int = 50,
        workers: int = 4,
        calculate_hash: bool = False,
    ):
        """Initialize file scanner.

        Args:
            exclude_patterns: Additional patterns to exclude
            include_extensions: File extensions to include (None = all supported)
            max_file_size_mb: Maximum file size in MB
            workers: Number of parallel workers
            calculate_hash: Whether to calculate file hashes
        """
        self.exclude_patterns = (
            self.SYSTEM_PATTERNS
            + self.DEV_PATTERNS
            + self.CACHE_PATTERNS
            + self.FILE_PATTERNS
            + (exclude_patterns or [])
        )
        self.include_extensions = include_extensions
        self.max_file_size = max_file_size_mb * 1024 * 1024
        self.workers = workers
        self.calculate_hash = calculate_hash

    def should_exclude(self, path: str) -> bool:
        """Check if path should be excluded.

        Args:
            path: File path to check

        Returns:
            True if path should be excluded
        """
        normalized_path = path.replace("/", "\\") if os.name == "nt" else path

        for pattern in self.exclude_patterns:
            if fnmatch.fnmatch(normalized_path, pattern):
                return True
            if fnmatch.fnmatch(normalized_path.lower(), pattern.lower()):
                return True
            # Check if pattern is in path
            if pattern.replace("*", "").lower() in normalized_path.lower():
                return True

        return False

    def is_supported(self, extension: str) -> bool:
        """Check if file extension is supported.

        Args:
            extension: File extension (with dot)

        Returns:
            True if extension is supported
        """
        if self.include_extensions is None:
            return extension.lower() in self.SUPPORTED_EXTENSIONS
        return extension.lower() in [e.lower() for e in self.include_extensions]

    def get_file_type(self, extension: str) -> str:
        """Get file type from extension.

        Args:
            extension: File extension (with dot)

        Returns:
            File type string
        """
        return self.SUPPORTED_EXTENSIONS.get(extension.lower(), "unknown")

    def _calculate_file_hash(self, path: str) -> str:
        """Calculate MD5 hash of file.

        Args:
            path: File path

        Returns:
            MD5 hash string
        """
        hasher = hashlib.md5()
        try:
            with open(path, "rb") as f:
                for chunk in iter(lambda: f.read(8192), b""):
                    hasher.update(chunk)
            return hasher.hexdigest()
        except (IOError, OSError):
            return ""

    def scan_file(self, path: str) -> Optional[FileInfo]:
        """Scan a single file.

        Args:
            path: File path

        Returns:
            FileInfo object or None if file should be skipped
        """
        try:
            stat = os.stat(path)
            extension = os.path.splitext(path)[1].lower()

            # Check file size
            if stat.st_size > self.max_file_size:
                return None

            # Check extension
            if not self.is_supported(extension):
                return None

            # Create FileInfo
            file_info = FileInfo(
                path=path,
                size=stat.st_size,
                extension=extension,
                created_at=datetime.fromtimestamp(stat.st_ctime),
                modified_at=datetime.fromtimestamp(stat.st_mtime),
                file_type=self.get_file_type(extension),
            )

            # Calculate hash if requested
            if self.calculate_hash:
                file_info.hash = self._calculate_file_hash(path)

            return file_info

        except (OSError, IOError, PermissionError):
            return None

    def scan_directory(
        self,
        root_path: str,
        recursive: bool = True,
        show_progress: bool = True,
    ) -> Iterator[FileInfo]:
        """Scan a directory for files.

        Args:
            root_path: Root directory to scan
            recursive: Whether to scan recursively
            show_progress: Whether to show progress bar

        Yields:
            FileInfo objects for each valid file
        """
        root_path = os.path.abspath(root_path)

        if not os.path.isdir(root_path):
            raise ValueError(f"Directory not found: {root_path}")

        # First pass: count files for progress bar
        if show_progress:
            file_count = 0
            for root, dirs, files in os.walk(root_path):
                # Filter out excluded directories in-place
                dirs[:] = [d for d in dirs if not self.should_exclude(os.path.join(root, d))]
                file_count += len(files)
            pbar = tqdm(total=file_count, desc="Scanning files", unit="files")
        else:
            pbar = None

        # Second pass: scan files
        with concurrent.futures.ThreadPoolExecutor(max_workers=self.workers) as executor:
            futures = []

            for root, dirs, files in os.walk(root_path):
                # Filter out excluded directories in-place
                dirs[:] = [d for d in dirs if not self.should_exclude(os.path.join(root, d))]

                for filename in files:
                    file_path = os.path.join(root, filename)

                    if self.should_exclude(file_path):
                        if pbar:
                            pbar.update(1)
                        continue

                    future = executor.submit(self.scan_file, file_path)
                    futures.append(future)

            # Collect results
            for future in concurrent.futures.as_completed(futures):
                if pbar:
                    pbar.update(1)
                result = future.result()
                if result is not None:
                    yield result

        if pbar:
            pbar.close()

    def scan_paths(
        self,
        paths: List[str],
        show_progress: bool = True,
    ) -> Iterator[FileInfo]:
        """Scan multiple paths.

        Args:
            paths: List of paths to scan
            show_progress: Whether to show progress bar

        Yields:
            FileInfo objects for each valid file
        """
        for path in paths:
            if os.path.isdir(path):
                yield from self.scan_directory(path, show_progress=show_progress)
            elif os.path.isfile(path):
                info = self.scan_file(path)
                if info is not None:
                    yield info

    def get_scan_summary(self, files: List[FileInfo]) -> dict:
        """Generate scan summary.

        Args:
            files: List of scanned files

        Returns:
            Summary dictionary
        """
        total_size = sum(f.size for f in files)
        extensions: dict = {}
        types: dict = {}

        for f in files:
            ext = f.extension
            extensions[ext] = extensions.get(ext, 0) + 1
            types[f.file_type] = types.get(f.file_type, 0) + 1

        return {
            "total_files": len(files),
            "total_size_bytes": total_size,
            "total_size_mb": round(total_size / (1024 * 1024), 2),
            "unique_extensions": len(extensions),
            "extension_distribution": dict(
                sorted(extensions.items(), key=lambda x: x[1], reverse=True)[:10]
            ),
            "type_distribution": dict(
                sorted(types.items(), key=lambda x: x[1], reverse=True)
            ),
        }
