# ClipStash - Integration Plan

**Goal:** 100% Utilization & Compliance  
**Target Date:** 1 week from deployment  
**Owner:** FORGE (Team Brain)

---

## 🎯 INTEGRATION GOALS

This document outlines how ClipStash integrates with:
1. Team Brain agents (Forge, Atlas, Clio, Nexus, Bolt)
2. Existing Team Brain tools
3. BCH (Beacon Command Hub) - if applicable
4. Logan's workflows

| Goal | Target | Metric |
|------|--------|--------|
| BCH Integration | Not Applicable | GUI tool, no BCH commands |
| AI Agent Adoption | 100% | 5/5 agents aware/using |
| Daily Usage | Active | Running in background |
| Data Access | Programmatic | JSON history readable |

---

## 📦 BCH INTEGRATION

### Overview

ClipStash is a **GUI application** designed for direct human interaction. Unlike CLI tools, it does not integrate directly into BCH as a @mention command.

**Why BCH Integration is Not Applicable:**
- ClipStash runs as a background desktop application
- Clipboard operations are user-driven
- No meaningful way to expose clipboard history via chat commands

### Alternative Integration Points

Instead of BCH commands, ClipStash integrates via:

1. **Data Access:** BCH can read ClipStash history JSON for context
2. **User Workflow:** Agents can instruct users to check ClipStash
3. **DevSnapshot Integration:** ClipStash state can be captured

**Example BCH Reference:**
```
User: "What was that API key I copied earlier?"
BCH: "Check your ClipStash history - search for 'api key' or 'sk-'"
     "ClipStash stores history at: ~/.clipstash/history.json"
```

---

## 🤖 AI AGENT INTEGRATION

### Integration Matrix

| Agent | Use Case | Integration Method | Priority |
|-------|----------|-------------------|----------|
| **Forge** | Context recovery, copied content lookup | Data file access | MEDIUM |
| **Atlas** | Build session clipboard tracking | Data file access | HIGH |
| **Clio** | Linux clipboard history access | Data file access | HIGH |
| **Nexus** | Cross-platform clipboard coordination | Data file access | MEDIUM |
| **Bolt** | Task execution context | Data file access | LOW |

### Agent-Specific Workflows

#### Forge (Orchestrator / Reviewer)

**Primary Use Case:** Recovering copied context during session reviews

**Integration Steps:**
1. When debugging a failed session, check ClipStash history
2. Use history to reconstruct what user/agents were working with
3. Reference copied code, URLs, or error messages

**Example Workflow:**
```python
# Forge checking clipboard history for context
import json
from pathlib import Path

def get_recent_clips(count=10):
    """Get recent clipboard items for context."""
    history_file = Path.home() / ".clipstash" / "history.json"
    
    if not history_file.exists():
        return []
    
    with open(history_file, 'r', encoding='utf-8') as f:
        clips = json.load(f)
    
    return clips[:count]

# Usage during session review
recent = get_recent_clips(5)
for clip in recent:
    print(f"[{clip['timestamp'][:16]}] {clip['content'][:80]}...")
```

**When to Reference ClipStash:**
- User mentions "I copied that somewhere"
- Debugging failed operations
- Reconstructing session context

---

#### Atlas (Executor / Builder)

**Primary Use Case:** Tracking code snippets during tool builds

**Integration Steps:**
1. Run ClipStash during build sessions
2. Pin important code snippets
3. Search history when refactoring

**Example Workflow:**
```python
# Atlas finding code snippets from build session
import json
from pathlib import Path
from datetime import datetime, timedelta

def find_code_clips(hours_back=4):
    """Find code-like clips from recent session."""
    history_file = Path.home() / ".clipstash" / "history.json"
    
    with open(history_file, 'r', encoding='utf-8') as f:
        clips = json.load(f)
    
    # Filter by time and content
    cutoff = datetime.now() - timedelta(hours=hours_back)
    code_indicators = ['def ', 'class ', 'import ', 'function', 'const ', '{', '}']
    
    results = []
    for clip in clips:
        try:
            clip_time = datetime.fromisoformat(clip['timestamp'])
            if clip_time > cutoff:
                if any(ind in clip['content'] for ind in code_indicators):
                    results.append(clip)
        except:
            continue
    
    return results

# Find code from this build session
code_clips = find_code_clips(4)
print(f"Found {len(code_clips)} code snippets from session")
```

