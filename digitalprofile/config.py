#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Configuration management for DigitalProfile."""

import os
import yaml
from pathlib import Path
from typing import Any, Dict, Optional
from dotenv import load_dotenv


class Config:
    """Configuration manager for DigitalProfile."""

    _instance = None
    _config: Dict[str, Any] = {}

    def __new__(cls, config_path: Optional[str] = None):
        """Singleton pattern for configuration."""
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._load_config(config_path)
        return cls._instance

    def _load_config(self, config_path: Optional[str] = None) -> None:
        """Load configuration from file and environment."""
        # Load environment variables
        load_dotenv()

        # Default config path
        if config_path is None:
            config_path = os.path.join(
                os.path.dirname(os.path.dirname(__file__)),
                "config_profile.yaml"
            )

        # Load YAML config
        if os.path.exists(config_path):
            with open(config_path, "r", encoding="utf-8") as f:
                self._config = yaml.safe_load(f) or {}
        else:
            self._config = self._default_config()

        # Override with environment variables
        self._apply_env_overrides()

    def _default_config(self) -> Dict[str, Any]:
        """Return default configuration."""
        return {
            "scanner": {
                "max_depth": 20,
                "workers": 4,
                "max_file_size_mb": 50,
                "exclude_patterns": [
                    "C:\\Windows\\",
                    "C:\\Program Files\\",
                    "\\.git\\",
                    "\\node_modules\\",
                    "\\__pycache__\\",
                    "\\.venv\\",
                ],
            },
            "parser": {
                "encoding_detection": True,
                "ocr": {"enabled": True, "language": "chi_sim+eng"},
            },
            "embedding": {
                "model": "all-MiniLM-L6-v2",
                "chunk_size": 500,
                "chunk_overlap": 50,
            },
            "vector_db": {
                "type": "chroma",
                "path": "profile_output/database/chroma",
                "collection": "personal_files",
            },
            "llm": {
                "provider": "zhipu",
                "zhipu": {
                    "model": "glm-4-flash",
                    "temperature": 0.7,
                    "max_tokens": 4000,
                },
            },
            "report": {
                "output_dir": "profile_output/reports",
                "auto_open": True,
            },
            "logging": {
                "level": "INFO",
                "file": "logs/digitalprofile.log",
            },
        }

    def _apply_env_overrides(self) -> None:
        """Apply environment variable overrides."""
        # Zhipu API Key
        if os.getenv("ZHIPU_API_KEY"):
            if "llm" not in self._config:
                self._config["llm"] = {}
            if "zhipu" not in self._config["llm"]:
                self._config["llm"]["zhipu"] = {}
            self._config["llm"]["zhipu"]["api_key"] = os.getenv("ZHIPU_API_KEY")

        # Debug mode
        if os.getenv("DEBUG", "").lower() == "true":
            self._config["logging"]["level"] = "DEBUG"

    def get(self, *keys: str, default: Any = None) -> Any:
        """Get configuration value by key path.

        Args:
            *keys: Key path (e.g., get("scanner", "max_depth"))
            default: Default value if key not found

        Returns:
            Configuration value or default
        """
        value = self._config
        for key in keys:
            if isinstance(value, dict) and key in value:
                value = value[key]
            else:
                return default
        return value

    def set(self, *keys: str, value: Any) -> None:
        """Set configuration value by key path.

        Args:
            *keys: Key path
            value: Value to set
        """
        config = self._config
        for key in keys[:-1]:
            if key not in config:
                config[key] = {}
            config = config[key]
        config[keys[-1]] = value

    @property
    def scanner(self) -> Dict[str, Any]:
        """Get scanner configuration."""
        return self._config.get("scanner", {})

    @property
    def parser(self) -> Dict[str, Any]:
        """Get parser configuration."""
        return self._config.get("parser", {})

    @property
    def embedding(self) -> Dict[str, Any]:
        """Get embedding configuration."""
        return self._config.get("embedding", {})

    @property
    def vector_db(self) -> Dict[str, Any]:
        """Get vector database configuration."""
        return self._config.get("vector_db", {})

    @property
    def llm(self) -> Dict[str, Any]:
        """Get LLM configuration."""
        return self._config.get("llm", {})

    @property
    def report(self) -> Dict[str, Any]:
        """Get report configuration."""
        return self._config.get("report", {})

    def to_dict(self) -> Dict[str, Any]:
        """Export configuration as dictionary."""
        return self._config.copy()
