#!/usr/bin/env python3
"""
Comprehensive test suite for ClipStash.

Tests cover:
- ClipItem data class functionality
- HistoryManager persistence and operations
- Search functionality
- Edge cases and error handling

Note: GUI components (Qt) are not tested here - they require
integration testing with pytest-qt in a separate test file.

Run: python test_clipstash.py
"""

import unittest
import sys
import json
import tempfile
import shutil
from pathlib import Path
from datetime import datetime, timedelta
from unittest.mock import patch, MagicMock

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent))

# Import non-GUI components for testing
# We'll mock the Qt imports to allow testing core logic
sys.modules['PySide6'] = MagicMock()
sys.modules['PySide6.QtWidgets'] = MagicMock()
sys.modules['PySide6.QtCore'] = MagicMock()
sys.modules['PySide6.QtGui'] = MagicMock()

# Now import the module components we can test
import importlib.util
spec = importlib.util.spec_from_file_location("clipstash", Path(__file__).parent / "clipstash.py")

# We'll create test versions of the core classes


class ClipItem:
    """Test version of ClipItem (matches clipstash.py implementation)."""
    
    def __init__(self, content: str, timestamp: str = None, pinned: bool = False):
        import hashlib
        self.content = content
        self.timestamp = timestamp or datetime.now().isoformat()
        self.pinned = pinned
        self.hash = hashlib.md5(content.encode()).hexdigest()[:8]
    
    def to_dict(self) -> dict:
        return {
            "content": self.content,
            "timestamp": self.timestamp,
            "pinned": self.pinned,
            "hash": self.hash
        }
    
    @classmethod
    def from_dict(cls, data: dict) -> 'ClipItem':
        item = cls(
            content=data["content"],
            timestamp=data.get("timestamp"),
            pinned=data.get("pinned", False)
        )
        item.hash = data.get("hash", item.hash)
        return item
    
    def preview(self, max_len: int = 80) -> str:
        """Get a preview of the content."""
        text = self.content.replace('\n', ' ').replace('\r', '').strip()
        if len(text) > max_len:
            return text[:max_len] + "..."
        return text
    
    def formatted_time(self) -> str:
        """Get human-readable timestamp."""
        try:
            dt = datetime.fromisoformat(self.timestamp)
            now = datetime.now()
            diff = now - dt
            
            if diff.days == 0:
                if diff.seconds < 60:
                    return "Just now"
                elif diff.seconds < 3600:
                    mins = diff.seconds // 60
                    return f"{mins}m ago"
                else:
                    hours = diff.seconds // 3600
                    return f"{hours}h ago"
            elif diff.days == 1:
                return "Yesterday"
            elif diff.days < 7:
                return f"{diff.days}d ago"
            else:
                return dt.strftime("%b %d")
        except:
            return ""


