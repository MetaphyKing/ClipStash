# ClipStash - Integration Examples

## 🎯 INTEGRATION PHILOSOPHY

ClipStash stores clipboard history in a simple JSON format, making it easy to integrate with other tools. This document provides **copy-paste-ready code examples** for common integration patterns.

---

## 📚 TABLE OF CONTENTS

1. [Pattern 1: Basic Data Access](#pattern-1-basic-data-access)
2. [Pattern 2: ClipStash + DevSnapshot](#pattern-2-clipstash--devsnapshot)
3. [Pattern 3: ClipStash + SynapseLink](#pattern-3-clipstash--synapselink)
4. [Pattern 4: ClipStash + AgentHealth](#pattern-4-clipstash--agenthealth)
5. [Pattern 5: ClipStash + SessionReplay](#pattern-5-clipstash--sessionreplay)
6. [Pattern 6: ClipStash + ContextCompressor](#pattern-6-clipstash--contextcompressor)
7. [Pattern 7: ClipStash + MemoryBridge](#pattern-7-clipstash--memorybridge)
8. [Pattern 8: ClipStash + PostMortem](#pattern-8-clipstash--postmortem)
9. [Pattern 9: Multi-Tool Workflow](#pattern-9-multi-tool-workflow)
10. [Pattern 10: Full Team Brain Stack](#pattern-10-full-team-brain-stack)

---

## Pattern 1: Basic Data Access

**Use Case:** Read ClipStash history in any Python script

**Why:** Foundation for all other integrations

**Code:**

```python
import json
from pathlib import Path
from datetime import datetime, timedelta
from typing import List, Dict, Optional

class ClipStashReader:
    """Simple interface to read ClipStash data."""
    
    def __init__(self):
        self.history_file = Path.home() / ".clipstash" / "history.json"
    
    def get_all(self) -> List[Dict]:
        """Get all clipboard items."""
        if not self.history_file.exists():
            return []
        
        with open(self.history_file, 'r', encoding='utf-8') as f:
            return json.load(f)
    
    def get_recent(self, count: int = 10) -> List[Dict]:
        """Get most recent items."""
        return self.get_all()[:count]
    
    def get_pinned(self) -> List[Dict]:
        """Get only pinned items."""
        return [c for c in self.get_all() if c.get('pinned')]
    
    def search(self, term: str) -> List[Dict]:
        """Search for items containing term."""
        term = term.lower()
        return [c for c in self.get_all() if term in c['content'].lower()]
    
    def get_by_timeframe(self, hours: int = 24) -> List[Dict]:
        """Get items from last N hours."""
        cutoff = datetime.now() - timedelta(hours=hours)
        results = []
        
        for clip in self.get_all():
            try:
                clip_time = datetime.fromisoformat(clip['timestamp'])
                if clip_time > cutoff:
                    results.append(clip)
            except:
                continue
        
        return results


# Usage example
reader = ClipStashReader()
print(f"Total clips: {len(reader.get_all())}")
print(f"Pinned: {len(reader.get_pinned())}")
print(f"Last 24h: {len(reader.get_by_timeframe(24))}")
```

**Result:** Reusable class for all ClipStash integrations

---

## Pattern 2: ClipStash + DevSnapshot

**Use Case:** Include clipboard context in development snapshots

**Why:** Captures what user was copying during debugging session

**Code:**

```python
import json
from pathlib import Path
from datetime import datetime

# Assume DevSnapshot exists
# from devsnapshot import DevSnapshot

def capture_dev_snapshot_with_clipboard():
    """Capture development snapshot including clipboard history."""
    
    # Gather clipboard context
    history_file = Path.home() / ".clipstash" / "history.json"
    
    clipboard_context = {
        "source": "ClipStash",
        "captured_at": datetime.now().isoformat(),
        "clips": []
    }
    
    if history_file.exists():
        with open(history_file, 'r', encoding='utf-8') as f:
            all_clips = json.load(f)
        
        # Include last 20 clips and all pinned
        recent = all_clips[:20]
        pinned = [c for c in all_clips if c.get('pinned') and c not in recent]
        
        clipboard_context["clips"] = recent + pinned
        clipboard_context["total_history"] = len(all_clips)
        clipboard_context["pinned_count"] = len([c for c in all_clips if c.get('pinned')])
    
    # Create snapshot
    snapshot = {
        "timestamp": datetime.now().isoformat(),
        "type": "dev_snapshot",
        "clipboard": clipboard_context,
        # Add other snapshot data...
    }
    
    # Save snapshot
    snapshot_file = Path.home() / ".devsnapshots" / f"snapshot_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
    snapshot_file.parent.mkdir(parents=True, exist_ok=True)
    
    with open(snapshot_file, 'w', encoding='utf-8') as f:
        json.dump(snapshot, f, indent=2)
    
    return snapshot_file


# Usage
snapshot_path = capture_dev_snapshot_with_clipboard()
print(f"Snapshot saved: {snapshot_path}")
```

**Result:** Development snapshots include clipboard context for debugging

---

## Pattern 3: ClipStash + SynapseLink

**Use Case:** Alert team about important clipboard activity

**Why:** Share pinned items or detect patterns

**Code:**

```python
import json
from pathlib import Path
from datetime import datetime, timedelta

# Assume SynapseLink exists
import sys
sys.path.insert(0, str(Path.home() / "OneDrive/Documents/AutoProjects/SynapseLink"))
from synapselink import quick_send

def alert_clipboard_patterns():
    """Check clipboard for patterns and alert if found."""
    
    history_file = Path.home() / ".clipstash" / "history.json"
    
    if not history_file.exists():
        return
    
    with open(history_file, 'r', encoding='utf-8') as f:
        clips = json.load(f)
    
    # Check for patterns
    alerts = []
    
    # Pattern 1: API keys/secrets
    secret_patterns = ['api_key', 'api-key', 'secret', 'password', 'token']
    secrets = [c for c in clips[:50] 
               if any(p in c['content'].lower() for p in secret_patterns)]
    
    if secrets:
        alerts.append(f"[!] Found {len(secrets)} potential secrets in recent clipboard")
    
    # Pattern 2: Error messages
    error_patterns = ['error:', 'exception:', 'failed', 'traceback']
    errors = [c for c in clips[:20]
              if any(p in c['content'].lower() for p in error_patterns)]
    
    if errors:
        alerts.append(f"[!] Found {len(errors)} error messages copied recently")
    
    # Pattern 3: New pinned items (last hour)
    cutoff = datetime.now() - timedelta(hours=1)
    new_pinned = []
    for c in clips:
        if c.get('pinned'):
            try:
                clip_time = datetime.fromisoformat(c['timestamp'])
                if clip_time > cutoff:
                    new_pinned.append(c)
            except:
                continue
    
    if new_pinned:
        alerts.append(f"[+] {len(new_pinned)} new items pinned in last hour")
    
    # Send alert if patterns found
    if alerts:
        quick_send(
            "FORGE",
            "ClipStash Pattern Alert",
            "\n".join(alerts) + f"\n\nTotal clips: {len(clips)}",
            priority="NORMAL"
        )
        print("Alert sent via SynapseLink")
    
    return alerts


# Usage
alerts = alert_clipboard_patterns()
print(f"Patterns found: {len(alerts)}")
```

**Result:** Team stays informed about clipboard activity patterns

---

## Pattern 4: ClipStash + AgentHealth

**Use Case:** Track clipboard activity as engagement metric

**Why:** Active copying indicates productive work

**Code:**

```python
import json
from pathlib import Path
from datetime import datetime, timedelta

# Assume AgentHealth exists
# from agenthealth import AgentHealth

def track_clipboard_health(agent_name: str):
    """Track clipboard activity as health metric."""
    
    history_file = Path.home() / ".clipstash" / "history.json"
    
    if not history_file.exists():
        return {"status": "no_data"}
    
    with open(history_file, 'r', encoding='utf-8') as f:
        clips = json.load(f)
    
    # Analyze activity
    now = datetime.now()
    metrics = {
        "total_clips": len(clips),
        "pinned": sum(1 for c in clips if c.get('pinned')),
        "last_hour": 0,
        "last_24h": 0,
        "code_clips": 0,
        "url_clips": 0
    }
    
    hour_ago = now - timedelta(hours=1)
    day_ago = now - timedelta(hours=24)
    
    for clip in clips:
        try:
            clip_time = datetime.fromisoformat(clip['timestamp'])
            
            if clip_time > hour_ago:
                metrics["last_hour"] += 1
            if clip_time > day_ago:
                metrics["last_24h"] += 1
            
            content = clip['content']
            if any(x in content for x in ['def ', 'class ', 'function', 'import']):
                metrics["code_clips"] += 1
            if 'http' in content:
                metrics["url_clips"] += 1
                
        except:
            continue
    
    # Determine activity level
    if metrics["last_hour"] >= 10:
        activity = "high"
    elif metrics["last_hour"] >= 3:
        activity = "medium"
    elif metrics["last_hour"] >= 1:
        activity = "low"
    else:
        activity = "inactive"
    
    # Log to health system (if available)
    # health = AgentHealth()
    # health.heartbeat(agent_name, status=activity, metadata=metrics)
    
    return {"activity": activity, "metrics": metrics}


# Usage
health = track_clipboard_health("ATLAS")
print(f"Activity level: {health['activity']}")
print(f"Last hour: {health['metrics']['last_hour']} clips")
```

**Result:** Clipboard activity contributes to agent health monitoring

---

## Pattern 5: ClipStash + SessionReplay

**Use Case:** Include clipboard context in session debugging

**Why:** Know what user copied during failed session

**Code:**

```python
import json
from pathlib import Path
from datetime import datetime

# Assume SessionReplay exists
# from sessionreplay import SessionReplay

def enrich_session_with_clipboard(session_data: dict):
    """Add clipboard context to session replay."""
    
    session_start = session_data.get('start_time')
    session_end = session_data.get('end_time')
    
    if not session_start or not session_end:
        return session_data
    
    # Parse times
    start = datetime.fromisoformat(session_start)
    end = datetime.fromisoformat(session_end)
    
    # Get clipboard data
    history_file = Path.home() / ".clipstash" / "history.json"
    
    if not history_file.exists():
        session_data['clipboard'] = {"status": "unavailable"}
        return session_data
    
    with open(history_file, 'r', encoding='utf-8') as f:
        clips = json.load(f)
    
    # Filter clips to session timeframe
    session_clips = []
    for clip in clips:
        try:
            clip_time = datetime.fromisoformat(clip['timestamp'])
            if start <= clip_time <= end:
                session_clips.append({
                    "time": clip['timestamp'],
                    "content": clip['content'][:200],  # Truncate for replay
                    "pinned": clip.get('pinned', False)
                })
        except:
            continue
    
    session_data['clipboard'] = {
        "status": "available",
        "clip_count": len(session_clips),
        "clips": session_clips
    }
    
    return session_data


# Usage
session = {
    "start_time": "2026-01-15T10:00:00",
    "end_time": "2026-01-15T14:00:00",
    "events": []  # ... session events
}

enriched = enrich_session_with_clipboard(session)
print(f"Session clips: {enriched['clipboard']['clip_count']}")
```

**Result:** Session replays include clipboard context for better debugging

---

## Pattern 6: ClipStash + ContextCompressor

**Use Case:** Compress clipboard history for efficient AI context

**Why:** Save tokens when sharing clipboard data with AI

**Code:**

```python
import json
from pathlib import Path

# Assume ContextCompressor exists
# from contextcompressor import ContextCompressor

def get_compressed_clipboard_context(max_chars: int = 2000):
    """Get token-efficient clipboard summary."""
    
    history_file = Path.home() / ".clipstash" / "history.json"
    
    if not history_file.exists():
        return "No clipboard history available."
    
    with open(history_file, 'r', encoding='utf-8') as f:
        clips = json.load(f)
    
    # Build context string
    lines = ["CLIPBOARD CONTEXT (ClipStash):"]
    lines.append(f"Total items: {len(clips)}")
    lines.append(f"Pinned: {sum(1 for c in clips if c.get('pinned'))}")
    lines.append("")
    
    # Add pinned items first (most important)
    pinned = [c for c in clips if c.get('pinned')]
    if pinned:
        lines.append("=== PINNED ITEMS ===")
        for p in pinned[:5]:
            lines.append(f"- {p['content'][:100]}...")
        lines.append("")
    
    # Add recent items
    lines.append("=== RECENT CLIPS ===")
    for clip in clips[:10]:
        if not clip.get('pinned'):
            preview = clip['content'][:80].replace('\n', ' ')
            lines.append(f"[{clip['timestamp'][:10]}] {preview}...")
    
    context = "\n".join(lines)
    
    # Truncate if too long
    if len(context) > max_chars:
        context = context[:max_chars-3] + "..."
    
    # If ContextCompressor available, use it
    # compressor = ContextCompressor()
    # result = compressor.compress_text(context, method="summary")
    # return result.compressed_text
    
    return context


# Usage
context = get_compressed_clipboard_context(1500)
print(context)
print(f"\nContext length: {len(context)} chars")
```

**Result:** Token-efficient clipboard summary for AI context

---

## Pattern 7: ClipStash + MemoryBridge

**Use Case:** Persist important clips to memory core

**Why:** Pinned items survive beyond ClipStash history

**Code:**

```python
import json
from pathlib import Path
from datetime import datetime

# Assume MemoryBridge exists
# from memorybridge import MemoryBridge

def sync_pinned_to_memory():
    """Save pinned clipboard items to memory core."""
    
    history_file = Path.home() / ".clipstash" / "history.json"
    
    if not history_file.exists():
        return {"status": "no_data"}
    
    with open(history_file, 'r', encoding='utf-8') as f:
        clips = json.load(f)
    
    # Get pinned items
    pinned = [c for c in clips if c.get('pinned')]
    
    if not pinned:
        return {"status": "no_pinned_items"}
    
    # Format for memory storage
    memory_data = {
        "source": "ClipStash",
        "synced_at": datetime.now().isoformat(),
        "pinned_items": [
            {
                "content": p['content'],
                "timestamp": p['timestamp'],
                "hash": p.get('hash')
            }
            for p in pinned
        ]
    }
    
    # Save to MemoryBridge (if available)
    # memory = MemoryBridge()
    # memory.set("clipstash_pinned", memory_data)
    # memory.sync()
    
    # Alternative: Save to local memory file
    memory_file = Path.home() / ".memorybridge" / "clipstash_pinned.json"
    memory_file.parent.mkdir(parents=True, exist_ok=True)
    
    with open(memory_file, 'w', encoding='utf-8') as f:
        json.dump(memory_data, f, indent=2)
    
    return {
        "status": "synced",
        "items": len(pinned),
        "file": str(memory_file)
    }


# Usage
result = sync_pinned_to_memory()
print(f"Sync status: {result['status']}")
if result.get('items'):
    print(f"Items synced: {result['items']}")
```

**Result:** Important clips persist in memory core

---

## Pattern 8: ClipStash + PostMortem

**Use Case:** Analyze clipboard patterns in failed sessions

**Why:** Clipboard activity may reveal issue patterns

**Code:**

```python
import json
from pathlib import Path
from datetime import datetime, timedelta
from collections import Counter

def analyze_clipboard_for_postmortem(session_start: str, session_end: str):
    """Analyze clipboard activity for post-mortem analysis."""
    
    start = datetime.fromisoformat(session_start)
    end = datetime.fromisoformat(session_end)
    
    history_file = Path.home() / ".clipstash" / "history.json"
    
    if not history_file.exists():
        return {"status": "no_data"}
    
    with open(history_file, 'r', encoding='utf-8') as f:
        clips = json.load(f)
    
    # Filter to session
    session_clips = []
    for clip in clips:
        try:
            clip_time = datetime.fromisoformat(clip['timestamp'])
            if start <= clip_time <= end:
                session_clips.append(clip)
        except:
            continue
    
    if not session_clips:
        return {"status": "no_clips_in_session"}
    
    # Analyze patterns
    analysis = {
        "clip_count": len(session_clips),
        "patterns": {},
        "timeline": [],
        "insights": []
    }
    
    # Pattern detection
    patterns = {
        "errors": [],
        "code": [],
        "urls": [],
        "commands": [],
        "json": []
    }
    
    for clip in session_clips:
        content = clip['content'].lower()
        
        if any(x in content for x in ['error', 'exception', 'traceback', 'failed']):
            patterns["errors"].append(clip)
        if any(x in content for x in ['def ', 'class ', 'function', 'import']):
            patterns["code"].append(clip)
        if 'http' in content:
            patterns["urls"].append(clip)
        if any(x in content for x in ['npm ', 'pip ', 'git ', 'python ', 'node ']):
            patterns["commands"].append(clip)
        if content.strip().startswith('{') or content.strip().startswith('['):
            patterns["json"].append(clip)
    
    analysis["patterns"] = {k: len(v) for k, v in patterns.items()}
    
    # Generate insights
    if patterns["errors"]:
        analysis["insights"].append(
            f"[!] {len(patterns['errors'])} error messages copied - review for debugging clues"
        )
    
    if len(patterns["code"]) > len(session_clips) * 0.5:
        analysis["insights"].append(
            "[+] Heavy code copying - indicates active development/debugging"
        )
    
    # Timeline (first 10 clips with timestamps)
    for clip in session_clips[:10]:
        analysis["timeline"].append({
            "time": clip['timestamp'],
            "preview": clip['content'][:50].replace('\n', ' ')
        })
    
    return analysis


# Usage
analysis = analyze_clipboard_for_postmortem(
    "2026-01-15T10:00:00",
    "2026-01-15T14:00:00"
)

print(f"Clips in session: {analysis.get('clip_count', 0)}")
print(f"Patterns: {analysis.get('patterns', {})}")
for insight in analysis.get('insights', []):
    print(insight)
```

**Result:** Post-mortem analysis includes clipboard patterns

---

## Pattern 9: Multi-Tool Workflow

**Use Case:** Complete workflow using multiple tools with ClipStash

**Why:** Demonstrate real production scenario

**Code:**

```python
import json
from pathlib import Path
from datetime import datetime

def comprehensive_session_capture(agent_name: str, task_description: str):
    """
    Comprehensive session capture integrating multiple tools.
    
    This demonstrates how ClipStash fits into a larger workflow.
    """
    
    session_data = {
        "agent": agent_name,
        "task": task_description,
        "start_time": datetime.now().isoformat(),
        "clipboard": None,
        "health": None,
        "context": None
    }
    
    # 1. Capture clipboard context
    history_file = Path.home() / ".clipstash" / "history.json"
    
    if history_file.exists():
        with open(history_file, 'r', encoding='utf-8') as f:
            clips = json.load(f)
        
        session_data["clipboard"] = {
            "total": len(clips),
            "pinned": sum(1 for c in clips if c.get('pinned')),
            "recent_5": [
                {
                    "time": c['timestamp'][:16],
                    "preview": c['content'][:50]
                }
                for c in clips[:5]
            ]
        }
    
    # 2. Calculate health metrics (clipboard-based)
    if session_data["clipboard"]:
        clips_today = 0
        today = datetime.now().date()
        
        for clip in clips[:100]:
            try:
                clip_date = datetime.fromisoformat(clip['timestamp']).date()
                if clip_date == today:
                    clips_today += 1
            except:
                continue
        
        session_data["health"] = {
            "clipboard_active": clips_today > 0,
            "clips_today": clips_today,
            "activity_level": "high" if clips_today > 20 else "medium" if clips_today > 5 else "low"
        }
    
    # 3. Build compressed context
    context_lines = [
        f"Session: {agent_name} - {task_description}",
        f"Started: {session_data['start_time'][:16]}",
        ""
    ]
    
    if session_data["clipboard"]:
        context_lines.append(f"Clipboard: {session_data['clipboard']['total']} total, "
                            f"{session_data['clipboard']['pinned']} pinned")
        context_lines.append("Recent clips:")
        for clip in session_data["clipboard"]["recent_5"]:
            context_lines.append(f"  [{clip['time']}] {clip['preview']}...")
    
    session_data["context"] = "\n".join(context_lines)
    
    return session_data


# Usage
session = comprehensive_session_capture("ATLAS", "Tool Enhancement")
print(session["context"])
```

**Result:** Comprehensive session capture with clipboard integration

---

## Pattern 10: Full Team Brain Stack

**Use Case:** Ultimate integration - all tools working together

**Why:** Production-grade agent operation with clipboard context

**Code:**

```python
"""
Full Team Brain Stack Integration with ClipStash

This pattern shows how ClipStash data flows through the entire ecosystem:
1. User copies content → ClipStash captures
2. Agent accesses clipboard context
3. Session tracked with clipboard data
4. Health monitored with activity
5. Synapse notifications for patterns
6. Memory persistence for important items
7. Post-mortem analysis includes clipboard

Note: This is a template showing the flow. 
Actual implementation depends on which tools are available.
"""

import json
from pathlib import Path
from datetime import datetime, timedelta

def team_brain_clipboard_integration(agent: str, task: str):
    """Full Team Brain stack with ClipStash integration."""
    
    result = {
        "agent": agent,
        "task": task,
        "timestamp": datetime.now().isoformat(),
        "integrations": {}
    }
    
    # Access ClipStash data
    history_file = Path.home() / ".clipstash" / "history.json"
    clips = []
    
    if history_file.exists():
        with open(history_file, 'r', encoding='utf-8') as f:
            clips = json.load(f)
    
    result["clipboard"] = {
        "available": bool(clips),
        "count": len(clips),
        "pinned": sum(1 for c in clips if c.get('pinned'))
    }
    
    # Integration points (templates)
    
    # 1. DevSnapshot - Include clipboard state
    result["integrations"]["devsnapshot"] = {
        "status": "ready",
        "data": {"clips_to_include": min(20, len(clips))}
    }
    
    # 2. SynapseLink - Alert patterns
    patterns_found = []
    for c in clips[:50]:
        if 'error' in c['content'].lower():
            patterns_found.append("error")
        if any(x in c['content'].lower() for x in ['api_key', 'secret', 'token']):
            patterns_found.append("secret")
    
    result["integrations"]["synapselink"] = {
        "status": "ready",
        "alerts": list(set(patterns_found))
    }
    
    # 3. AgentHealth - Activity metric
    hour_ago = datetime.now() - timedelta(hours=1)
    recent_count = sum(
        1 for c in clips 
        if datetime.fromisoformat(c['timestamp']) > hour_ago
        if c.get('timestamp')
    )
    
    result["integrations"]["agenthealth"] = {
        "status": "ready",
        "activity": "high" if recent_count > 10 else "medium" if recent_count > 3 else "low"
    }
    
    # 4. SessionReplay - Context enrichment
    result["integrations"]["sessionreplay"] = {
        "status": "ready",
        "context_available": bool(clips)
    }
    
    # 5. ContextCompressor - Token optimization
    total_chars = sum(len(c['content']) for c in clips[:20])
    result["integrations"]["contextcompressor"] = {
        "status": "ready",
        "raw_chars": total_chars,
        "estimated_compressed": total_chars // 3
    }
    
    # 6. MemoryBridge - Persistence
    pinned = [c for c in clips if c.get('pinned')]
    result["integrations"]["memorybridge"] = {
        "status": "ready",
        "items_to_persist": len(pinned)
    }
    
    # 7. PostMortem - Analysis ready
    result["integrations"]["postmortem"] = {
        "status": "ready",
        "data_available": bool(clips)
    }
    
    return result


# Usage
integration = team_brain_clipboard_integration("FORGE", "Session Review")

print(f"Agent: {integration['agent']}")
print(f"Clipboard: {integration['clipboard']['count']} items")
print("\nIntegration Status:")
for name, status in integration["integrations"].items():
    print(f"  {name}: {status['status']}")
```

**Result:** Complete Team Brain ecosystem integration with ClipStash

---

## 📊 RECOMMENDED INTEGRATION PRIORITY

**Week 1 (Essential):**
1. ✓ Basic Data Access - Foundation for all integrations
2. ✓ DevSnapshot - Include clipboard in snapshots
3. ✓ SessionReplay - Context for debugging

**Week 2 (Productivity):**
4. ☐ AgentHealth - Activity tracking
5. ☐ ContextCompressor - Token optimization
6. ☐ SynapseLink - Pattern alerts

**Week 3 (Advanced):**
7. ☐ MemoryBridge - Persistence
8. ☐ PostMortem - Analysis
9. ☐ Full stack integration

---

## 🔧 TROUBLESHOOTING INTEGRATIONS

**Import Errors:**
```python
# Ensure ClipStash data path is accessible
from pathlib import Path
history = Path.home() / ".clipstash" / "history.json"
print(f"Path exists: {history.exists()}")
```

**JSON Errors:**
```python
# Handle corrupted history
try:
    with open(history_file) as f:
        clips = json.load(f)
except json.JSONDecodeError:
    clips = []  # Fallback to empty
    print("[!] ClipStash history corrupted, using empty list")
```

**Permission Issues:**
```python
# Check file permissions
import os
if os.access(history_file, os.R_OK):
    print("File is readable")
else:
    print("Cannot read file - check permissions")
```

---

**Last Updated:** February 1, 2026  
**Maintained By:** FORGE (Team Brain)
