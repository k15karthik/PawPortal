#!/usr/bin/env python3
"""
Comprehensive test runner for PawPortal
"""
import os
import sys
import subprocess
import argparse
from pathlib import Path


def run_command(command, description):
    """Run a command and return success status"""
    print(f"\n{'='*60}")
    print(f"Running: {description}")
    print(f"Command: {command}")
    print(f"{'='*60}")
    
    try:
        result = subprocess.run(command, shell=True, check=True, capture_output=True, text=True)
        print("✅ SUCCESS")
        if result.stdout:
            print("Output:", result.stdout)
        return True
    except subprocess.CalledProcessError as e:
        print("❌ FAILED")
        print("Error:", e.stderr)
        if e.stdout:
            print("Output:", e.stdout)
        return False


def main():
    parser = argparse.ArgumentParser(description="PawPortal Test Runner")
    parser.add_argument("--unit", action="store_true", help="Run unit tests only")
    parser.add_argument("--integration", action="store_true", help="Run integration tests only")
    parser.add_argument("--coverage", action="store_true", help="Run with coverage report")
    parser.add_argument("--lint", action="store_true", help="Run linting checks")
    parser.add_argument("--security", action="store_true", help="Run security checks")
    parser.add_argument("--all", action="store_true", help="Run all checks")
    parser.add_argument("--fast", action="store_true", help="Run fast tests only")
    
    args = parser.parse_args()
    
    # If no specific tests are requested, run all
    if not any([args.unit, args.integration, args.coverage, args.lint, args.security]):
        args.all = True
    
    print("PawPortal Test Runner")
    print("=" * 50)
    
    success_count = 0
    total_count = 0
    
    # Unit tests
    if args.unit or args.all:
        total_count += 1
        if args.fast:
            if run_command("pytest tests/unit/ -v -m 'not slow'", "Unit Tests (Fast)"):
                success_count += 1
        else:
            if run_command("pytest tests/unit/ -v", "Unit Tests"):
                success_count += 1
    
    # Integration tests
    if args.integration or args.all:
        total_count += 1
        if args.fast:
            if run_command("pytest tests/integration/ -v -m 'not slow'", "Integration Tests (Fast)"):
                success_count += 1
        else:
            if run_command("pytest tests/integration/ -v", "Integration Tests"):
                success_count += 1
    
    # Coverage tests
    if args.coverage or args.all:
        total_count += 1
        if run_command("pytest tests/ -v --cov=. --cov-report=html --cov-report=term-missing --cov-fail-under=80", "Coverage Tests"):
            success_count += 1
    
    # Linting
    if args.lint or args.all:
        total_count += 1
        if run_command("flake8 . --count --select=E9,F63,F7,F82 --show-source --statistics", "Linting Checks"):
            success_count += 1
    
    # Security checks
    if args.security or args.all:
        total_count += 1
        if run_command("bandit -r . -f json -o bandit-report.json", "Security Scan"):
            success_count += 1
    
    # Summary
    print(f"\n{'='*60}")
    print("TEST SUMMARY")
    print(f"{'='*60}")
    print(f"Total checks: {total_count}")
    print(f"Successful: {success_count}")
    print(f"Failed: {total_count - success_count}")
    
    if success_count == total_count:
        print("🎉 All tests passed!")
        return 0
    else:
        print("❌ Some tests failed!")
        return 1


if __name__ == "__main__":
    sys.exit(main())