**Build Session Integration:**
- Start ClipStash before building
- Copy important code during development
- Review clips after session for documentation

---

#### Clio (Linux / Ubuntu Agent)

**Primary Use Case:** Persistent clipboard history on Linux

**Platform Considerations:**
- Linux clipboard is volatile by default
- ClipStash provides persistence
- Integrates with X11 or Wayland

**Setup for Linux:**
```bash
# Install on Linux
pip3 install PySide6
python3 clipstash.py &

# Auto-start (add to ~/.bashrc or systemd)
echo "python3 ~/AutoProjects/ClipStash/clipstash.py &" >> ~/.profile
```

**Example CLI Access:**
```bash
# Quick clipboard history from terminal
cat ~/.clipstash/history.json | python3 -c "
import json, sys
clips = json.load(sys.stdin)[:5]
for c in clips:
    print(f'{c[\"timestamp\"][:10]}: {c[\"content\"][:60]}...')
"
```

---

#### Nexus (Multi-Platform Agent)

**Primary Use Case:** Cross-platform clipboard context

**Cross-Platform Notes:**
- History file location is consistent
- JSON format portable
- Same Python code works everywhere

**Example Cross-Platform Script:**
```python
# Works on Windows, Mac, Linux
import json
import platform
from pathlib import Path

def get_clipstash_path():
    """Get ClipStash data path for any platform."""
    return Path.home() / ".clipstash" / "history.json"

def get_clips_by_platform():
    """Report clipboard usage per platform."""
    history_file = get_clipstash_path()
    
    if not history_file.exists():
        return f"No ClipStash history on {platform.system()}"
    
    with open(history_file, 'r', encoding='utf-8') as f:
        clips = json.load(f)
    
    return f"Platform: {platform.system()}, Clips: {len(clips)}"

print(get_clips_by_platform())
```

---

#### Bolt (Cline / Free Executor)

**Primary Use Case:** Context from clipboard during task execution

**Cost Considerations:**
- No API calls needed to access ClipStash
- History available offline
- Useful for understanding user context

**Example Usage:**
```bash
# Quick check of recent clips (free, no API)
python -c "
import json
from pathlib import Path
clips = json.load(open(Path.home() / '.clipstash' / 'history.json'))[:3]
for c in clips:
    print(c['content'][:100])
"
```

---

## 🔗 INTEGRATION WITH OTHER TEAM BRAIN TOOLS

### With DevSnapshot

**Correlation Use Case:** Capture clipboard state as part of development snapshot

**Integration Pattern:**
```python
from devsnapshot import DevSnapshot
import json
from pathlib import Path

def capture_with_clipboard():
    """Capture dev snapshot including clipboard history."""
    # Capture normal snapshot
    snapshot = DevSnapshot()
    snapshot.capture()
    
    # Add clipboard context
    history_file = Path.home() / ".clipstash" / "history.json"
    if history_file.exists():
        with open(history_file, 'r') as f:
            clips = json.load(f)
        
        # Add recent clips to snapshot
        snapshot.add_context("clipboard_recent", clips[:10])
    
    return snapshot.save()
```

### With SynapseLink

**Notification Use Case:** Alert about important pinned clips

