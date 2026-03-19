# Requirements Engineering: ScreenLog.py

## 1. Functional Requirements

### 1.1 Screen Capture (FR-SC)

| ID | Requirement | Priority | Acceptance Criteria |
|----|-------------|----------|---------------------|
| FR-SC-01 | Capture screenshot every 60 seconds | HIGH | Screenshot saved to assets/screenshots/ |
| FR-SC-02 | Capture all monitors | MEDIUM | Multi-monitor support |
| FR-SC-03 | JPEG format with configurable quality | MEDIUM | File size < 500KB per screenshot |
| FR-SC-04 | Timestamp in filename | HIGH | Format: YYYYMMDD_HHMMSS.jpg |
| FR-SC-05 | Delete screenshots after analysis | HIGH | Cleanup after hourly analysis |

### 1.2 Audio Recording (FR-AR)

| ID | Requirement | Priority | Acceptance Criteria |
|----|-------------|----------|---------------------|
| FR-AR-01 | Continuous audio recording | HIGH | 44.1kHz, 16-bit, mono |
| FR-AR-02 | Split into 1-hour chunks | HIGH | Auto-split at hour boundary |
| FR-AR-03 | WAV format | MEDIUM | Compatible with Whisper |
| FR-AR-04 | Capture system audio + microphone | MEDIUM | Stereo mix or virtual audio |
| FR-AR-05 | Delete audio after analysis | HIGH | Cleanup after hourly analysis |

### 1.3 LLM Analysis (FR-LLM)

| ID | Requirement | Priority | Acceptance Criteria |
|----|-------------|----------|---------------------|
| FR-LLM-01 | Analyze screenshots hourly | HIGH | Extract: documents, programs, websites |
| FR-LLM-02 | Analyze audio transcriptions hourly | HIGH | Extract: meetings, conversations, topics |
| FR-LLM-03 | Use Claude API (primary) | HIGH | Vision + Text analysis |
| FR-LLM-04 | Support local LLM fallback | MEDIUM | Ollama integration |
| FR-LLM-05 | Context continuity across hours | HIGH | Previous analysis informs current |

### 1.4 Work Log Generation (FR-WL)

| ID | Requirement | Priority | Acceptance Criteria |
|----|-------------|----------|---------------------|
| FR-WL-01 | Generate HTML log hourly | HIGH | Professional, readable format |
| FR-WL-02 | Auto-open in browser | HIGH | webbrowser.open() |
| FR-WL-03 | Include timestamps | HIGH | All activities time-stamped |
| FR-WL-04 | Daily summary at 20:00 | HIGH | Comprehensive day report |
| FR-WL-05 | Archive previous logs | MEDIUM | Organized by date |

---

## 2. Non-Functional Requirements

### 2.1 Performance (NFR-PF)

| ID | Requirement | Target | Measurement |
|----|-------------|--------|-------------|
| NFR-PF-01 | CPU usage | < 10% average | Task Manager |
| NFR-PF-02 | Memory usage | < 500MB | Task Manager |
| NFR-PF-03 | Storage per hour | < 100MB | File size check |
| NFR-PF-04 | Startup time | < 5 seconds | Time to first capture |

### 2.2 Reliability (NFR-RL)

| ID | Requirement | Target | Measurement |
|----|-------------|--------|-------------|
| NFR-RL-01 | Continuous operation | 24+ hours | No restart required |
| NFR-RL-02 | Error recovery | Auto-retry 3x | Exception handling |
| NFR-RL-03 | Graceful shutdown | Save state | Signal handling |
| NFR-RL-04 | Data integrity | No data loss | SQLite transactions |

### 2.3 Security & Privacy (NFR-SP)

| ID | Requirement | Target | Implementation |
|----|-------------|--------|----------------|
| NFR-SP-01 | Local storage | 100% | SQLite + local files |
| NFR-SP-02 | API key protection | Environment | .env file |
| NFR-SP-03 | Optional encryption | AES-256 | pyaes library |
| NFR-SP-04 | No cloud storage | Mandatory | Local-only mode |

### 2.4 Usability (NFR-US)

| ID | Requirement | Target | Implementation |
|----|-------------|--------|----------------|
| NFR-US-01 | Easy configuration | YAML file | config.yaml |
| NFR-US-02 | Clear logging | Console + file | logs/screenlog.log |
| NFR-US-03 | Status indicators | Console output | Progress messages |
| NFR-US-04 | Easy install | pip install | requirements.txt |

---

## 3. Technical Specifications

### 3.1 Dependencies

```python
# Core
mss>=9.0.0              # Fast screen capture
Pillow>=10.0.0          # Image processing
pyaudio>=0.2.14         # Audio recording
openai-whisper>=20231117 # Local transcription
anthropic>=0.18.0       # Claude API
schedule>=1.2.0         # Job scheduling
Jinja2>=3.1.0           # HTML templating
python-dotenv>=1.0.0    # Environment variables
PyYAML>=6.0             # Configuration
```

### 3.2 File Structure

```
ScreenLog/
├── ScreenLog.py           # Main script
├── config.yaml            # Configuration
├── requirements.txt       # Dependencies
├── .env.example           # API key template
├── assets/
│   ├── screenshots/       # Screenshot storage
│   └── audio/             # Audio storage
├── output/
│   ├── logs/              # HTML logs
│   └── daily/             # Daily summaries
├── logs/
│   └── screenlog.log      # Application logs
├── templates/
│   ├── hourly_log.html    # Hourly template
│   └── daily_summary.html # Daily template
└── docs/
    ├── VISION.md
    ├── REQUIREMENTS.md
    └── ARCHITECTURE.md
```

### 3.3 Configuration Schema

```yaml
# config.yaml
capture:
  screenshot_interval: 60      # seconds
  audio_sample_rate: 44100
  audio_channels: 1

analysis:
  interval: 3600               # 1 hour in seconds
  llm_provider: "claude"       # claude | ollama
  claude_model: "claude-sonnet-4-6"

output:
  log_dir: "output/logs"
  daily_dir: "output/daily"
  auto_open_browser: true

storage:
  screenshot_dir: "assets/screenshots"
  audio_dir: "assets/audio"
  cleanup_after_analysis: true

daily_summary:
  time: "20:00"                # 24-hour format
```

---

## 4. Acceptance Criteria

### 4.1 Scenario: Normal Operation

**Given**: ScreenLog.py is running
**When**: 1 hour passes
**Then**:
- 60 screenshots captured and deleted
- 1 hour of audio recorded and deleted
- 1 HTML log generated and opened
- Analysis stored in SQLite

### 4.2 Scenario: Daily Summary

**Given**: ScreenLog.py is running
**When**: Time reaches 20:00
**Then**:
- Daily summary HTML generated
- Summary opened in browser
- All hourly analyses consolidated

### 4.3 Scenario: Error Recovery

**Given**: API call fails
**When**: Network error occurs
**Then**:
- Retry 3 times with exponential backoff
- Log error to file
- Continue operation

---

## 5. User Approval

- [ ] Requirements reviewed and approved
- [ ] Technical approach confirmed
- [ ] Ready to proceed to Phase 5 (Architecture)

*Generated by Super-Skill V3.10 - Requirements Engineering Module*