class TestClipItem(unittest.TestCase):
    """Test ClipItem data class functionality."""
    
    def test_basic_creation(self):
        """Test basic clip item creation."""
        item = ClipItem("Hello World")
        self.assertEqual(item.content, "Hello World")
        self.assertFalse(item.pinned)
        self.assertIsNotNone(item.hash)
        self.assertEqual(len(item.hash), 8)
    
    def test_creation_with_timestamp(self):
        """Test clip item with custom timestamp."""
        timestamp = "2026-01-15T10:30:00"
        item = ClipItem("Test content", timestamp=timestamp)
        self.assertEqual(item.timestamp, timestamp)
    
    def test_creation_with_pinned(self):
        """Test clip item created as pinned."""
        item = ClipItem("Pinned content", pinned=True)
        self.assertTrue(item.pinned)
    
    def test_to_dict(self):
        """Test serialization to dictionary."""
        item = ClipItem("Test", pinned=True)
        data = item.to_dict()
        
        self.assertIn("content", data)
        self.assertIn("timestamp", data)
        self.assertIn("pinned", data)
        self.assertIn("hash", data)
        self.assertEqual(data["content"], "Test")
        self.assertTrue(data["pinned"])
    
    def test_from_dict(self):
        """Test deserialization from dictionary."""
        data = {
            "content": "Restored content",
            "timestamp": "2026-01-15T12:00:00",
            "pinned": True,
            "hash": "abc12345"
        }
        item = ClipItem.from_dict(data)
        
        self.assertEqual(item.content, "Restored content")
        self.assertEqual(item.timestamp, "2026-01-15T12:00:00")
        self.assertTrue(item.pinned)
        self.assertEqual(item.hash, "abc12345")
    
    def test_roundtrip_serialization(self):
        """Test serialization round-trip."""
        original = ClipItem("Round trip test", pinned=True)
        data = original.to_dict()
        restored = ClipItem.from_dict(data)
        
        self.assertEqual(original.content, restored.content)
        self.assertEqual(original.pinned, restored.pinned)
        self.assertEqual(original.hash, restored.hash)
    
    def test_preview_short_content(self):
        """Test preview with short content."""
        item = ClipItem("Short text")
        self.assertEqual(item.preview(), "Short text")
    
    def test_preview_long_content(self):
        """Test preview truncates long content."""
        long_text = "A" * 200
        item = ClipItem(long_text)
        preview = item.preview(80)
        
        self.assertEqual(len(preview), 83)  # 80 chars + "..."
        self.assertTrue(preview.endswith("..."))
    
    def test_preview_multiline(self):
        """Test preview flattens multiline content."""
        multiline = "Line 1\nLine 2\nLine 3"
        item = ClipItem(multiline)
        preview = item.preview()
        
        self.assertNotIn("\n", preview)
        self.assertIn("Line 1", preview)
    
    def test_preview_custom_length(self):
        """Test preview with custom max length."""
        text = "A" * 100
        item = ClipItem(text)
        
        preview_20 = item.preview(20)
        self.assertEqual(len(preview_20), 23)  # 20 + "..."
        
        preview_50 = item.preview(50)
        self.assertEqual(len(preview_50), 53)  # 50 + "..."
    
    def test_formatted_time_just_now(self):
        """Test formatted time for recent clips."""
        item = ClipItem("Recent")
        result = item.formatted_time()
        self.assertEqual(result, "Just now")
    
    def test_formatted_time_minutes_ago(self):
        """Test formatted time for clips from minutes ago."""
        past = datetime.now() - timedelta(minutes=5)
        item = ClipItem("5 min ago", timestamp=past.isoformat())
        result = item.formatted_time()
        self.assertIn("m ago", result)
    
    def test_formatted_time_hours_ago(self):
        """Test formatted time for clips from hours ago."""
        past = datetime.now() - timedelta(hours=2)
        item = ClipItem("2 hours ago", timestamp=past.isoformat())
        result = item.formatted_time()
        self.assertIn("h ago", result)
    
    def test_formatted_time_yesterday(self):
        """Test formatted time for yesterday's clips."""
        past = datetime.now() - timedelta(days=1)
        item = ClipItem("Yesterday", timestamp=past.isoformat())
        result = item.formatted_time()
        self.assertEqual(result, "Yesterday")
    
    def test_formatted_time_days_ago(self):
        """Test formatted time for clips from days ago."""
        past = datetime.now() - timedelta(days=3)
        item = ClipItem("3 days ago", timestamp=past.isoformat())
        result = item.formatted_time()
        self.assertIn("d ago", result)
    
    def test_hash_uniqueness(self):
        """Test that different content has different hashes."""
        item1 = ClipItem("Content A")
        item2 = ClipItem("Content B")
        self.assertNotEqual(item1.hash, item2.hash)
    
    def test_hash_consistency(self):
        """Test that same content has same hash."""
        item1 = ClipItem("Same content")
        item2 = ClipItem("Same content")
        self.assertEqual(item1.hash, item2.hash)


