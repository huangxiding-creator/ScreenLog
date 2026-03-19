#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Report generator module for DigitalProfile."""

import os
from datetime import datetime
from typing import Optional
from jinja2 import Environment, FileSystemLoader, Template


class ReportGenerator:
    """Generate profile reports in multiple formats."""

    HTML_TEMPLATE = """
<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Personal Digital Profile - 个人数字画像</title>
    <style>
        * { margin: 0; padding: 0; box-sizing: border-box; }
        body {
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, 'Helvetica Neue', Arial, sans-serif;
            line-height: 1.6;
            color: #333;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            min-height: 100vh;
            padding: 20px;
        }
        .container {
            max-width: 1200px;
            margin: 0 auto;
            background: white;
            border-radius: 20px;
            box-shadow: 0 20px 60px rgba(0,0,0,0.3);
            overflow: hidden;
        }
        .header {
            background: linear-gradient(135deg, #1a1a2e 0%, #16213e 100%);
            color: white;
            padding: 40px;
            text-align: center;
        }
        .header h1 {
            font-size: 2.5em;
            margin-bottom: 10px;
        }
        .header .subtitle {
            opacity: 0.8;
            font-size: 1.1em;
        }
        .header .generated {
            margin-top: 15px;
            font-size: 0.9em;
            opacity: 0.6;
        }
        .summary {
            background: #f8f9fa;
            padding: 30px;
            border-bottom: 1px solid #eee;
        }
        .summary h2 {
            color: #1a1a2e;
            margin-bottom: 15px;
        }
        .summary p {
            font-size: 1.1em;
            color: #555;
        }
        .stats {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
            gap: 20px;
            padding: 30px;
            background: #f8f9fa;
        }
        .stat-card {
            background: white;
            padding: 20px;
            border-radius: 10px;
            text-align: center;
            box-shadow: 0 2px 10px rgba(0,0,0,0.1);
        }
        .stat-card .number {
            font-size: 2.5em;
            font-weight: bold;
            color: #667eea;
        }
        .stat-card .label {
            color: #666;
            margin-top: 5px;
        }
        .section {
            padding: 30px;
            border-bottom: 1px solid #eee;
        }
        .section:last-child {
            border-bottom: none;
        }
        .section h2 {
            color: #1a1a2e;
            margin-bottom: 20px;
            padding-bottom: 10px;
            border-bottom: 3px solid #667eea;
            display: inline-block;
        }
        .domain-grid, .skill-grid {
            display: grid;
            grid-template-columns: repeat(auto-fill, minmax(280px, 1fr));
            gap: 15px;
        }
        .domain-card, .skill-card {
            background: #f8f9fa;
            padding: 15px;
            border-radius: 10px;
            border-left: 4px solid #667eea;
        }
        .domain-card h3, .skill-card h3 {
            margin-bottom: 8px;
            color: #1a1a2e;
        }
        .level-badge {
            display: inline-block;
            padding: 3px 10px;
            border-radius: 15px;
            font-size: 0.8em;
            font-weight: bold;
        }
        .level-beginner { background: #ffeeba; color: #856404; }
        .level-intermediate { background: #b8daff; color: #004085; }
        .level-advanced { background: #c3e6cb; color: #155724; }
        .level-expert { background: #d4edda; color: #155724; }
        .keywords {
            margin-top: 10px;
        }
        .keyword {
            display: inline-block;
            background: #e9ecef;
            padding: 2px 8px;
            border-radius: 4px;
            font-size: 0.85em;
            margin: 2px;
        }
        .project-list {
            list-style: none;
        }
        .project-item {
            padding: 20px;
            margin-bottom: 15px;
            background: #f8f9fa;
            border-radius: 10px;
        }
        .project-item h3 {
            color: #1a1a2e;
            margin-bottom: 10px;
        }
        .project-item .description {
            color: #555;
            margin-bottom: 10px;
        }
        .tech-tags {
            margin-top: 10px;
        }
        .tech-tag {
            display: inline-block;
            background: #667eea;
            color: white;
            padding: 3px 10px;
            border-radius: 4px;
            font-size: 0.85em;
            margin: 2px;
        }
        .confidence {
            float: right;
            font-size: 0.85em;
            color: #888;
        }
        .footer {
            background: #1a1a2e;
            color: white;
            padding: 20px;
            text-align: center;
            font-size: 0.9em;
        }
        .footer a {
            color: #667eea;
        }
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>🖥️ Personal Digital Profile</h1>
            <div class="subtitle">个人数字画像分析报告</div>
            <div class="generated">Generated: {{ generated_at }}</div>
        </div>

        <div class="summary">
            <h2>📊 Profile Summary / 画像摘要</h2>
            <p>{{ summary }}</p>
        </div>

        <div class="stats">
            <div class="stat-card">
                <div class="number">{{ statistics.total_knowledge_domains }}</div>
                <div class="label">Knowledge Domains / 知识领域</div>
            </div>
            <div class="stat-card">
                <div class="number">{{ statistics.total_skills }}</div>
                <div class="label">Technical Skills / 技术技能</div>
            </div>
            <div class="stat-card">
                <div class="number">{{ statistics.total_projects }}</div>
                <div class="label">Projects / 项目经历</div>
            </div>
            <div class="stat-card">
                <div class="number">{{ statistics.total_resources }}</div>
                <div class="label">Resources / 数字资源</div>
            </div>
        </div>

        <div class="section">
            <h2>🧠 Knowledge Domains / 知识领域</h2>
            <div class="domain-grid">
                {% for domain in knowledge_domains %}
                <div class="domain-card">
                    <h3>{{ domain.name }}</h3>
                    <span class="level-badge level-{{ domain.level }}">{{ domain.level }}</span>
                    <span class="confidence">Confidence: {{ "%.0f"|format(domain.confidence * 100) }}%</span>
                    <div class="keywords">
                        {% for keyword in domain.keywords[:5] %}
                        <span class="keyword">{{ keyword }}</span>
                        {% endfor %}
                    </div>
                </div>
                {% endfor %}
            </div>
        </div>

        <div class="section">
            <h2>💻 Technical Skills / 技术技能</h2>
            <div class="skill-grid">
                {% for skill in skills %}
                <div class="skill-card">
                    <h3>{{ skill.name }}</h3>
                    <span class="level-badge level-{{ skill.level }}">{{ skill.level }}</span>
                    <span class="confidence">Confidence: {{ "%.0f"|format(skill.confidence * 100) }}%</span>
                    <div><small>{{ skill.category }}</small></div>
                </div>
                {% endfor %}
            </div>
        </div>

        <div class="section">
            <h2>📁 Projects / 项目经历</h2>
            <ul class="project-list">
                {% for project in projects %}
                <li class="project-item">
                    <h3>{{ project.name }}</h3>
                    <span class="confidence">Confidence: {{ "%.0f"|format(project.confidence * 100) }}%</span>
                    <div class="description">{{ project.description }}</div>
                    {% if project.role %}
                    <div><strong>Role:</strong> {{ project.role }}</div>
                    {% endif %}
                    {% if project.time_period %}
                    <div><strong>Time:</strong> {{ project.time_period }}</div>
                    {% endif %}
                    <div class="tech-tags">
                        {% for tech in project.technologies %}
                        <span class="tech-tag">{{ tech }}</span>
                        {% endfor %}
                    </div>
                </li>
                {% endfor %}
            </ul>
        </div>

        <div class="section">
            <h2>📦 Resources / 数字资源</h2>
            <ul>
                {% for resource in resources[:20] %}
                <li>{{ resource.name }} <small>({{ resource.type }})</small></li>
                {% endfor %}
            </ul>
        </div>

        <div class="footer">
            Generated by <a href="https://github.com/huangxiding-creator/ScreenLog">DigitalProfile.py</a>
            | ScreenLog Project
            | 100% Local & Privacy-First
        </div>
    </div>
</body>
</html>
"""

    MARKDOWN_TEMPLATE = """# Personal Digital Profile / 个人数字画像

**Generated:** {{ generated_at }}

---

## 📊 Summary / 摘要

{{ summary }}

---

## 📈 Statistics / 统计数据

| Metric | Count |
|--------|-------|
| Knowledge Domains / 知识领域 | {{ statistics.total_knowledge_domains }} |
| Technical Skills / 技术技能 | {{ statistics.total_skills }} |
| Projects / 项目经历 | {{ statistics.total_projects }} |
| Resources / 数字资源 | {{ statistics.total_resources }} |
| Database Chunks / 数据库文档块 | {{ statistics.database_chunks }} |

---

## 🧠 Knowledge Domains / 知识领域

{% for domain in knowledge_domains %}
### {{ loop.index }}. {{ domain.name }}

- **Level:** {{ domain.level }}
- **Confidence:** {{ "%.0f"|format(domain.confidence * 100) }}%
- **Keywords:** {{ domain.keywords[:5]|join(', ') }}

{% endfor %}

---

## 💻 Technical Skills / 技术技能

{% for skill in skills %}
### {{ loop.index }}. {{ skill.name }}

- **Category:** {{ skill.category }}
- **Level:** {{ skill.level }}
- **Confidence:** {{ "%.0f"|format(skill.confidence * 100) }}%

{% endfor %}

---

## 📁 Projects / 项目经历

{% for project in projects %}
### {{ loop.index }}. {{ project.name }}

{{ project.description }}

- **Role:** {{ project.role or 'N/A' }}
- **Time Period:** {{ project.time_period or 'N/A' }}
- **Technologies:** {{ project.technologies|join(', ') }}
- **Confidence:** {{ "%.0f"|format(project.confidence * 100) }}%

{% endfor %}

---

## 📦 Resources / 数字资源

{% for resource in resources[:20] %}
- **{{ resource.name }}** ({{ resource.type }}) - {{ resource.description[:100] }}...
{% endfor %}

---

*Generated by [DigitalProfile.py](https://github.com/huangxiding-creator/ScreenLog)*
"""

    def __init__(self, output_dir: str = "profile_output/reports"):
        """Initialize report generator.

        Args:
            output_dir: Directory to save reports
        """
        self.output_dir = output_dir
        os.makedirs(output_dir, exist_ok=True)

    def generate_html(self, profile_data: dict) -> str:
        """Generate HTML report.

        Args:
            profile_data: Profile data dictionary

        Returns:
            Path to generated HTML file
        """
        template = Template(self.HTML_TEMPLATE)

        html_content = template.render(
            generated_at=profile_data.get("generated_at", ""),
            summary=profile_data.get("summary", "No summary available."),
            statistics=profile_data.get("statistics", {}),
            knowledge_domains=profile_data.get("knowledge_domains", []),
            skills=profile_data.get("skills", []),
            projects=profile_data.get("projects", []),
            resources=profile_data.get("resources", []),
        )

        # Save file
        filename = f"profile_{datetime.now().strftime('%Y%m%d_%H%M%S')}.html"
        filepath = os.path.join(self.output_dir, filename)

        with open(filepath, "w", encoding="utf-8") as f:
            f.write(html_content)

        return filepath

    def generate_markdown(self, profile_data: dict) -> str:
        """Generate Markdown report.

        Args:
            profile_data: Profile data dictionary

        Returns:
            Path to generated Markdown file
        """
        template = Template(self.MARKDOWN_TEMPLATE)

        md_content = template.render(
            generated_at=profile_data.get("generated_at", ""),
            summary=profile_data.get("summary", "No summary available."),
            statistics=profile_data.get("statistics", {}),
            knowledge_domains=profile_data.get("knowledge_domains", []),
            skills=profile_data.get("skills", []),
            projects=profile_data.get("projects", []),
            resources=profile_data.get("resources", []),
        )

        # Save file
        filename = f"profile_{datetime.now().strftime('%Y%m%d_%H%M%S')}.md"
        filepath = os.path.join(self.output_dir, filename)

        with open(filepath, "w", encoding="utf-8") as f:
            f.write(md_content)

        return filepath

    def generate_json(self, profile_data: dict) -> str:
        """Generate JSON export.

        Args:
            profile_data: Profile data dictionary

        Returns:
            Path to generated JSON file
        """
        import json

        filename = f"profile_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        filepath = os.path.join(self.output_dir, filename)

        with open(filepath, "w", encoding="utf-8") as f:
            json.dump(profile_data, f, indent=2, ensure_ascii=False)

        return filepath

    def generate_all(self, profile_data: dict) -> dict:
        """Generate all report formats.

        Args:
            profile_data: Profile data dictionary

        Returns:
            Dictionary with paths to all generated files
        """
        return {
            "html": self.generate_html(profile_data),
            "markdown": self.generate_markdown(profile_data),
            "json": self.generate_json(profile_data),
        }

    def open_in_browser(self, html_path: str) -> None:
        """Open HTML report in default browser.

        Args:
            html_path: Path to HTML file
        """
        import webbrowser

        webbrowser.open(f"file://{os.path.abspath(html_path)}")
