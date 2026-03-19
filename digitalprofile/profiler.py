#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Profile generator module for DigitalProfile."""

import os
from typing import Dict, List, Optional, Any
from dataclasses import dataclass, field
from datetime import datetime
import json


@dataclass
class KnowledgeDomain:
    """Knowledge domain with proficiency level."""

    name: str
    level: str  # beginner, intermediate, expert
    keywords: List[str] = field(default_factory=list)
    evidence: str = ""
    confidence: float = 0.0
    sources: List[str] = field(default_factory=list)

    def to_dict(self) -> dict:
        return {
            "name": self.name,
            "level": self.level,
            "keywords": self.keywords,
            "evidence": self.evidence,
            "confidence": self.confidence,
            "sources": self.sources,
        }


@dataclass
class Skill:
    """Technical skill with proficiency."""

    name: str
    category: str  # programming, framework, tool, etc.
    level: str  # beginner, intermediate, advanced, expert
    evidence: str = ""
    confidence: float = 0.0
    sources: List[str] = field(default_factory=list)

    def to_dict(self) -> dict:
        return {
            "name": self.name,
            "category": self.category,
            "level": self.level,
            "evidence": self.evidence,
            "confidence": self.confidence,
            "sources": self.sources,
        }


@dataclass
class Project:
    """Project experience."""

    name: str
    description: str = ""
    role: str = ""
    technologies: List[str] = field(default_factory=list)
    time_period: str = ""
    confidence: float = 0.0
    sources: List[str] = field(default_factory=list)

    def to_dict(self) -> dict:
        return {
            "name": self.name,
            "description": self.description,
            "role": self.role,
            "technologies": self.technologies,
            "time_period": self.time_period,
            "confidence": self.confidence,
            "sources": self.sources,
        }


@dataclass
class Resource:
    """Digital resource or asset."""

    name: str
    type: str  # dataset, template, document, library, etc.
    path: str = ""
    description: str = ""
    size: int = 0
    tags: List[str] = field(default_factory=list)

    def to_dict(self) -> dict:
        return {
            "name": self.name,
            "type": self.type,
            "path": self.path,
            "description": self.description,
            "size": self.size,
            "tags": self.tags,
        }


@dataclass
class PersonalProfile:
    """Complete personal digital profile."""

    generated_at: datetime = field(default_factory=datetime.now)
    knowledge_domains: List[KnowledgeDomain] = field(default_factory=list)
    skills: List[Skill] = field(default_factory=list)
    projects: List[Project] = field(default_factory=list)
    resources: List[Resource] = field(default_factory=list)
    summary: str = ""
    statistics: Dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> dict:
        return {
            "generated_at": self.generated_at.isoformat(),
            "knowledge_domains": [d.to_dict() for d in self.knowledge_domains],
            "skills": [s.to_dict() for s in self.skills],
            "projects": [p.to_dict() for p in self.projects],
            "resources": [r.to_dict() for r in self.resources],
            "summary": self.summary,
            "statistics": self.statistics,
        }

    def to_json(self, indent: int = 2) -> str:
        return json.dumps(self.to_dict(), indent=indent, ensure_ascii=False)


