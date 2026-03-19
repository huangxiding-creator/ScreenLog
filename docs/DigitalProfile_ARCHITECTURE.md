# DigitalProfile.py - System Architecture

## 🏗️ High-Level Architecture

```
┌─────────────────────────────────────────────────────────────────────────┐
│                         DigitalProfile.py                                │
│                    Personal Digital Profile Analyzer                     │
├─────────────────────────────────────────────────────────────────────────┤
│                                                                          │
│  ┌─────────────┐    ┌─────────────┐    ┌─────────────────────────────┐  │
│  │   CLI/UI    │───▶│   Scanner   │───▶│        Parser Hub           │  │
│  │  Interface  │    │   Engine    │    │                             │  │
│  └─────────────┘    └─────────────┘    │  ┌─────────┐  ┌─────────┐   │  │
│         │                               │  │ TXT/MD  │  │ PDF/DOCX│   │  │
│         │                               │  │ Parser  │  │ Parser  │   │  │
│         ▼                               │  └─────────┘  └─────────┘   │  │
│  ┌─────────────┐                        │  ┌─────────┐  ┌─────────┐   │  │
│  │   Query     │                        │  │  Code   │  │  Image  │   │  │
│  │   Engine    │                        │  │ Parser  │  │  OCR    │   │  │
│  └─────────────┘                        │  └─────────┘  └─────────┘   │  │
│         │                               └─────────────────────────────┘  │
│         │                                          │                      │
│         ▼                                          ▼                      │
│  ┌─────────────────────────────────────────────────────────────────────┐│
│  │                        Processing Pipeline                           ││
│  │  ┌───────────┐    ┌───────────┐    ┌───────────┐    ┌───────────┐  ││
│  │  │  Chunker  │───▶│ Embedder  │───▶│  Indexer  │───▶│ Profiler  │  ││
│  │  │           │    │           │    │           │    │           │  ││
│  │  └───────────┘    └───────────┘    └───────────┘    └───────────┘  ││
│  └─────────────────────────────────────────────────────────────────────┘│
│         │                                          │                      │
│         ▼                                          ▼                      │
│  ┌─────────────────────┐              ┌─────────────────────────────┐   │
│  │   Zhipu GLM-4-flash │              │        ChromaDB              │   │
│  │      (LLM API)      │              │    (Vector Database)         │   │
│  └─────────────────────┘              └─────────────────────────────┘   │
│                                                │                         │
│                                                ▼                         │
│  ┌─────────────────────────────────────────────────────────────────────┐│
│  │                         Output Layer                                 ││
│  │  ┌───────────┐    ┌───────────┐    ┌───────────┐    ┌───────────┐  ││
│  │  │ HTML/MD   │    │   JSON    │    │   CLI     │    │  ScreenLog│  ││
│  │  │  Report   │    │  Export   │    │   Output  │    │ Integration│ ││
│  │  └───────────┘    └───────────┘    └───────────┘    └───────────┘  ││
│  └─────────────────────────────────────────────────────────────────────┘│
└─────────────────────────────────────────────────────────────────────────┘
```

---

## 📦 Module Architecture

### 1. Scanner Module (`scanner.py`)

```python
class FileScanner:
    """Recursive file scanner with smart exclusion."""

    def __init__(self, config: Config):
        self.exclude_patterns = config.get('scanner.exclude_patterns')
        self.max_depth = config.get('scanner.max_depth', 20)
        self.parallel_workers = config.get('scanner.workers', 4)

    def scan(self, root_path: str) -> Iterator[FileInfo]:
        """Yield file information for each valid file."""
        pass

    def should_exclude(self, path: str) -> bool:
        """Check if path matches exclusion patterns."""
        pass
```

### 2. Parser Hub Module (`parsers/`)

```python
class ParserHub:
    """Multi-format document parser."""

    def __init__(self):
        self.parsers = {
            '.txt': TextParser(),
            '.md': MarkdownParser(),
            '.pdf': PDFParser(),
            '.docx': WordParser(),
            '.xlsx': ExcelParser(),
            '.py': CodeParser('python'),
            '.js': CodeParser('javascript'),
            # ... more parsers
        }

    def parse(self, file_path: str) -> ParsedDocument:
        """Parse file and return structured content."""
        pass

    def get_parser(self, extension: str) -> BaseParser:
        """Get appropriate parser for file type."""
        pass
```