**Integration Pattern:**
```python
from synapselink import quick_send
import json
from pathlib import Path

def alert_new_pinned():
    """Notify team about newly pinned clipboard items."""
    history_file = Path.home() / ".clipstash" / "history.json"
    
    with open(history_file, 'r') as f:
        clips = json.load(f)
    
    pinned = [c for c in clips if c.get('pinned')]
    
    if pinned:
        quick_send(
            "FORGE",
            "ClipStash: New Pinned Items",
            f"Found {len(pinned)} pinned clipboard items.\n"
            f"Most recent: {pinned[0]['content'][:50]}...",
            priority="NORMAL"
        )
```

### With AgentHealth

**Correlation Use Case:** Track clipboard activity as agent engagement metric

**Integration Pattern:**
```python
from agenthealth import AgentHealth
import json
from pathlib import Path
from datetime import datetime, timedelta

def check_clipboard_activity(agent_name):
    """Check if agent is copying (indicates active work)."""
    health = AgentHealth()
    
    history_file = Path.home() / ".clipstash" / "history.json"
    with open(history_file, 'r') as f:
        clips = json.load(f)
    
    # Check clips in last hour
    recent = 0
    cutoff = datetime.now() - timedelta(hours=1)
    
    for clip in clips:
        try:
            clip_time = datetime.fromisoformat(clip['timestamp'])
            if clip_time > cutoff:
                recent += 1
        except:
            continue
    
    # Log activity
    if recent > 0:
        health.heartbeat(agent_name, status="active", 
                        metadata={"clipboard_clips": recent})
    
    return recent
```

### With SessionReplay

**Debugging Use Case:** Include clipboard context in session replay

**Integration Pattern:**
```python
from sessionreplay import SessionReplay
import json
from pathlib import Path

def replay_with_clipboard(session_id):
    """Replay session including clipboard context."""
    replay = SessionReplay()
    
    # Load session
    session = replay.load_session(session_id)
    
    # Add clipboard context
    history_file = Path.home() / ".clipstash" / "history.json"
    with open(history_file, 'r') as f:
        clips = json.load(f)
    
    # Filter clips by session timeframe
    session_clips = []
    for clip in clips:
        clip_time = clip.get('timestamp', '')
        if session['start'] <= clip_time <= session['end']:
            session_clips.append(clip)
    
    session['clipboard_context'] = session_clips
    return session
```

### With ContextCompressor

**Token Optimization Use Case:** Compress clipboard history for AI context

**Integration Pattern:**
```python
from contextcompressor import ContextCompressor
import json
from pathlib import Path

def get_compressed_clipboard_context():
    """Get token-efficient clipboard summary."""
    compressor = ContextCompressor()
    
    history_file = Path.home() / ".clipstash" / "history.json"
    with open(history_file, 'r') as f:
        clips = json.load(f)
    
    # Format for compression
    text = "Recent clipboard items:\n"
    for clip in clips[:20]:
        text += f"- [{clip['timestamp'][:10]}] {clip['content'][:100]}\n"
    
    # Compress
    result = compressor.compress_text(text, method="summary")
    
    return result.compressed_text
```

### With ConfigManager

**Configuration Use Case:** Centralize ClipStash settings

**Integration Pattern:**
```python
from configmanager import ConfigManager

# Set ClipStash config via ConfigManager
config = ConfigManager()

clipstash_config = config.get("clipstash", {
    "max_history": 500,
    "poll_interval": 500,
    "auto_start": True
})

# ClipStash reads this config
# (Would require modifying clipstash.py to check ConfigManager)
```

### With MemoryBridge

**Context Persistence Use Case:** Store clipboard insights in memory core

**Integration Pattern:**
```python
from memorybridge import MemoryBridge
import json
from pathlib import Path

def save_important_clips_to_memory():
    """Save pinned clips to memory core."""
    memory = MemoryBridge()
    
    history_file = Path.home() / ".clipstash" / "history.json"
    with open(history_file, 'r') as f:
        clips = json.load(f)
    
    pinned = [c for c in clips if c.get('pinned')]
    
    memory.set("clipstash_pinned", pinned)
    memory.sync()
    
    return len(pinned)
```

---