class ProfileGenerator:
    """Generate personal profile from analyzed content."""

    def __init__(
        self,
        llm_client,
        vector_db,
        min_confidence: float = 0.5,
        max_items: int = 20,
    ):
        """Initialize profile generator.

        Args:
            llm_client: LLM client for content analysis
            vector_db: Vector database for content retrieval
            min_confidence: Minimum confidence threshold
            max_items: Maximum items per category
        """
        self.llm = llm_client
        self.db = vector_db
        self.min_confidence = min_confidence
        self.max_items = max_items

    def generate(self, progress_callback=None) -> PersonalProfile:
        """Generate complete personal profile.

        Args:
            progress_callback: Optional callback for progress updates

        Returns:
            PersonalProfile object
        """
        profile = PersonalProfile()

        # Step 1: Extract knowledge domains
        if progress_callback:
            progress_callback("Extracting knowledge domains...")
        profile.knowledge_domains = self._extract_knowledge()

        # Step 2: Extract skills
        if progress_callback:
            progress_callback("Extracting skills...")
        profile.skills = self._extract_skills()

        # Step 3: Extract projects
        if progress_callback:
            progress_callback("Extracting projects...")
        profile.projects = self._extract_projects()

        # Step 4: Classify resources
        if progress_callback:
            progress_callback("Classifying resources...")
        profile.resources = self._classify_resources()

        # Step 5: Generate summary
        if progress_callback:
            progress_callback("Generating summary...")
        profile.summary = self._generate_summary(profile)

        # Step 6: Calculate statistics
        profile.statistics = self._calculate_statistics(profile)

        return profile

    def _extract_knowledge(self) -> List[KnowledgeDomain]:
        """Extract knowledge domains from documents."""
        domains = []

        # Search for key topics
        queries = [
            "技术领域 知识 专业技能",
            "programming development framework",
            "项目经验 工作内容",
        ]

        all_content = []
        for query in queries:
            results = self.db.query(query, n_results=20)
            for r in results:
                if r.score > self.min_confidence:
                    all_content.append(r.content)

        if not all_content:
            return domains

        # Use LLM to extract domains
        combined_content = "\n\n".join(all_content[:50])
        extracted = self.llm.extract_knowledge_domains(combined_content)

        for domain_data in extracted.get("domains", [])[:self.max_items]:
            if domain_data.get("confidence", 0) >= self.min_confidence:
                domains.append(KnowledgeDomain(
                    name=domain_data.get("name", ""),
                    level=domain_data.get("level", "intermediate"),
                    keywords=domain_data.get("keywords", []),
                    evidence=domain_data.get("evidence", ""),
                    confidence=domain_data.get("confidence", 0.0),
                ))

        return domains

    def _extract_skills(self) -> List[Skill]:
        """Extract skills from code and documents."""
        skills = []

        # Search for code and technical content
        queries = [
            "function class code programming",
            "import module library framework",
            "代码 函数 类 编程",
        ]

        all_content = []
        for query in queries:
            results = self.db.query(query, n_results=20)
            for r in results:
                if r.score > self.min_confidence:
                    all_content.append(r.content)

        if not all_content:
            return skills

        combined_content = "\n\n".join(all_content[:50])
        extracted = self.llm.extract_skills(combined_content)

        for skill_data in extracted.get("skills", [])[:self.max_items]:
            if skill_data.get("confidence", 0) >= self.min_confidence:
                skills.append(Skill(
                    name=skill_data.get("name", ""),
                    category=skill_data.get("category", "tool"),
                    level=skill_data.get("level", "intermediate"),
                    evidence=skill_data.get("evidence", ""),
                    confidence=skill_data.get("confidence", 0.0),
                ))

        return skills

    def _extract_projects(self) -> List[Project]:
        """Extract project experiences."""
        projects = []

        # Search for project-related content
        queries = [
            "project 项目 README",
            "feature 功能 implementation 实现",
            "development 开发 deployment 部署",
        ]

        all_content = []
        for query in queries:
            results = self.db.query(query, n_results=15)
            for r in results:
                if r.score > self.min_confidence:
                    all_content.append(r.content)

        if not all_content:
            return projects

        combined_content = "\n\n".join(all_content[:30])
        extracted = self.llm.extract_projects(combined_content)

        for project_data in extracted.get("projects", [])[:15]:
            if project_data.get("confidence", 0) >= self.min_confidence:
                projects.append(Project(
                    name=project_data.get("name", ""),
                    description=project_data.get("description", ""),
                    role=project_data.get("role", ""),
                    technologies=project_data.get("technologies", []),
                    time_period=project_data.get("time_period", ""),
                    confidence=project_data.get("confidence", 0.0),
                ))

        return projects

    def _classify_resources(self) -> List[Resource]:
        """Classify digital resources."""
        resources = []

        # Get stats from database
        stats = self.db.get_stats()

        # Search for different resource types
        resource_queries = {
            "dataset": "data dataset 数据集 csv json",
            "template": "template 模板 boilerplate",
            "document": "document 文档 paper 论文",
            "library": "library 库 package 包",
        }

        for res_type, query in resource_queries.items():
            results = self.db.query(query, n_results=10)
            for r in results[:5]:
                if r.score > 0.5:
                    resources.append(Resource(
                        name=r.metadata.get("source", "").split("/")[-1],
                        type=res_type,
                        path=r.metadata.get("source", ""),
                        description=r.content[:200],
                        tags=[res_type],
                    ))

        return resources[:50]

    def _generate_summary(self, profile: PersonalProfile) -> str:
        """Generate profile summary."""
        content = profile.to_json()

        summary = self.llm.generate_summary(
            f"个人数字画像摘要：\n{content}"
        )

        return summary

    def _calculate_statistics(self, profile: PersonalProfile) -> Dict[str, Any]:
        """Calculate profile statistics."""
        # Count by level
        skill_levels = {}
        for skill in profile.skills:
            skill_levels[skill.level] = skill_levels.get(skill.level, 0) + 1

        domain_levels = {}
        for domain in profile.knowledge_domains:
            domain_levels[domain.level] = domain_levels.get(domain.level, 0) + 1

        # Get DB stats
        db_stats = self.db.get_stats()

        return {
            "total_knowledge_domains": len(profile.knowledge_domains),
            "total_skills": len(profile.skills),
            "total_projects": len(profile.projects),
            "total_resources": len(profile.resources),
            "skill_level_distribution": skill_levels,
            "domain_level_distribution": domain_levels,
            "database_chunks": db_stats.get("total_chunks", 0),
            "average_confidence": sum(
                s.confidence for s in profile.skills
            ) / len(profile.skills) if profile.skills else 0,
        }