### 3. Vector Database Module (`vector_db.py`)

```python
class VectorDatabase:
    """ChromaDB wrapper for document embeddings."""

    def __init__(self, db_path: str, embedding_model: str):
        self.client = chromadb.PersistentClient(path=db_path)
        self.collection = self.client.get_or_create_collection("documents")
        self.embedder = SentenceTransformer(embedding_model)

    def add_documents(self, documents: List[Document]):
        """Add documents with embeddings to collection."""
        pass

    def query(self, query_text: str, n_results: int = 10) -> List[Result]:
        """Semantic search for relevant documents."""
        pass

    def get_stats(self) -> Dict:
        """Return database statistics."""
        pass
```

### 4. Profile Generator Module (`profiler.py`)

```python
class ProfileGenerator:
    """Generate personal profile from analyzed content."""

    def __init__(self, llm_client: LLMClient, vector_db: VectorDatabase):
        self.llm = llm_client
        self.db = vector_db

    def generate_profile(self) -> PersonalProfile:
        """Generate comprehensive personal profile."""
        return PersonalProfile(
            knowledge_domains=self._extract_knowledge(),
            skills=self._extract_skills(),
            projects=self._extract_projects(),
            resources=self._extract_resources()
        )

    def _extract_knowledge(self) -> List[KnowledgeDomain]:
        """Extract knowledge domains from documents."""
        pass

    def _extract_skills(self) -> List[Skill]:
        """Infer skills from code and documents."""
        pass
```

### 5. LLM Integration Module (`llm.py`)

```python
class ZhipuClient:
    """Zhipu GLM-4-flash API client."""

    def __init__(self, api_key: str):
        self.client = ZhipuAI(api_key=api_key)
        self.model = "glm-4-flash"

    def analyze(self, prompt: str, context: List[str]) -> str:
        """Analyze content with context."""
        response = self.client.chat.completions.create(
            model=self.model,
            messages=[
                {"role": "system", "content": PROFILE_SYSTEM_PROMPT},
                {"role": "user", "content": self._build_prompt(prompt, context)}
            ]
        )
        return response.choices[0].message.content

    def query(self, question: str, context: List[str]) -> Answer:
        """Answer question based on context."""
        pass
```

### 6. Report Generator Module (`reporter.py`)

```python
class ReportGenerator:
    """Generate profile reports in multiple formats."""

    def __init__(self, template_dir: str):
        self.env = Environment(loader=FileSystemLoader(template_dir))

    def generate_html(self, profile: PersonalProfile) -> str:
        """Generate HTML visual report."""
        pass

    def generate_markdown(self, profile: PersonalProfile) -> str:
        """Generate Markdown report."""
        pass

    def generate_json(self, profile: PersonalProfile) -> str:
        """Generate JSON export."""
        pass
```

---

## 🔄 Data Flow Architecture

```
┌──────────────────────────────────────────────────────────────────┐
│                        DATA FLOW                                  │
├──────────────────────────────────────────────────────────────────┤
│                                                                   │
│  1. SCAN PHASE                                                    │
│     File System ──▶ Scanner ──▶ FileInfo[] ──▶ Queue             │
│                                                                   │
│  2. PARSE PHASE                                                   │
│     Queue ──▶ Parser Hub ──▶ ParsedDocument ──▶ Chunker          │
│                                                                   │
│  3. EMBED PHASE                                                   │
│     Chunks ──▶ Embedder ──▶ Vectors ──▶ ChromaDB                 │
│                                                                   │
│  4. PROFILE PHASE                                                 │
│     ChromaDB ──▶ Retriever ──▶ Context ──▶ LLM ──▶ Profile       │
│                                                                   │
│  5. QUERY PHASE                                                   │
│     Question ──▶ Retriever ──▶ Context ──▶ LLM ──▶ Answer        │
│                                                                   │
│  6. REPORT PHASE                                                  │
│     Profile ──▶ Reporter ──▶ HTML/MD/JSON                        │
│                                                                   │
└──────────────────────────────────────────────────────────────────┘
```