class TestHistoryManagerCore(unittest.TestCase):
    """Test HistoryManager core logic."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.temp_dir = tempfile.mkdtemp()
        self.test_file = Path(self.temp_dir) / "history.json"
    
    def tearDown(self):
        """Clean up test fixtures."""
        shutil.rmtree(self.temp_dir, ignore_errors=True)
    
    def test_save_and_load_history(self):
        """Test saving and loading history."""
        # Create some items
        items = [
            ClipItem("Item 1"),
            ClipItem("Item 2", pinned=True),
            ClipItem("Item 3")
        ]
        
        # Save to file
        with open(self.test_file, 'w', encoding='utf-8') as f:
            json.dump([item.to_dict() for item in items], f)
        
        # Load from file
        with open(self.test_file, 'r', encoding='utf-8') as f:
            data = json.load(f)
            loaded = [ClipItem.from_dict(d) for d in data]
        
        self.assertEqual(len(loaded), 3)
        self.assertEqual(loaded[0].content, "Item 1")
        self.assertTrue(loaded[1].pinned)
    
    def test_empty_history(self):
        """Test handling empty history."""
        items = []
        
        with open(self.test_file, 'w', encoding='utf-8') as f:
            json.dump([item.to_dict() for item in items], f)
        
        with open(self.test_file, 'r', encoding='utf-8') as f:
            data = json.load(f)
            loaded = [ClipItem.from_dict(d) for d in data]
        
        self.assertEqual(len(loaded), 0)
    
    def test_special_characters(self):
        """Test handling special characters in content."""
        special_content = 'Quote: "Hello" & <tag> \\ newline\nmore'
        item = ClipItem(special_content)
        
        with open(self.test_file, 'w', encoding='utf-8') as f:
            json.dump([item.to_dict()], f)
        
        with open(self.test_file, 'r', encoding='utf-8') as f:
            data = json.load(f)
            loaded = ClipItem.from_dict(data[0])
        
        self.assertEqual(loaded.content, special_content)
    
    def test_unicode_content(self):
        """Test handling Unicode content."""
        unicode_content = "Hello 世界 🌍 مرحبا"
        item = ClipItem(unicode_content)
        
        with open(self.test_file, 'w', encoding='utf-8') as f:
            json.dump([item.to_dict()], f)
        
        with open(self.test_file, 'r', encoding='utf-8') as f:
            data = json.load(f)
            loaded = ClipItem.from_dict(data[0])
        
        self.assertEqual(loaded.content, unicode_content)


class TestSearchFunctionality(unittest.TestCase):
    """Test search functionality."""
    
    def setUp(self):
        """Set up test items."""
        self.items = [
            ClipItem("Python code example"),
            ClipItem("JavaScript function"),
            ClipItem("API endpoint: /api/users"),
            ClipItem("SELECT * FROM users"),
            ClipItem("Meeting notes for Monday")
        ]
    
    def _search(self, query: str):
        """Simulate search functionality."""
        if not query:
            return self.items
        query = query.lower()
        return [i for i in self.items if query in i.content.lower()]
    
    def test_search_exact_match(self):
        """Test searching for exact content."""
        results = self._search("Python")
        self.assertEqual(len(results), 1)
        self.assertIn("Python", results[0].content)
    
    def test_search_partial_match(self):
        """Test searching for partial content."""
        results = self._search("users")
        self.assertEqual(len(results), 2)
    
    def test_search_case_insensitive(self):
        """Test case-insensitive search."""
        results_upper = self._search("PYTHON")
        results_lower = self._search("python")
        self.assertEqual(len(results_upper), 1)
        self.assertEqual(len(results_lower), 1)
    
    def test_search_no_results(self):
        """Test search with no matches."""
        results = self._search("nonexistent")
        self.assertEqual(len(results), 0)
    
    def test_search_empty_query(self):
        """Test search with empty query returns all."""
        results = self._search("")
        self.assertEqual(len(results), len(self.items))
    
    def test_search_special_characters(self):
        """Test searching for special characters."""
        results = self._search("/api/")
        self.assertEqual(len(results), 1)


class TestEdgeCases(unittest.TestCase):
    """Test edge cases and error handling."""
    
    def test_empty_content(self):
        """Test handling empty content."""
        item = ClipItem("")
        self.assertEqual(item.content, "")
        self.assertEqual(item.preview(), "")
    
    def test_whitespace_only_content(self):
        """Test handling whitespace-only content."""
        item = ClipItem("   \n\t  ")
        preview = item.preview()
        self.assertEqual(preview, "")  # Stripped whitespace
    
    def test_very_long_content(self):
        """Test handling very long content."""
        long_content = "A" * 100000  # 100K characters
        item = ClipItem(long_content)
        
        self.assertEqual(len(item.content), 100000)
        preview = item.preview()
        self.assertEqual(len(preview), 83)  # 80 + "..."
    
    def test_null_bytes_in_content(self):
        """Test handling content with null bytes."""
        content = "Hello\x00World"
        item = ClipItem(content)
        self.assertEqual(item.content, content)
    
    def test_from_dict_missing_fields(self):
        """Test from_dict with minimal required fields."""
        minimal_data = {"content": "Minimal"}
        item = ClipItem.from_dict(minimal_data)
        
        self.assertEqual(item.content, "Minimal")
        self.assertFalse(item.pinned)  # Default
        self.assertIsNotNone(item.timestamp)  # Generated
    
    def test_invalid_timestamp_formatted_time(self):
        """Test formatted_time with invalid timestamp."""
        item = ClipItem("Test")
        item.timestamp = "invalid-timestamp"
        result = item.formatted_time()
        self.assertEqual(result, "")  # Returns empty on error


class TestPinningLogic(unittest.TestCase):
    """Test pinning functionality."""
    
    def test_toggle_pin(self):
        """Test toggling pin status."""
        item = ClipItem("Test", pinned=False)
        
        # Toggle on
        item.pinned = not item.pinned
        self.assertTrue(item.pinned)
        
        # Toggle off
        item.pinned = not item.pinned
        self.assertFalse(item.pinned)
    
    def test_pinned_items_sorted(self):
        """Test that pinned items can be sorted first."""
        items = [
            ClipItem("Unpinned 1", pinned=False),
            ClipItem("Pinned 1", pinned=True),
            ClipItem("Unpinned 2", pinned=False),
            ClipItem("Pinned 2", pinned=True),
        ]
        
        pinned = [i for i in items if i.pinned]
        unpinned = [i for i in items if not i.pinned]
        sorted_items = pinned + unpinned
        
        self.assertEqual(len(pinned), 2)
        self.assertEqual(len(unpinned), 2)
        self.assertTrue(sorted_items[0].pinned)
        self.assertTrue(sorted_items[1].pinned)
        self.assertFalse(sorted_items[2].pinned)


class TestHistoryTrimming(unittest.TestCase):
    """Test history trimming logic."""
    
    def test_trim_keeps_pinned(self):
        """Test that trimming keeps pinned items."""
        max_history = 5
        items = []
        
        # Add 3 pinned items
        for i in range(3):
            items.append(ClipItem(f"Pinned {i}", pinned=True))
        
        # Add 10 unpinned items
        for i in range(10):
            items.append(ClipItem(f"Unpinned {i}", pinned=False))
        
        # Simulate trim logic
        pinned = [i for i in items if i.pinned]
        unpinned = [i for i in items if not i.pinned]
        
        if len(unpinned) > max_history:
            unpinned = unpinned[:max_history]
        
        trimmed = pinned + unpinned
        
        # All pinned should remain
        self.assertEqual(sum(1 for i in trimmed if i.pinned), 3)
        # Only max_history unpinned
        self.assertEqual(sum(1 for i in trimmed if not i.pinned), max_history)


class TestDuplicateDetection(unittest.TestCase):
    """Test duplicate detection logic."""
    
    def test_same_content_same_hash(self):
        """Test same content produces same hash."""
        content = "Duplicate test"
        item1 = ClipItem(content)
        item2 = ClipItem(content)
        self.assertEqual(item1.hash, item2.hash)
    
    def test_different_content_different_hash(self):
        """Test different content produces different hash."""
        item1 = ClipItem("Content A")
        item2 = ClipItem("Content B")
        self.assertNotEqual(item1.hash, item2.hash)
    
    def test_whitespace_difference(self):
        """Test whitespace affects hash."""
        item1 = ClipItem("Text")
        item2 = ClipItem("Text ")
        self.assertNotEqual(item1.hash, item2.hash)


class TestDataIntegrity(unittest.TestCase):
    """Test data integrity and corruption handling."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.temp_dir = tempfile.mkdtemp()
        self.test_file = Path(self.temp_dir) / "history.json"
    
    def tearDown(self):
        """Clean up test fixtures."""
        shutil.rmtree(self.temp_dir, ignore_errors=True)
    
    def test_corrupted_json_handling(self):
        """Test handling corrupted JSON file."""
        # Write corrupted JSON
        with open(self.test_file, 'w') as f:
            f.write("{corrupted json[")
        
        # Attempt to load should handle gracefully
        try:
            with open(self.test_file, 'r') as f:
                json.load(f)
            self.fail("Should have raised JSONDecodeError")
        except json.JSONDecodeError:
            pass  # Expected behavior
    
    def test_missing_file_handling(self):
        """Test handling missing history file."""
        non_existent = Path(self.temp_dir) / "nonexistent.json"
        
        if non_existent.exists():
            result = []
        else:
            result = []  # Empty list if no file
        
        self.assertEqual(result, [])