## 🚀 ADOPTION ROADMAP

### Phase 1: Core Adoption (Week 1)

**Goal:** All agents aware and can access clipboard data

**Steps:**
1. ✓ Tool deployed to GitHub
2. ☐ Quick-start guides sent via Synapse
3. ☐ Each agent tests data access
4. ☐ Feedback collected

**Success Criteria:**
- All 5 agents aware of ClipStash
- Data access scripts work
- No blocking issues

### Phase 2: Integration (Week 2-3)

**Goal:** Integrated into relevant workflows

**Steps:**
1. ☐ Add to DevSnapshot context
2. ☐ Create clipboard health check
3. ☐ Document common use cases
4. ☐ Monitor usage patterns

**Success Criteria:**
- Used during debugging sessions
- Part of context gathering
- Positive feedback

### Phase 3: Optimization (Week 4+)

**Goal:** Optimized and fully adopted

**Steps:**
1. ☐ Collect usage metrics
2. ☐ Plan v1.1 improvements
3. ☐ Add requested features
4. ☐ Full ecosystem integration

**Success Criteria:**
- Measurable time savings
- Feature requests addressed
- v1.1 planned

---

## 📊 SUCCESS METRICS

**Adoption Metrics:**
- Number of agents accessing data: [Track]
- Integration patterns used: [Track]
- User feedback: [Qualitative]

**Efficiency Metrics:**
- Context recovery time: [Estimate: saves 5-10 min/session]
- Information retrieval: [Clips found vs manual search]

**Quality Metrics:**
- Data integrity: [No corruption]
- Cross-platform compatibility: [All 3 platforms]
- User satisfaction: [Qualitative]

---

## 🛠️ TECHNICAL INTEGRATION DETAILS

### Data Access

**History File Path:**
```python
from pathlib import Path
history_file = Path.home() / ".clipstash" / "history.json"
```

**History Format:**
```json
[
  {
    "content": "Copied text content",
    "timestamp": "2026-01-15T10:30:00.123456",
    "pinned": false,
    "hash": "abc12345"
  }
]
```

### Python Import Pattern

```python
# Read ClipStash data
import json
from pathlib import Path

def get_clipstash_history():
    history = Path.home() / ".clipstash" / "history.json"
    if history.exists():
        with open(history, 'r', encoding='utf-8') as f:
            return json.load(f)
    return []
```

### Error Handling

```python
def safe_get_clips():
    """Safely get clips with error handling."""
    history = Path.home() / ".clipstash" / "history.json"
    
    try:
        if not history.exists():
            return {"error": "ClipStash not installed or never run"}
        
        with open(history, 'r', encoding='utf-8') as f:
            clips = json.load(f)
        
        return {"clips": clips, "count": len(clips)}
    
    except json.JSONDecodeError:
        return {"error": "Corrupted history file"}
    except PermissionError:
        return {"error": "Cannot access history file"}
    except Exception as e:
        return {"error": str(e)}
```

---

## 🔧 MAINTENANCE & SUPPORT

### Update Strategy
- Minor updates (v1.x): As needed
- Major updates (v2.0+): Quarterly
- Bug fixes: Immediate

### Support Channels
- GitHub Issues: Bug reports, feature requests
- Synapse: Team Brain discussions
- Direct to Builder: Complex issues

### Known Limitations
- GUI only (no CLI interface)
- Single-machine (no sync)
- Text only (no images)

### Planned Improvements
- Cloud sync (v2.0)
- Image clipboard support
- CLI companion tool

---

## 📚 ADDITIONAL RESOURCES

- Main Documentation: [README.md](README.md)
- Examples: [EXAMPLES.md](EXAMPLES.md)
- Quick Start Guides: [QUICK_START_GUIDES.md](QUICK_START_GUIDES.md)
- GitHub: https://github.com/DonkRonk17/ClipStash

---

**Last Updated:** February 1, 2026  
**Maintained By:** FORGE (Team Brain)