---

## 🗄️ Database Schema

### ChromaDB Collections

```python
# Collection: documents
{
    "ids": ["doc_001", "doc_002", ...],
    "embeddings": [[0.1, 0.2, ...], ...],
    "metadatas": [
        {
            "source": "/path/to/file.pdf",
            "type": "pdf",
            "chunk_index": 0,
            "created_at": "2026-03-19T10:00:00"
        },
        ...
    ],
    "documents": ["chunk text content...", ...]
}

# Collection: profile_cache
{
    "ids": ["knowledge_domains", "skills", "projects", "resources"],
    "embeddings": [...],
    "metadatas": [...],
    "documents": ["JSON serialized profile data", ...]
}
```

### SQLite Metadata DB

```sql
CREATE TABLE scan_history (
    id INTEGER PRIMARY KEY,
    path TEXT NOT NULL,
    file_hash TEXT,
    scanned_at TIMESTAMP,
    status TEXT
);

CREATE TABLE file_metadata (
    id INTEGER PRIMARY KEY,
    path TEXT UNIQUE,
    file_type TEXT,
    size INTEGER,
    created_at TIMESTAMP,
    modified_at TIMESTAMP,
    indexed_at TIMESTAMP
);
```

---

## 🚀 Technology Stack

| Layer | Technology | Purpose |
|-------|------------|---------|
| **CLI** | `argparse`, `rich` | Command-line interface |
| **Scanner** | `pathlib`, `fnmatch` | File discovery |
| **Parsing** | `PyPDF2`, `python-docx`, `tree-sitter` | Document extraction |
| **OCR** | `pytesseract`, `Pillow` | Image text extraction |
| **Embedding** | `sentence-transformers` | Local embeddings |
| **Vector DB** | `chromadb` | Semantic storage |
| **LLM** | `zhipuai` | GLM-4-flash API |
| **Templates** | `jinja2` | Report generation |
| **Config** | `yaml`, `python-dotenv` | Configuration |
| **Logging** | `loguru` | Structured logging |

---

## 📁 Project Structure

```
ScreenLog/
├── DigitalProfile.py           # Main entry point
├── digitalprofile/             # Core package
│   ├── __init__.py
│   ├── scanner.py              # File scanner
│   ├── parser_hub.py           # Parser coordinator
│   ├── parsers/                # Format-specific parsers
│   │   ├── __init__.py
│   │   ├── text.py
│   │   ├── markdown.py
│   │   ├── pdf.py
│   │   ├── office.py           # Word, Excel, PPT
│   │   ├── code.py             # Source code
│   │   └── image.py            # OCR
│   ├── vector_db.py            # ChromaDB wrapper
│   ├── embedder.py             # Embedding generation
│   ├── profiler.py             # Profile generation
│   ├── llm.py                  # Zhipu integration
│   ├── reporter.py             # Report generation
│   └── qa_engine.py            # Q&A interface
├── templates/profile/          # Report templates
│   ├── profile_report.html
│   └── profile_report.md
├── config_profile.yaml         # Profile-specific config
├── requirements-profile.txt    # Profile dependencies
└── docs/                       # Documentation
    ├── DigitalProfile_VISION.md
    ├── DigitalProfile_FEASIBILITY.md
    ├── DigitalProfile_REQUIREMENTS.md
    └── DigitalProfile_ARCHITECTURE.md
```

---

## 🔌 Integration with ScreenLog

```yaml
# Shared configuration in config.yaml
profile:
  enabled: true
  scan_paths:
    - ~/Documents
    - ~/Projects
  exclude_patterns:
    - "*.tmp"
    - "*.cache"
  output_dir: output/profile

# Database sharing
database:
  screenlog: screenlog.db
  profile: profile_output/database/chroma
```

---

## ✅ Architecture Review Checklist

- [x] Modular design with clear boundaries
- [x] Extensible parser architecture
- [x] Local-first privacy approach
- [x] Graceful degradation patterns
- [x] Configuration-driven behavior
- [x] Comprehensive error handling
- [x] Progress reporting hooks

**Architecture Status**: ✅ APPROVED
**Next Phase**: Phase 6 - WBS (Work Breakdown Structure)
