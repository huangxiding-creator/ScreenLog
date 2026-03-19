#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Test suite for ScreenLog.py - Iteration 1
"""

import unittest
import os
import sys
import tempfile
import json
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))


class TestConfig(unittest.TestCase):
    """Test configuration module."""

    def test_config_defaults(self):
        """Test default configuration values."""
        from ScreenLog import Config
        config = Config()
        self.assertEqual(config.get('capture', 'screenshot_interval', default=60), 60)
        self.assertEqual(config.get('capture', 'screenshot_quality', default=85), 85)
        print("[OK] Config defaults test passed")


class TestDatabaseManager(unittest.TestCase):
    """Test database module."""

    def setUp(self):
        """Set up test fixtures."""
        self.test_db = 'test_screenlog.db'

    def tearDown(self):
        """Clean up test fixtures."""
        if os.path.exists(self.test_db):
            os.remove(self.test_db)

    def test_database_initialization(self):
        """Test database initialization."""
        from ScreenLog import DatabaseManager
        db = DatabaseManager(self.test_db)
        self.assertTrue(os.path.exists(self.test_db))
        print("[OK] Database initialization test passed")

    def test_save_and_get_analysis(self):
        """Test saving and retrieving analysis."""
        from ScreenLog import DatabaseManager
        db = DatabaseManager(self.test_db)

        # Save analysis
        analysis_id = db.save_analysis('hourly', {
            'screen_analysis': {'test': 'screen'},
            'audio_analysis': {'test': 'audio'},
            'summary': 'Test summary'
        })
        self.assertEqual(analysis_id, 1)

        # Get analyses
        analyses = db.get_analyses()
        self.assertEqual(len(analyses), 1)
        print("[OK] Database save/get test passed")


class TestScreenCapture(unittest.TestCase):
    """Test screen capture module."""

    def test_capture_initialization(self):
        """Test screen capture initialization."""
        from ScreenLog import ScreenCapture
        import tempfile

        with tempfile.TemporaryDirectory() as tmpdir:
            capture = ScreenCapture(output_dir=tmpdir, interval=60, quality=85)
            self.assertEqual(capture.interval, 60)
            self.assertEqual(capture.quality, 85)
        print("[OK] ScreenCapture initialization test passed")


class TestLogGenerator(unittest.TestCase):
    """Test log generator module."""

    def test_generator_initialization(self):
        """Test log generator initialization."""
        from ScreenLog import LogGenerator
        import tempfile

        with tempfile.TemporaryDirectory() as tmpdir:
            generator = LogGenerator(template_dir='templates', output_dir=tmpdir)
            self.assertIsNotNone(generator)
        print("[OK] LogGenerator initialization test passed")


class TestIntegration(unittest.TestCase):
    """Integration tests."""

    def test_full_workflow(self):
        """Test full workflow without actual capture."""
        from ScreenLog import Config, DatabaseManager, LogGenerator
        import tempfile

        with tempfile.TemporaryDirectory() as tmpdir:
            # Initialize components
            config = Config()
            db_path = os.path.join(tmpdir, 'test.db')
            db = DatabaseManager(db_path)

            # Save test analysis
            analysis_data = {
                'screen_analysis': {
                    'activities': [
                        {'type': 'coding', 'title': 'Test Project', 'description': 'Writing code'}
                    ],
                    'summary': 'Coding session',
                    'tags': ['python', 'testing']
                },
                'audio_analysis': {
                    'meetings': [],
                    'key_points': ['Completed test'],
                    'summary': 'No meetings'
                },
                'summary': 'Test summary',
                'screenshot_count': 10,
                'audio_duration': '1 hour'
            }

            db.save_analysis('hourly', analysis_data)

            # Verify data
            analyses = db.get_analyses()
            self.assertEqual(len(analyses), 1)

        print("[OK] Integration test passed")


def run_tests():
    """Run all tests."""
    print("=" * 60)
    print("ScreenLog.py Test Suite - Iteration 1")
    print("=" * 60)
    print()

    # Create test suite
    loader = unittest.TestLoader()
    suite = unittest.TestSuite()

    # Add tests
    suite.addTests(loader.loadTestsFromTestCase(TestConfig))
    suite.addTests(loader.loadTestsFromTestCase(TestDatabaseManager))
    suite.addTests(loader.loadTestsFromTestCase(TestScreenCapture))
    suite.addTests(loader.loadTestsFromTestCase(TestLogGenerator))
    suite.addTests(loader.loadTestsFromTestCase(TestIntegration))

    # Run tests
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)

    print()
    print("=" * 60)
    if result.wasSuccessful():
        print("All tests passed!")
    else:
        print(f"Tests failed: {len(result.failures)}")
        print(f"Errors: {len(result.errors)}")
    print("=" * 60)

    return result.wasSuccessful()


if __name__ == '__main__':
    success = run_tests()
    sys.exit(0 if success else 1)
