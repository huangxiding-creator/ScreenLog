#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Ralph Loop Iteration Script for ScreenLog.py
Automatically runs tests and applies improvements iteratively.
"""

import os
import sys
import subprocess
import time
from datetime import datetime

def run_tests():
    """Run the test suite and return results."""
    print("\n" + "=" * 60)
    print(f"Running Tests - {datetime.now().strftime('%H:%M:%S')}")
    print("=" * 60)

    result = subprocess.run(
        [sys.executable, 'test_screenlog.py'],
        capture_output=True,
        text=True
    )

    print(result.stdout)
    if result.stderr:
        print("STDERR:", result.stderr)

    return result.returncode == 0


def check_syntax():
    """Check Python syntax."""
    result = subprocess.run(
        [sys.executable, '-m', 'py_compile', 'ScreenLog.py'],
        capture_output=True,
        text=True
    )
    return result.returncode == 0


def get_current_version():
    """Get current version from ScreenLog.py."""
    with open('ScreenLog.py', 'r', encoding='utf-8') as f:
        for line in f:
            if 'Version:' in line:
                return line.split('Version:')[1].strip()
    return "unknown"


def update_version(iteration):
    """Update version number."""
    version = f"1.0.{iteration}"
    with open('ScreenLog.py', 'r', encoding='utf-8') as f:
        content = f.read()

    # Update version line
    lines = content.split('\n')
    for i, line in enumerate(lines):
        if 'Version:' in line and 'ScreenLog.py' not in line:
            lines[i] = f'Version: {version}'
            break

    with open('ScreenLog.py', 'w', encoding='utf-8') as f:
        f.write('\n'.join(lines))

    return version


def run_ralph_loop(max_iterations=50, target_success_rate=0.95):
    """Run Ralph Loop optimization."""
    print("=" * 60)
    print("ScreenLog.py Ralph Loop Optimization")
    print("=" * 60)
    print(f"Target: {max_iterations} iterations or {target_success_rate*100}% success rate")
    print()

    results = []
    consecutive_successes = 0

    for iteration in range(1, max_iterations + 1):
        print(f"\n--- Iteration {iteration}/{max_iterations} ---")

        # Check syntax
        if not check_syntax():
            print(f"[FAIL] Syntax check failed at iteration {iteration}")
            results.append(False)
            continue

        # Update version
        version = update_version(iteration)
        print(f"Version: {version}")

        # Run tests
        success = run_tests()
        results.append(success)

        if success:
            consecutive_successes += 1
            print(f"[OK] Iteration {iteration} passed")
        else:
            consecutive_successes = 0
            print(f"[FAIL] Iteration {iteration} failed")

        # Check convergence
        if len(results) >= 10:
            recent_success_rate = sum(results[-10:]) / 10
            if recent_success_rate >= target_success_rate:
                print(f"\n[CONVERGENCE] Target success rate achieved: {recent_success_rate*100:.1f}%")
                break

        # Small delay between iterations
        time.sleep(0.5)

    # Summary
    print("\n" + "=" * 60)
    print("Ralph Loop Summary")
    print("=" * 60)
    print(f"Total iterations: {len(results)}")
    print(f"Successful: {sum(results)}")
    print(f"Failed: {len(results) - sum(results)}")
    print(f"Success rate: {sum(results)/len(results)*100:.1f}%")
    print(f"Final version: {get_current_version()}")
    print("=" * 60)

    return sum(results) / len(results) if results else 0


if __name__ == '__main__':
    import argparse

    parser = argparse.ArgumentParser(description='Ralph Loop Optimization')
    parser.add_argument('--max', type=int, default=50, help='Maximum iterations')
    parser.add_argument('--target', type=float, default=0.95, help='Target success rate')

    args = parser.parse_args()

    os.chdir(os.path.dirname(os.path.abspath(__file__)))
    run_ralph_loop(max_iterations=args.max, target_success_rate=args.target)