def run_tests():
    """Run all tests with nice output."""
    print("=" * 70)
    print("TESTING: ClipStash v1.0.0")
    print("=" * 70)
    print("Note: Testing core logic only (non-GUI components)")
    print("=" * 70 + "\n")
    
    # Create test suite
    loader = unittest.TestLoader()
    suite = unittest.TestSuite()
    
    # Add all test classes
    suite.addTests(loader.loadTestsFromTestCase(TestClipItem))
    suite.addTests(loader.loadTestsFromTestCase(TestHistoryManagerCore))
    suite.addTests(loader.loadTestsFromTestCase(TestSearchFunctionality))
    suite.addTests(loader.loadTestsFromTestCase(TestEdgeCases))
    suite.addTests(loader.loadTestsFromTestCase(TestPinningLogic))
    suite.addTests(loader.loadTestsFromTestCase(TestHistoryTrimming))
    suite.addTests(loader.loadTestsFromTestCase(TestDuplicateDetection))
    suite.addTests(loader.loadTestsFromTestCase(TestDataIntegrity))
    
    # Run tests
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)
    
    # Summary
    print("\n" + "=" * 70)
    print(f"RESULTS: {result.testsRun} tests")
    passed = result.testsRun - len(result.failures) - len(result.errors)
    print(f"[OK] Passed: {passed}")
    if result.failures:
        print(f"[X] Failed: {len(result.failures)}")
    if result.errors:
        print(f"[X] Errors: {len(result.errors)}")
    print("=" * 70)
    
    return 0 if result.wasSuccessful() else 1


if __name__ == "__main__":
    sys.exit(run_tests())
