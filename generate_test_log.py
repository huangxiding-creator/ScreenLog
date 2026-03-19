#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Test script to generate a sample work log using Zhipu GLM-4-flash
"""

import os
import sys
import json
from datetime import datetime

# Set encoding for Windows
if sys.platform == 'win32':
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from ScreenLog import Config, DatabaseManager, LogGenerator, LLMAnalyzer


def test_zhipu_api():
    """Test Zhipu API connection."""
    print("=" * 60)
    print("Testing Zhipu GLM-4-flash API")
    print("=" * 60)
    print()

    analyzer = LLMAnalyzer(
        provider='zhipu',
        api_key=os.getenv('ZHIPU_API_KEY', '810287c9375844c1a15fc546721cd69c.xnkuiMfecV06kE8q'),
        model='glm-4-flash',
        base_url=os.getenv('ZHIPU_BASE_URL', 'https://open.bigmodel.cn/api/paas/v4/')
    )

    if analyzer.client:
        print("[OK] Zhipu client initialized")
    else:
        print("[FAIL] Failed to initialize Zhipu client")
        return None

    return analyzer


def generate_test_log_with_zhipu():
    """Generate a test work log using Zhipu API."""
    print()
    print("=" * 60)
    print("ScreenLog.py - Test Log Generator (Zhipu GLM-4-flash)")
    print("=" * 60)
    print()

    # Test Zhipu API
    analyzer = test_zhipu_api()
    if not analyzer:
        print("Using fallback test data...")
        use_real_api = False
    else:
        use_real_api = True

    # Initialize components
    config = Config()
    db = DatabaseManager('screenlog.db')
    log_generator = LogGenerator(
        template_dir='templates',
        output_dir=config.get('output', 'log_dir', default='output/logs')
    )

    if use_real_api:
        # Use Zhipu API to generate analysis
        print()
        print("Calling Zhipu API for analysis...")

        # Analyze screenshots (using mock data since we don't have real screenshots)
        screen_analysis = analyzer.analyze_screenshots(
            ['mock_screenshot_1.jpg', 'mock_screenshot_2.jpg'],
            "This is a test run of ScreenLog.py"
        )

        print(f"Screen analysis: {screen_analysis.get('summary', 'N/A')}")

        # Analyze audio transcription (using mock data)
        audio_analysis = analyzer.analyze_audio_transcription(
            {'text': '测试音频转录文本：今天讨论了ScreenLog项目的开发计划，确定了主要功能模块。'},
            "Previous context: Testing ScreenLog"
        )

        print(f"Audio analysis: {audio_analysis.get('summary', 'N/A')}")

        test_analysis = {
            'screen_analysis': screen_analysis,
            'audio_analysis': audio_analysis,
            'summary': f"Screen: {screen_analysis.get('summary', 'N/A')}\nAudio: {audio_analysis.get('summary', 'N/A')}",
            'screenshot_count': 60,
            'audio_duration': '1 hour'
        }
    else:
        # Use fallback test data
        test_analysis = {
            'screen_analysis': {
                'activities': [
                    {
                        'type': 'coding',
                        'title': 'ScreenLog.py Development',
                        'description': '开发AI驱动的工作日志记录器',
                        'duration': '45 min'
                    }
                ],
                'summary': 'ScreenLog.py development with Zhipu GLM-4-flash',
                'tags': ['Python', 'AI', 'Zhipu', 'GLM-4']
            },
            'audio_analysis': {
                'meetings': [],
                'key_points': ['Test with Zhipu API'],
                'summary': 'No audio analysis available',
                'text': ''
            },
            'summary': 'Test work log using Zhipu GLM-4-flash API',
            'screenshot_count': 60,
            'audio_duration': '1 hour'
        }

    print()
    print("Generating hourly log...")

    # Generate hourly log
    html_path = log_generator.generate_hourly_log(test_analysis, auto_open=False)

    if html_path:
        print(f"[OK] Hourly log generated: {html_path}")

        # Save to database
        test_analysis['html_path'] = html_path
        analysis_id = db.save_analysis('hourly', test_analysis)
        print(f"[OK] Saved to database with ID: {analysis_id}")

        # Open in browser
        import webbrowser
        abs_path = os.path.abspath(html_path)
        webbrowser.open(f'file://{abs_path}')
        print(f"[OK] Opened in browser")
    else:
        print("[FAIL] Failed to generate hourly log")

    print()
    print("=" * 60)
    print("Test log generation complete!")
    print("=" * 60)

    return html_path


if __name__ == '__main__':
    generate_test_log_with_zhipu()
