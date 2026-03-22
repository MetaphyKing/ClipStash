# ClipStash - Usage Examples

## Quick Navigation

1. [Example 1: First Launch](#example-1-first-launch)
2. [Example 2: Copying Items](#example-2-copying-items)
3. [Example 3: Searching History](#example-3-searching-history)
4. [Example 4: Pinning Important Items](#example-4-pinning-important-items)
5. [Example 5: Managing Large History](#example-5-managing-large-history)
6. [Example 6: Developer Workflow](#example-6-developer-workflow)
7. [Example 7: System Tray Operations](#example-7-system-tray-operations)
8. [Example 8: Data Backup](#example-8-data-backup)
9. [Example 9: Integration with Scripts](#example-9-integration-with-scripts)
10. [Example 10: Power User Workflow](#example-10-power-user-workflow)
11. [Example 11: Troubleshooting](#example-11-troubleshooting)
12. [Example 12: Cross-Platform Usage](#example-12-cross-platform-usage)

---

## Example 1: First Launch

**Scenario:** Running ClipStash for the first time

**Steps:**

```bash
# Navigate to ClipStash directory
cd AutoProjects/ClipStash

# Launch the application
python clipstash.py
```

**What You'll See:**

```
╔═══════════════════════════════════════════════════════════════════════════════╗
║                           🗂️ ClipStash v1.0.0                                 ║
║                    Universal Clipboard History Manager                         ║
╚═══════════════════════════════════════════════════════════════════════════════╝
```

- The main window opens with an empty history
- ClipStash immediately begins monitoring your clipboard
- A system tray icon appears for quick access

**What You Learned:**
- How to start ClipStash
- The application runs in the background automatically
- System tray provides quick access

---

## Example 2: Copying Items

**Scenario:** Copying multiple items and viewing history

**Steps:**

1. **Copy some text** (Ctrl+C in any application):
   - Copy "Hello World" from a text editor
   - Copy a URL from your browser
   - Copy some code from an IDE

2. **Watch ClipStash update:**
   - Each copied item appears at the top of the list
   - Status bar shows "Saved: [preview of content]"

3. **Retrieve a previous copy:**
   - Click on any item in the list
   - View full content in the Preview panel
   - Double-click to copy back to clipboard

**Expected Result:**

```
List shows:
┌────────────────────────────────────┐
│ Hello World                        │
│ Just now                           │
├────────────────────────────────────┤
│ https://github.com/DonkRonk17      │
│ 1m ago                             │
├────────────────────────────────────┤
│ def main(): print("Hello")         │
│ 2m ago                             │
└────────────────────────────────────┘
```

**What You Learned:**
- ClipStash automatically captures clipboard content
- History shows most recent items first
- Double-click restores items to clipboard

---

## Example 3: Searching History

**Scenario:** Finding a specific clip from days ago

**Steps:**

1. **Use the search box:**
   ```
   Type: "api key"
   ```

2. **Results filter instantly:**
   - Only clips containing "api key" are shown
   - Search is case-insensitive

3. **Narrow down further:**
   ```
   Type: "api key production"
   ```

4. **Clear search:**
   - Delete the search text
   - Full history reappears

**Expected Result:**

```
Search results for "api key":
┌────────────────────────────────────┐
│ API_KEY=sk-abc123...               │
│ Yesterday                          │
├────────────────────────────────────┤
│ export API_KEY="production-xyz"    │
│ 3d ago                             │
└────────────────────────────────────┘
```

**What You Learned:**
- Search is instant and filters as you type
- Search matches any part of the content
- Clear search to see all history

---

## Example 4: Pinning Important Items

**Scenario:** Keeping critical information always accessible

**Steps:**

1. **Find an important clip:**
   - Search for your API key or frequently used snippet

2. **Pin it:**
   - Click to select the item
   - Click "📌 Pin" button

3. **Notice the changes:**
   - Item shows 📌 prefix
   - Item appears in red/highlighted color
   - Pinned items stay when history is cleared

4. **Unpin when no longer needed:**
   - Select pinned item
   - Click "📌 Unpin"

**Expected Result:**

```
┌────────────────────────────────────┐
│ 📌 API_KEY=sk-abc123...            │ ← Pinned (red text)
│ Yesterday                          │
├────────────────────────────────────┤
│ Regular clip content...            │ ← Normal
│ Just now                           │
└────────────────────────────────────┘
```

**What You Learned:**
- Pinned items are never auto-deleted
- Visual indicator shows pinned status
- Toggle pin on/off easily

---

## Example 5: Managing Large History

**Scenario:** Handling hundreds of clips

**Steps:**

1. **Check current count:**
   - Look at top-right: "423 clips • 5 pinned"

2. **Clear unpinned history:**
   - Click "Clear History" button
   - Confirm in the dialog

3. **Result:**
   - All unpinned items removed
   - Pinned items remain: "5 clips • 5 pinned"

4. **Configure max history:**
   - Edit `clipstash.py`:
   ```python
   MAX_HISTORY = 1000  # Increase from 500
   ```

**Expected Result:**

```
Before: 423 clips • 5 pinned
After:  5 clips • 5 pinned

Status: "History cleared (pinned items kept)"
```

**What You Learned:**
- Clear History preserves pinned items
- Max history is configurable
- Status messages confirm actions

---

## Example 6: Developer Workflow

**Scenario:** Using ClipStash for coding tasks

**Steps:**

1. **Copy code snippets during development:**
   ```python
   # Copy this function
   def process_data(items):
       return [item.strip() for item in items if item]
   ```

2. **Copy error messages for debugging:**
   ```
   Error: ModuleNotFoundError: No module named 'requests'
   ```

3. **Copy API responses:**
   ```json
   {"status": "success", "data": {"id": 123}}
   ```

4. **Find and reuse later:**
   - Search "function" to find code
   - Search "error" for error messages
   - Search "status" for API responses

5. **Pin frequently used snippets:**
   - Pin your standard import blocks
   - Pin connection strings
   - Pin boilerplate code

**What You Learned:**
- ClipStash captures all text types
- Search helps organize by category
- Pin code you use frequently

---

## Example 7: System Tray Operations

**Scenario:** Running ClipStash minimized

**Steps:**

1. **Minimize to tray:**
   - Click the X (close) button
   - Window closes but ClipStash continues running

2. **See the notification:**
   ```
   "Running in background. Double-click tray icon to open."
   ```

3. **Restore the window:**
   - Double-click the tray icon
   - OR right-click tray → "Show ClipStash"

4. **Quit completely:**
   - Right-click tray icon
   - Click "Quit"

**Expected Behavior:**

```
Action: Click X button
Result: Window hides, app continues monitoring

Action: Double-click tray
Result: Window appears, history intact

Action: Right-click → Quit
Result: App closes completely
```

**What You Learned:**
- Close button minimizes, doesn't quit
- Tray icon provides quick restore
- Right-click menu for more options

---

## Example 8: Data Backup

**Scenario:** Backing up your clipboard history

**Steps:**

1. **Find the data directory:**
   - Windows: `C:\Users\<you>\.clipstash\`
   - Mac: `/Users/<you>/.clipstash/`
   - Linux: `/home/<you>/.clipstash/`

2. **Copy the history file:**
   ```bash
   # Windows (PowerShell)
   Copy-Item "$env:USERPROFILE\.clipstash\history.json" "$env:USERPROFILE\Desktop\clipstash_backup.json"
   
   # Mac/Linux
   cp ~/.clipstash/history.json ~/Desktop/clipstash_backup.json
   ```

3. **Restore from backup:**
   ```bash
   # Close ClipStash first!
   
   # Windows
   Copy-Item "$env:USERPROFILE\Desktop\clipstash_backup.json" "$env:USERPROFILE\.clipstash\history.json"
   
   # Mac/Linux
   cp ~/Desktop/clipstash_backup.json ~/.clipstash/history.json
   ```

4. **Restart ClipStash** to load restored history

**What You Learned:**
- History is stored in JSON format
- Easy to backup and restore
- Location is consistent across platforms

---

## Example 9: Integration with Scripts

**Scenario:** Using ClipStash data programmatically

**Steps:**

1. **Read history in Python:**
   ```python
   import json
   from pathlib import Path
   
   history_file = Path.home() / ".clipstash" / "history.json"
   
   with open(history_file, 'r', encoding='utf-8') as f:
       clips = json.load(f)
   
   # Find all pinned items
   pinned = [c for c in clips if c.get('pinned')]
   print(f"Found {len(pinned)} pinned items")
   
   # Search for URLs
   urls = [c for c in clips if 'http' in c['content']]
   print(f"Found {len(urls)} URLs")
   ```

2. **Export clips to text file:**
   ```python
   import json
   from pathlib import Path
   
   history_file = Path.home() / ".clipstash" / "history.json"
   
   with open(history_file, 'r', encoding='utf-8') as f:
       clips = json.load(f)
   
   with open('exported_clips.txt', 'w', encoding='utf-8') as out:
       for clip in clips:
           out.write(f"--- {clip['timestamp']} ---\n")
           out.write(clip['content'])
           out.write("\n\n")
   
   print(f"Exported {len(clips)} clips")
   ```

3. **Import clips from text:**
   ```python
   import json
   from datetime import datetime
   from pathlib import Path
   import hashlib
   
   def create_clip(content):
       return {
           "content": content,
           "timestamp": datetime.now().isoformat(),
           "pinned": False,
           "hash": hashlib.md5(content.encode()).hexdigest()[:8]
       }
   
   # Read new clips
   with open('new_clips.txt', 'r') as f:
       new_clips = [create_clip(line.strip()) for line in f if line.strip()]
   
   # Load existing
   history_file = Path.home() / ".clipstash" / "history.json"
   with open(history_file, 'r') as f:
       existing = json.load(f)
   
   # Merge (new clips at top)
   merged = new_clips + existing
   
   # Save
   with open(history_file, 'w') as f:
       json.dump(merged, f, indent=2)
   ```

**What You Learned:**
- History is standard JSON format
- Easy to read/write programmatically
- Can integrate with other tools

---

## Example 10: Power User Workflow

**Scenario:** Maximum productivity setup

**Steps:**

1. **Configure for heavy use:**
   ```python
   # In clipstash.py
   MAX_HISTORY = 1000      # Store more clips
   POLL_INTERVAL = 250     # Faster detection (250ms)
   ```

2. **Create startup script (Windows):**
   ```batch
   @echo off
   start pythonw clipstash.py
   ```
   Save as `start_clipstash.bat` and add to shell:startup

3. **Create startup script (Mac/Linux):**
   ```bash
   #!/bin/bash
   cd ~/AutoProjects/ClipStash
   python clipstash.py &
   ```
   Add to login items or crontab `@reboot`

4. **Set up pin categories:**
   - Pin API keys (search: "key")
   - Pin code templates
   - Pin frequently used commands
   - Pin important URLs

5. **Daily workflow:**
   - Morning: Search yesterday's clips for context
   - During work: Let ClipStash capture everything
   - End of day: Pin important items, clear rest

**What You Learned:**
- Customize for your needs
- Automate startup
- Develop consistent habits

---

## Example 11: Troubleshooting

**Scenario:** Common issues and solutions

### Issue 1: ClipStash not capturing clips

**Diagnosis:**
```bash
# Check if running
# Look for python/clipstash in task manager

# Verify clipboard access
python -c "from PySide6.QtWidgets import QApplication; app = QApplication([]); print(app.clipboard().text())"
```

**Solution:**
- Restart ClipStash
- Run as Administrator (Windows)
- Check for antivirus blocking

### Issue 2: History not persisting

**Diagnosis:**
```bash
# Check if file exists
# Windows
dir %USERPROFILE%\.clipstash\

# Mac/Linux
ls -la ~/.clipstash/
```

**Solution:**
- Ensure directory is writable
- Check disk space
- Verify JSON isn't corrupted:
  ```bash
  python -c "import json; json.load(open('~/.clipstash/history.json'))"
  ```

### Issue 3: UI not responsive

**Diagnosis:**
- Check CPU usage
- Verify PySide6 version

**Solution:**
- Increase POLL_INTERVAL to 1000
- Clear large history
- Update PySide6: `pip install --upgrade PySide6`

**What You Learned:**
- Common issues have simple solutions
- Data location helps debugging
- Configuration can fix performance

---

## Example 12: Cross-Platform Usage

**Scenario:** Using ClipStash on different operating systems

### Windows Setup

```powershell
# Install dependencies
pip install PySide6

# Run
python clipstash.py

# Data location
%USERPROFILE%\.clipstash\history.json
```

### macOS Setup

```bash
# Install dependencies
pip3 install PySide6

# Run
python3 clipstash.py

# Data location
~/.clipstash/history.json
```

### Linux Setup (Ubuntu/Debian)

```bash
# Install dependencies
sudo apt install python3-pip
pip3 install PySide6

# Run
python3 clipstash.py

# Data location
~/.clipstash/history.json
```

### Syncing Across Platforms

```bash
# Option 1: Manual copy
# Copy ~/.clipstash/history.json between machines

# Option 2: Symlink to cloud storage
# Windows
mklink /D %USERPROFILE%\.clipstash D:\Dropbox\clipstash

# Mac/Linux
ln -s ~/Dropbox/clipstash ~/.clipstash
```

**What You Learned:**
- Same commands work on all platforms
- Data is portable
- Cloud sync is possible with symlinks

---

## Summary

ClipStash helps you:
- **Capture** - Automatically save everything you copy
- **Search** - Find any clip instantly
- **Pin** - Keep important items forever
- **Integrate** - Works with your existing workflow

**Tips for Success:**
1. Let it run at startup
2. Pin important items immediately
3. Use search to find old clips
4. Clear regularly (pins are safe)
5. Backup before major updates

---

**Questions?** Open an issue on GitHub or check the README.
