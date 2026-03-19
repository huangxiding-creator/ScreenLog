# ScreenLog.py - AI-Native Work Activity Logger

## Vision Statement

**Transform every computer interaction into an intelligent, searchable work journal.**

ScreenLog.py is a 24/7 AI-powered activity monitoring system that captures screen activity and ambient audio, analyzes them using large language models, and automatically generates structured work logs - all running locally with zero cloud dependency.

## AI-Enhanced vs AI-Native

### AI-Enhanced (Traditional)
- Manual screenshot review
- Simple keyword extraction
- Static report templates
- Post-hoc analysis

### AI-Native (ScreenLog)
- **Intelligent Event Detection**: Only captures when meaningful activity occurs
- **Semantic Understanding**: Understands context, not just text
- **Dynamic Log Generation**: Adapts to different work patterns
- **Continuous Learning**: Improves from historical patterns

## Core Value Proposition

| Feature | Benefit |
|---------|---------|
| Every-minute capture | Never miss important context |
| Hourly AI analysis | Real-time work documentation |
| Auto HTML generation | Shareable, professional logs |
| 20:00 daily summary | Complete daily activity report |
| Local processing | 100% privacy, no cloud |

## Inspired By

- **[screenpipe](https://github.com/screenpipe/screenpipe)** - Event-driven capture architecture
- **[OpenAI Whisper](https://github.com/openai/whisper)** - Local audio transcription
- **[LangChain](https://github.com/langchain-ai/langchain)** - Chain-based AI workflows

## Target Users

1. **Knowledge Workers** - Automatic timesheets and activity logs
2. **Remote Teams** - Transparent work documentation
3. **Consultants** - Client billing evidence
4. **Researchers** - Research activity tracking
5. **Developers** - Coding session documentation

## Technical Vision

```
┌─────────────────────────────────────────────────────────────┐
│                    ScreenLog.py Architecture                 │
├─────────────────────────────────────────────────────────────┤
│                                                              │
│  ┌──────────────┐    ┌──────────────┐    ┌──────────────┐  │
│  │ Screen       │    │ Audio        │    │ LLM          │  │
│  │ Capture      │    │ Capture      │    │ Analysis     │  │
│  │ (1/min)      │    │ (continuous) │    │ (hourly)     │  │
│  └──────┬───────┘    └──────┬───────┘    └──────┬───────┘  │
│         │                   │                   │           │
│         ▼                   ▼                   ▼           │
│  ┌──────────────────────────────────────────────────────┐  │
│  │              Local Storage (SQLite)                   │  │
│  └──────────────────────────────────────────────────────┘  │
│                           │                                 │
│                           ▼                                 │
│  ┌──────────────┐    ┌──────────────┐    ┌──────────────┐  │
│  │ HTML Log     │    │ Daily        │    │ Browser      │  │
│  │ Generation   │    │ Summary      │    │ Auto-Open    │  │
│  │ (hourly)     │    │ (20:00)      │    │              │  │
│  └──────────────┘    └──────────────┘    └──────────────┘  │
│                                                              │
└─────────────────────────────────────────────────────────────┘
```

## Success Metrics

- **Stability**: 24+ hours continuous operation without restart
- **Accuracy**: 90%+ correct activity classification
- **Performance**: <10% CPU, <500MB RAM average
- **Storage**: <100MB/hour for screenshots + audio
- **Privacy**: 100% local processing, zero cloud data

## Version History

- **v0.1.0** - Initial development (current)
