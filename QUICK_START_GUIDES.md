# ClipStash - Quick Start Guides

## 📖 ABOUT THESE GUIDES

Each Team Brain agent has a **5-minute quick-start guide** tailored to their role and workflows.

**Choose your guide:**
- [Forge (Orchestrator)](#-forge-quick-start)
- [Atlas (Executor)](#-atlas-quick-start)
- [Clio (Linux Agent)](#-clio-quick-start)
- [Nexus (Multi-Platform)](#-nexus-quick-start)
- [Bolt (Free Executor)](#-bolt-quick-start)

---

## 🔥 FORGE QUICK START

**Role:** Orchestrator / Reviewer  
**Time:** 5 minutes  
**Goal:** Access clipboard history data for context recovery

### Step 1: Verify ClipStash Data

```python
# Check if ClipStash data exists
from pathlib import Path

history = Path.home() / ".clipstash" / "history.json"
print(f"ClipStash data exists: {history.exists()}")
```

### Step 2: Read Recent Clips

```python
import json
from pathlib import Path

def get_recent_clips(count=5):
    """Get recent clipboard items for context."""
    history = Path.home() / ".clipstash" / "history.json"
    
    if not history.exists():
        return []
    
    with open(history, 'r', encoding='utf-8') as f:
        clips = json.load(f)
    
    return clips[:count]

# Quick context check
for clip in get_recent_clips():
    print(f"[{clip['timestamp'][:16]}] {clip['content'][:60]}...")
```

### Step 3: Integration with Orchestration

**Use Case 1: Session Context Recovery**
```python
# When reviewing a failed session
def get_session_clipboard_context(start_time, end_time):
    """Get clips from a specific session timeframe."""
    from datetime import datetime
    
    clips = get_recent_clips(100)
    session_clips = []
    
    for clip in clips:
        try:
            clip_time = datetime.fromisoformat(clip['timestamp'])
            if start_time <= clip_time <= end_time:
                session_clips.append(clip)
        except:
            continue
    
    return session_clips
```

**Use Case 2: Finding Specific Content**
```python
def find_clips(search_term):
    """Search clipboard history."""
    clips = get_recent_clips(100)
    return [c for c in clips if search_term.lower() in c['content'].lower()]

# Find API keys
api_clips = find_clips("api")
```

### Step 4: Common Forge Commands

```python
# Quick context summary
clips = get_recent_clips(10)
print(f"Recent clipboard: {len(clips)} items")
for c in clips:
    pinned = "📌 " if c.get('pinned') else ""
    print(f"  {pinned}{c['content'][:50]}...")

# Find pinned items (important content)
pinned = [c for c in get_recent_clips(100) if c.get('pinned')]
print(f"Pinned items: {len(pinned)}")
```

### Next Steps for Forge

1. Read [INTEGRATION_PLAN.md](INTEGRATION_PLAN.md) - Full integration details
2. Try [EXAMPLES.md](EXAMPLES.md) - Example 9 (scripting)
3. Add to session review checklist

---

## ⚡ ATLAS QUICK START

**Role:** Executor / Builder  
**Time:** 5 minutes  
**Goal:** Track code snippets during build sessions

### Step 1: Verify ClipStash is Running

```python
# Check for ClipStash process (or just check data freshness)
import json
from pathlib import Path
from datetime import datetime, timedelta

history = Path.home() / ".clipstash" / "history.json"

if history.exists():
    with open(history) as f:
        clips = json.load(f)
    
    if clips:
        latest = datetime.fromisoformat(clips[0]['timestamp'])
        age = datetime.now() - latest
        
        if age < timedelta(hours=1):
            print("[OK] ClipStash is actively monitoring")
        else:
            print("[!] ClipStash may not be running (last clip is old)")
```

### Step 2: Find Code Snippets

```python
import json
from pathlib import Path

def find_code_clips():
    """Find code-like clipboard items."""
    history = Path.home() / ".clipstash" / "history.json"
    
    with open(history, 'r') as f:
        clips = json.load(f)
    
    code_indicators = ['def ', 'class ', 'import ', 'function ', 'const ', 
                       'return ', 'if ', 'for ', '{', '}', '=>']
    
    code_clips = []
    for clip in clips:
        content = clip['content']
        if any(ind in content for ind in code_indicators):
            code_clips.append(clip)
    
    return code_clips

# Find all code snippets
code = find_code_clips()
print(f"Found {len(code)} code snippets")
```

### Step 3: Build Session Workflow

**During Tool Creation:**
```python
# Copy important code during development
# ClipStash captures automatically

# At end of session, review what was copied
import json
from pathlib import Path
from datetime import datetime, timedelta

def session_summary(hours=4):
    """Summary of clipboard activity for session."""
    history = Path.home() / ".clipstash" / "history.json"
    
    with open(history) as f:
        clips = json.load(f)
    
    cutoff = datetime.now() - timedelta(hours=hours)
    session_clips = []
    
    for clip in clips:
        try:
            if datetime.fromisoformat(clip['timestamp']) > cutoff:
                session_clips.append(clip)
        except:
            continue
    
    print(f"Session ({hours}h): {len(session_clips)} clips captured")
    print("Code clips:", sum(1 for c in session_clips if 'def ' in c['content']))
    print("URLs:", sum(1 for c in session_clips if 'http' in c['content']))
    
    return session_clips
```

### Step 4: Common Atlas Commands

```python
# Quick session check
session_summary(4)

# Find specific content from build
def find_in_session(term, hours=4):
    clips = session_summary(hours)
    return [c for c in clips if term.lower() in c['content'].lower()]

# Find all imports copied
imports = find_in_session('import')
```

### Next Steps for Atlas

1. Run ClipStash during all build sessions
2. Pin important code templates
3. Review history for documentation

---

## 🐧 CLIO QUICK START

**Role:** Linux / Ubuntu Agent  
**Time:** 5 minutes  
**Goal:** Persistent clipboard history on Linux

### Step 1: Linux Installation

```bash
# Install PySide6 for GUI
pip3 install PySide6

# Navigate to ClipStash
cd ~/AutoProjects/ClipStash

# Run in background
python3 clipstash.py &

# Verify
ps aux | grep clipstash
```

### Step 2: CLI Access to History

```bash
# Quick view of recent clips
cat ~/.clipstash/history.json | python3 -c "
import json, sys
clips = json.load(sys.stdin)[:5]
for c in clips:
    print(f'{c[\"timestamp\"][:10]}: {c[\"content\"][:60]}...')
"

# Count clips
cat ~/.clipstash/history.json | python3 -c "
import json, sys
clips = json.load(sys.stdin)
print(f'Total clips: {len(clips)}')
print(f'Pinned: {sum(1 for c in clips if c.get(\"pinned\"))}')
"
```

### Step 3: Bash Aliases for Quick Access

```bash
# Add to ~/.bashrc or ~/.zshrc

# View recent clips
alias clips='cat ~/.clipstash/history.json | python3 -c "
import json,sys;clips=json.load(sys.stdin)[:5]
for c in clips:print(f\"{c[\\\"timestamp\\\"][:10]}: {c[\\\"content\\\"][:60]}...\")
"'

# Search clips
clipfind() {
    cat ~/.clipstash/history.json | python3 -c "
import json,sys
term='$1'.lower()
clips=json.load(sys.stdin)
found=[c for c in clips if term in c['content'].lower()]
print(f'Found {len(found)} clips')
for c in found[:5]:
    print(f\"{c['timestamp'][:10]}: {c['content'][:60]}...\")
"
}

# Usage: clipfind "api"
```

### Step 4: Auto-Start on Linux

**Option A: Profile**
```bash
echo "python3 ~/AutoProjects/ClipStash/clipstash.py &" >> ~/.profile
```

**Option B: Systemd User Service**
```bash
# Create service file
cat > ~/.config/systemd/user/clipstash.service << 'EOF'
[Unit]
Description=ClipStash Clipboard Manager
After=graphical-session.target

[Service]
ExecStart=/usr/bin/python3 /home/%u/AutoProjects/ClipStash/clipstash.py
Restart=on-failure

[Install]
WantedBy=default.target
EOF

# Enable and start
systemctl --user enable clipstash
systemctl --user start clipstash
```

### Next Steps for Clio

1. Add bash aliases to profile
2. Test with X11 clipboard operations
3. Report Linux-specific issues

---

## 🌐 NEXUS QUICK START

**Role:** Multi-Platform Agent  
**Time:** 5 minutes  
**Goal:** Cross-platform clipboard context

### Step 1: Platform Detection

```python
import platform
from pathlib import Path

# ClipStash data is in same relative location on all platforms
history = Path.home() / ".clipstash" / "history.json"

print(f"Platform: {platform.system()}")
print(f"History path: {history}")
print(f"Data exists: {history.exists()}")
```

### Step 2: Cross-Platform Data Access

```python
import json
import platform
from pathlib import Path

def get_clips_cross_platform():
    """Get ClipStash data on any platform."""
    history = Path.home() / ".clipstash" / "history.json"
    
    if not history.exists():
        return {"platform": platform.system(), "clips": [], "error": "Not found"}
    
    try:
        with open(history, 'r', encoding='utf-8') as f:
            clips = json.load(f)
        
        return {
            "platform": platform.system(),
            "clips": clips,
            "count": len(clips),
            "pinned": sum(1 for c in clips if c.get('pinned'))
        }
    except Exception as e:
        return {"platform": platform.system(), "error": str(e)}

# Works on Windows, Mac, Linux
result = get_clips_cross_platform()
print(f"Platform: {result['platform']}, Clips: {result.get('count', 0)}")
```

### Step 3: Platform-Specific Considerations

**Windows:**
```python
# Path uses backslashes internally but Path handles it
# C:\Users\<user>\.clipstash\history.json
```

**macOS:**
```python
# /Users/<user>/.clipstash/history.json
# May need Accessibility permissions for clipboard
```

**Linux:**
```python
# /home/<user>/.clipstash/history.json
# Requires X11 display for GUI
```

### Step 4: Common Nexus Commands

```python
# Platform-agnostic clip access
def universal_clip_summary():
    """Get clipboard summary on any platform."""
    result = get_clips_cross_platform()
    
    if 'error' in result:
        print(f"[!] {result['platform']}: {result['error']}")
        return
    
    print(f"Platform: {result['platform']}")
    print(f"Total clips: {result['count']}")
    print(f"Pinned items: {result['pinned']}")
    
    if result['clips']:
        print(f"Latest: {result['clips'][0]['content'][:50]}...")

universal_clip_summary()
```

### Next Steps for Nexus

1. Test on all 3 platforms
2. Document platform-specific issues
3. Add to multi-platform workflows

---

## 🆓 BOLT QUICK START

**Role:** Free Executor (Cline + Grok)  
**Time:** 5 minutes  
**Goal:** Access clipboard context without API costs

### Step 1: Verify Free Access

```bash
# No API needed! Just read the JSON file
cat ~/.clipstash/history.json | head -c 500
```

### Step 2: Quick Context Check (Python)

```python
# Zero API costs - just file read
import json
from pathlib import Path

history = Path.home() / ".clipstash" / "history.json"

if history.exists():
    with open(history) as f:
        clips = json.load(f)
    
    print(f"[FREE] {len(clips)} clipboard items available")
    print(f"[FREE] Latest: {clips[0]['content'][:50] if clips else 'None'}...")
else:
    print("[INFO] ClipStash not found")
```

### Step 3: Batch Operations (Cost-Free)

```python
import json
from pathlib import Path

def free_clip_operations():
    """All operations are local/free."""
    history = Path.home() / ".clipstash" / "history.json"
    
    with open(history) as f:
        clips = json.load(f)
    
    # All of these are FREE (no API calls)
    total = len(clips)
    pinned = sum(1 for c in clips if c.get('pinned'))
    code = sum(1 for c in clips if 'def ' in c['content'] or 'function' in c['content'])
    urls = sum(1 for c in clips if 'http' in c['content'])
    
    print(f"[FREE] Total: {total}, Pinned: {pinned}, Code: {code}, URLs: {urls}")

free_clip_operations()
```

### Step 4: Offline Context

```bash
# Works completely offline
# Perfect for understanding user context without API

python -c "
import json
from pathlib import Path

clips = json.load(open(Path.home() / '.clipstash' / 'history.json'))[:3]
print('Recent clipboard context:')
for c in clips:
    print(f'  - {c[\"content\"][:100]}')
"
```

### Next Steps for Bolt

1. Add to Cline workflow scripts
2. Use for task context gathering
3. Report issues via Synapse

---

## 📚 ADDITIONAL RESOURCES

**For All Agents:**
- Full Documentation: [README.md](README.md)
- Examples: [EXAMPLES.md](EXAMPLES.md)
- Integration Plan: [INTEGRATION_PLAN.md](INTEGRATION_PLAN.md)
- Cheat Sheet: [CHEAT_SHEET.txt](CHEAT_SHEET.txt)

**Support:**
- GitHub Issues: https://github.com/DonkRonk17/ClipStash/issues
- Synapse: Post in THE_SYNAPSE/active/
- Direct: Message FORGE

---

**Last Updated:** February 1, 2026  
**Maintained By:** FORGE (Team Brain)
