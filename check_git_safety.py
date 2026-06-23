#!/usr/bin/env python3
"""
Git Safety Check - Scans Git history for accidentally committed secrets.

This script checks if .env, constants.py, or other sensitive files
were ever committed to the repository history.

Usage:
    python check_git_safety.py
"""

import subprocess
import sys
import os

# Files that should NEVER be in Git history
SENSITIVE_FILES = [
    ".env",
    ".env.local",
    ".env.*.local",
    "constants.py",
]

# Patterns that indicate secrets in any file
SECRET_PATTERNS = [
    "NAUKRI_PASSWORD",
    "NAUKRI_USERNAME",
    "password =",
    "PASSWORD =",
    "USERNAME =",
    "your_naukri_password",
    "your_naukri_username",
]


def run_git_command(args):
    """Run a git command and return output."""
    try:
        result = subprocess.run(
            ["git"] + args,
            capture_output=True,
            text=True,
            check=True,
        )
        return result.stdout.strip()
    except subprocess.CalledProcessError as e:
        return e.stderr.strip()
    except FileNotFoundError:
        print("ERROR: Git is not installed or not in PATH.")
        sys.exit(1)


def check_file_in_history(filename):
    """Check if a file exists in Git history."""
    # Check if file exists in any commit
    result = run_git_command(["log", "--all", "--full-history", "--", filename])
    if result and "commit" in result:
        return True
    return False


def check_pattern_in_history(pattern):
    """Check if a secret pattern exists in any file in Git history."""
    result = run_git_command(["log", "-p", "-S", pattern, "--all"])
    if result and pattern in result:
        return True
    return False


def check_current_files():
    """Check if sensitive files exist in current working directory."""
    issues = []
    for filename in SENSITIVE_FILES:
        if os.path.exists(filename):
            issues.append(f"  ⚠️  {filename} exists in working directory")
    return issues


def check_gitignore():
    """Verify sensitive files are in .gitignore."""
    if not os.path.exists(".gitignore"):
        return ["  ❌ .gitignore file is missing!"]
    
    with open(".gitignore", "r") as f:
        gitignore_content = f.read()
    
    missing = []
    for filename in SENSITIVE_FILES:
        if filename not in gitignore_content:
            missing.append(f"  ⚠️  {filename} not in .gitignore")
    return missing


def main():
    print("=" * 60)
    print("🔒 Git Safety Check for Naukri Automation Script")
    print("=" * 60)
    print()

    all_issues = []

    # 1. Check .gitignore
    print("📋 Checking .gitignore...")
    gitignore_issues = check_gitignore()
    if gitignore_issues:
        all_issues.extend(gitignore_issues)
    else:
        print("  ✅ All sensitive files are in .gitignore")
    print()

    # 2. Check current directory
    print("📁 Checking current working directory...")
    current_issues = check_current_files()
    if current_issues:
        all_issues.extend(current_issues)
    else:
        print("  ✅ No sensitive files found in working directory")
    print()

    # 3. Check Git history
    print("📜 Checking Git history for sensitive files...")
    history_file_issues = []
    for filename in SENSITIVE_FILES:
        if check_file_in_history(filename):
            history_file_issues.append(f"  🚨 {filename} found in Git history!")
    
    if history_file_issues:
        all_issues.extend(history_file_issues)
    else:
        print("  ✅ No sensitive files found in Git history")
    print()

    # 4. Check for secret patterns in history
    print("🔍 Checking Git history for secret patterns...")
    history_pattern_issues = []
    for pattern in SECRET_PATTERNS:
        if check_pattern_in_history(pattern):
            history_pattern_issues.append(f"  🚨 Pattern '{pattern}' found in Git history!")
    
    if history_pattern_issues:
        all_issues.extend(history_pattern_issues)
    else:
        print("  ✅ No secret patterns found in Git history")
    print()

    # Summary
    print("=" * 60)
    if all_issues:
        print("❌ SAFETY ISSUES FOUND:")
        for issue in all_issues:
            print(issue)
        print()
        print("🛠️  Recommended Actions:")
        print("  1. Remove sensitive files from working directory")
        print("  2. If files were committed to history, remove them:")
        print("     git filter-branch --force --index-filter")
        print('       "git rm --cached --ignore-unmatch .env"')
        print("       --prune-empty --tag-name-filter cat -- --all")
        print("  3. Force push cleaned history: git push origin --force --all")
        print("  4. Change any exposed passwords immediately")
        sys.exit(1)
    else:
        print("✅ ALL CHECKS PASSED - Repository is safe!")
        print()
        print("💡 Tips:")
        print("  - Run this script regularly: python check_git_safety.py")
        print("  - Never commit .env or constants.py")
        print("  - Use 'git status' before each commit")
        sys.exit(0)


if __name__ == "__main__":
    main()