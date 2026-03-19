# Architecture Design: ScreenLog.py

## System Architecture

```
┌─────────────────────────────────────────────────────────────────────────┐
│                         ScreenLog.py System                              │
├─────────────────────────────────────────────────────────────────────────┤
│                                                                          │
│  ┌────────────────────────────────────────────────────────────────────┐ │
│  │                        Main Controller                              │ │
│  │                     (ScreenLog.py)                                  │ │
│  │  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐                │ │
│  │  │ Scheduler   │  │ Config      │  │ Logger      │                │ │
│  │  │ Manager     │  │ Manager     │  │             │                │ │
│  │  └─────────────┘  └─────────────┘  └─────────────┘                │ │
│  └────────────────────────────────────────────────────────────────────┘ │
│                              │                                           │
│         ┌────────────────────┼────────────────────┐                     │
│         ▼                    ▼                    ▼                     │
│  ┌─────────────┐      ┌─────────────┐      ┌─────────────┐             │
│  │   Screen    │      │   Audio     │      │  Analysis   │             │
│  │   Capture   │      │   Capture   │      │  Engine     │             │
│  │   Module    │      │   Module    │      │             │             │
│  ├─────────────┤      ├─────────────┤      ├─────────────┤             │
│  │ - mss       │      │ - pyaudio   │      │ - Claude    │             │
│  │ - threading │      │ - soundfile │      │ - Whisper   │             │
│  │ - timer     │      │ - threading │      │ - Jinja2    │             │
│  └──────┬──────┘      └──────┬──────┘      └──────┬──────┘             │
│         │                    │                    │                     │
│         ▼                    ▼                    ▼                     │
│  ┌────────────────────────────────────────────────────────────────────┐ │
│  │                        Storage Layer                                │ │
│  │  ┌───────────────┐  ┌───────────────┐  ┌───────────────┐          │ │
│  │  │ SQLite DB     │  │ Screenshot    │  │ Audio Files   │          │ │
│  │  │ (metadata)    │  │ Files (.jpg)  │  │ (.wav)        │          │ │
│  │  └───────────────┘  └───────────────┘  └───────────────┘          │ │
│  └────────────────────────────────────────────────────────────────────┘ │
│                              │                                           │
│                              ▼                                           │
│  ┌────────────────────────────────────────────────────────────────────┐ │
│  │                        Output Layer                                 │ │
│  │  ┌───────────────┐  ┌───────────────┐  ┌───────────────┐          │ │
│  │  │ HTML Logs     │  │ Daily Summary │  │ Browser       │          │ │
│  │  │ (hourly)      │  │ (20:00)       │  │ Auto-open     │          │ │
│  │  └───────────────┘  └───────────────┘  └───────────────┘          │ │
│  └────────────────────────────────────────────────────────────────────┘ │
│                                                                          │
└─────────────────────────────────────────────────────────────────────────┘
```

## Module Design

### 1. Main Controller (ScreenLog.py)

```python
class ScreenLog:
    """Main controller for the application"""

    def __init__(self, config_path: str)
    def start(self) -> None
    def stop(self) -> None
    def run_hourly_analysis(self) -> None
    def generate_daily_summary(self) -> None
```

### 2. Screen Capture Module

```python
class ScreenCapture:
    """Handles periodic screenshot capture"""

    def __init__(self, output_dir: str, interval: int)
    def start(self) -> None
    def stop(self) -> None
    def capture(self) -> str  # Returns file path
    def get_pending_screenshots(self) -> List[str]
    def cleanup(self, files: List[str]) -> None
```

### 3. Audio Capture Module

```python
class AudioCapture:
    """Handles continuous audio recording"""

    def __init__(self, output_dir: str, sample_rate: int)
    def start(self) -> None
    def stop(self) -> None
    def get_current_chunk(self) -> str  # Returns file path
    def start_new_chunk(self) -> None
    def cleanup(self, file: str) -> None
```

### 4. Analysis Engine

```python
class AnalysisEngine:
    """Handles LLM-based analysis"""

    def __init__(self, api_key: str, model: str)
    def analyze_screenshots(self, paths: List[str]) -> Dict
    def analyze_audio(self, audio_path: str) -> Dict
    def generate_summary(self, analyses: List[Dict]) -> str
```

### 5. Storage Manager

```python
class StorageManager:
    """Handles database operations"""

    def __init__(self, db_path: str)
    def save_analysis(self, analysis: Dict) -> int
    def get_analyses(self, date: str) -> List[Dict]
    def get_previous_context(self) -> str
```

