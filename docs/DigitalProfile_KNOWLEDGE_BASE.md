# DigitalProfile.py - Knowledge Base

## 📚 Domain Knowledge

### 1. Personal Profiling Domain

#### Knowledge Dimensions
```
┌─────────────────────────────────────────────────────────┐
│                  PERSONAL PROFILE                        │
├─────────────────────────────────────────────────────────┤
│  ┌───────────────┐  ┌───────────────┐  ┌─────────────┐  │
│  │   KNOWLEDGE   │  │    SKILLS     │  │  PROJECTS   │  │
│  │   Domains     │  │   Abilities   │  │ Experience  │  │
│  └───────────────┘  └───────────────┘  └─────────────┘  │
│  ┌───────────────┐  ┌───────────────┐  ┌─────────────┐  │
│  │   RESOURCES   │  │ INTERESTS     │  │ CONNECTIONS │  │
│  │   Assets      │  │ Preferences   │  │ Network     │  │
│  └───────────────┘  └───────────────┘  └─────────────┘  │
└─────────────────────────────────────────────────────────┘
```

#### Extraction Patterns
| Dimension | Source Files | Extraction Method |
|-----------|--------------|-------------------|
| Knowledge | PDFs, docs, notes | Topic modeling, NER |
| Skills | Code, configs | Language detection, framework analysis |
| Projects | Folders, repos | Structure analysis, metadata |
| Resources | All files | Classification, tagging |

---

## 🔧 Technical Knowledge

### 2. File Format Parsing

#### Supported Formats
| Format | Library | Extraction Method |
|--------|---------|-------------------|
| `.txt` | Built-in | Direct read |
| `.md` | `mistune` | Markdown parsing |
| `.pdf` | `PyPDF2` | Text extraction |
| `.docx` | `python-docx` | XML parsing |
| `.xlsx` | `openpyxl` | Cell iteration |
| `.pptx` | `python-pptx` | Slide extraction |
| `.py/.js/.ts` | `tree-sitter` | AST parsing |
| `.png/.jpg` | `pytesseract` | OCR |
| `.html` | `beautifulsoup4` | DOM parsing |
| `.json/.yaml` | Built-in | Native parsing |

#### File Scanner Patterns
```python
EXCLUDE_PATTERNS = [
    r'^C:\\Windows\\',
    r'^C:\\Program Files\\',
    r'^C:\\Program Files (x86)\\',
    r'\\.git\\',
    r'\\node_modules\\',
    r'\\__pycache__\\',
    r'\\.venv\\',
    r'\\venv\\',
    r'\\AppData\\Local\\Temp\\',
]
```

### 3. Vector Database Knowledge

#### ChromaDB Architecture
```
┌─────────────────────────────────────────┐
│              ChromaDB                    │
├─────────────────────────────────────────┤
│  Collection: personal_files             │
│  ├── Documents (chunks)                 │
│  ├── Embeddings (vectors)               │
│  ├── Metadata (source, type, date)      │
│  └── Index (HNSW)                       │
└─────────────────────────────────────────┘
```

#### Embedding Models
| Model | Size | Speed | Quality |
|-------|------|-------|---------|
| `all-MiniLM-L6-v2` | 80MB | Fast | Good |
| `all-mpnet-base-v2` | 420MB | Medium | Better |
| `paraphrase-multilingual` | 900MB | Slow | Best |

### 4. LLM Integration Knowledge

#### Zhipu API Patterns
```python
from zhipuai import ZhipuAI

client = ZhipuAI(api_key="your_key")

response = client.chat.completions.create(
    model="glm-4-flash",
    messages=[
        {"role": "system", "content": "You are a personal profile analyzer..."},
        {"role": "user", "content": "Analyze these documents..."}
    ],
    temperature=0.7,
    max_tokens=2000
)
```

#### Profile Extraction Prompts
```python
PROFILE_PROMPT = """
Analyze the following document excerpts and extract:
1. Knowledge domains mentioned
2. Technical skills demonstrated
3. Project experiences described
4. Resources and assets referenced

Documents:
{documents}

Output as JSON with keys: knowledge, skills, projects, resources
"""
```

### 5. Skill Inference Knowledge

#### Programming Language Detection
```python
LANGUAGE_EXTENSIONS = {
    '.py': 'Python',
    '.js': 'JavaScript',
    '.ts': 'TypeScript',
    '.java': 'Java',
    '.cpp': 'C++',
    '.c': 'C',
    '.go': 'Go',
    '.rs': 'Rust',
    '.rb': 'Ruby',
    '.php': 'PHP',
    '.swift': 'Swift',
    '.kt': 'Kotlin',
}
```

#### Framework Detection
```python
FRAMEWORK_SIGNATURES = {
    'react': ['package.json', 'jsx', 'react'],
    'vue': ['vue.config.js', '.vue'],
    'django': ['settings.py', 'urls.py'],
    'flask': ['app.py', 'flask'],
    'fastapi': ['main.py', 'fastapi'],
    'spring': ['pom.xml', 'application.properties'],
}
```

---

## 📊 Schema Definitions

### Document Schema
```python
@dataclass
class Document:
    id: str
    path: str
    content: str
    file_type: str
    created_at: datetime
    modified_at: datetime
    size: int
    metadata: dict
```

### Profile Schema
```python
@dataclass
class PersonalProfile:
    knowledge_domains: List[KnowledgeDomain]
    skills: List[Skill]
    projects: List[Project]
    resources: List[Resource]
    generated_at: datetime
    confidence_score: float
```

### Knowledge Domain Schema
```python
@dataclass
class KnowledgeDomain:
    name: str
    level: str  # beginner, intermediate, expert
    sources: List[str]
    keywords: List[str]
    related_domains: List[str]
```

---

## 🔄 Context Knowledge

### Project Integration
```
ScreenLog.py (Activity Logging)
    │
    ├── Shared Config (config.yaml)
    ├── Shared Output (output/)
    └── Shared Database (screenlog.db)
    │
DigitalProfile.py (Personal Profiling)
    │
    ├── profile_output/
    │   ├── reports/
    │   └── database/
    └── Integrates with ScreenLog data
```

### User Workflow Context
```
1. First Run: Full system scan (30-60 min)
2. Incremental: Daily/weekly updates
3. Query: Real-time Q&A
4. Report: Generate on-demand
```

---

## ✅ Knowledge Base Complete

| Category | Topics | Status |
|----------|--------|--------|
| Domain Knowledge | 5 | ✅ |
| Technical Knowledge | 5 | ✅ |
| Schema Definitions | 3 | ✅ |
| Context Knowledge | 2 | ✅ |

**Next Phase**: Phase 4 - Requirements Engineering