### 6. Log Generator

```python
class LogGenerator:
    """Generates HTML logs"""

    def __init__(self, template_dir: str, output_dir: str)
    def generate_hourly_log(self, analysis: Dict) -> str
    def generate_daily_summary(self, analyses: List[Dict]) -> str
```

## Data Flow

```
┌──────────────────────────────────────────────────────────────────────┐
│                         Hourly Cycle                                  │
├──────────────────────────────────────────────────────────────────────┤
│                                                                       │
│  T=0min          T=1-59min           T=60min                         │
│    │                │                    │                            │
│    ▼                ▼                    ▼                            │
│ ┌─────┐        ┌─────────┐         ┌──────────┐                      │
│ │Start│───60s──│Capture  │───60s───│  Hourly  │                      │
│ │     │  loop  │Screenshot│  loop   │ Analysis │                      │
│ └─────┘        └─────────┘         └──────────┘                      │
│    │                │                    │                            │
│    ▼                ▼                    ▼                            │
│ ┌─────────┐    ┌─────────┐         ┌──────────┐                      │
│ │  Audio  │    │  Save   │         │  Collect │                      │
│ │ Record  │    │ to disk │         │  Assets  │                      │
│ │ (cont.) │    └─────────┘         └──────────┘                      │
│ └─────────┘                              │                            │
│                                          ▼                            │
│                                    ┌──────────┐                      │
│                                    │  Whisper │                      │
│                                    │ Transcribe│                      │
│                                    └──────────┘                      │
│                                          │                            │
│                                          ▼                            │
│                                    ┌──────────┐                      │
│                                    │  Claude  │                      │
│                                    │ Analyze  │                      │
│                                    └──────────┘                      │
│                                          │                            │
│                                          ▼                            │
│                                    ┌──────────┐                      │
│                                    │  Generate│                      │
│                                    │  HTML    │                      │
│                                    └──────────┘                      │
│                                          │                            │
│                                          ▼                            │
│                                    ┌──────────┐                      │
│                                    │  Cleanup │                      │
│                                    │  Assets  │                      │
│                                    └──────────┘                      │
│                                                                       │
└──────────────────────────────────────────────────────────────────────┘
```

## Database Schema

```sql
-- Analysis records
CREATE TABLE analyses (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
    type TEXT CHECK(type IN ('hourly', 'daily')),
    screen_analysis TEXT,      -- JSON
    audio_analysis TEXT,       -- JSON
    summary TEXT,
    html_path TEXT
);

-- Activity records (extracted from analysis)
CREATE TABLE activities (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    analysis_id INTEGER,
    activity_type TEXT,        -- document, coding, browsing, meeting
    title TEXT,
    description TEXT,
    start_time DATETIME,
    end_time DATETIME,
    FOREIGN KEY (analysis_id) REFERENCES analyses(id)
);

-- Context for continuity
CREATE TABLE context (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    context_text TEXT
);

-- Full-text search
CREATE VIRTUAL TABLE analyses_fts USING fts5(
    summary,
    screen_analysis,
    audio_analysis
);
```

## Error Handling Strategy

```
┌─────────────────────────────────────────────────────────────────────┐
│                      Error Handling Layers                          │
├─────────────────────────────────────────────────────────────────────┤
│                                                                     │
│  Level 1: Component Level                                          │
│  ├── Try-catch in each module                                      │
│  ├── Log error with context                                        │
│  └── Return None/error code                                        │
│                                                                     │
│  Level 2: System Level                                             │
│  ├── Retry with exponential backoff (3x)                           │
│  ├── Fallback to alternative (e.g., local LLM)                     │
│  └── Continue operation if non-critical                            │
│                                                                     │
│  Level 3: Recovery Level                                           │
│  ├── Auto-restart failed components                                │
│  ├── State persistence for recovery                                │
│  └── Graceful degradation (audio-only if screen fails)             │
│                                                                     │
└─────────────────────────────────────────────────────────────────────┘
```

## Performance Targets

| Component | CPU Target | Memory Target | Storage Target |
|-----------|------------|---------------|----------------|
| Screen Capture | < 2% | < 50MB | 60MB/hour |
| Audio Capture | < 1% | < 30MB | 40MB/hour |
| Whisper | < 50% (spike) | < 200MB | - |
| LLM Analysis | N/A (API) | < 10MB | - |
| Total Average | < 10% | < 500MB | 100MB/hour |

---

*Generated by Super-Skill V3.10 - Architecture Design Module*
