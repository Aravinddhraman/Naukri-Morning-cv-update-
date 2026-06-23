#!/bin/bash
# File Permission Setup Script for Naukri Automation
# This script sets secure permissions on sensitive files
# Run this after cloning the repository: bash setup_permissions.sh

echo "🔒 Setting up secure file permissions..."
echo ""

# Color codes for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Check if running on Windows (Git Bash)
if [[ "$OSTYPE" == "msys" || "$OSTYPE" == "cygwin" ]]; then
    echo -e "${YELLOW}⚠️  Windows detected${NC}"
    echo "On Windows, please manually set permissions:"
    echo "  1. Right-click .env → Properties → Security"
    echo "  2. Remove all users except yourself"
    echo "  3. Ensure only you have Read/Write access"
    echo ""
    echo "Alternatively, run in PowerShell as Administrator:"
    echo '  icacls .env /inheritance:r /grant:r "%USERNAME%:R"'
    echo ""
    exit 0
fi

# Unix/Linux/macOS permissions
echo "Setting permissions for Unix/Linux/macOS..."
echo ""

# 1. Secure .env file (if it exists)
if [ -f .env ]; then
    chmod 600 .env
    echo -e "${GREEN}✅${NC} .env permissions set to 600 (owner read/write only)"
else
    echo -e "${YELLOW}⚠️${NC}  .env not found. Create it from .env.example first."
fi

# 2. Secure .env.example (template should be readable but not sensitive)
if [ -f .env.example ]; then
    chmod 644 .env.example
    echo -e "${GREEN}✅${NC} .env.example permissions set to 644 (world-readable)"
fi

# 3. Secure log file (if it exists)
if [ -f naukri.log ]; then
    chmod 600 naukri.log
    echo -e "${GREEN}✅${NC} naukri.log permissions set to 600 (owner read/write only)"
else
    echo -e "${YELLOW}⚠️${NC}  naukri.log not found (will be created when script runs)"
fi

# 4. Secure Chrome profile directory (if it exists)
if [ -d chrome_profile ]; then
    chmod 700 chrome_profile
    echo -e "${GREEN}✅${NC} chrome_profile permissions set to 700 (owner only)"
fi

# 5. Secure SECURITY.md (should be readable)
if [ -f SECURITY.md ]; then
    chmod 644 SECURITY.md
    echo -e "${GREEN}✅${NC} SECURITY.md permissions set to 644 (world-readable)"
fi

# 6. Make scripts executable
if [ -f check_git_safety.py ]; then
    chmod +x check_git_safety.py
    echo -e "${GREEN}✅${NC} check_git_safety.py made executable"
fi

if [ -f setup_permissions.sh ]; then
    chmod +x setup_permissions.sh
    echo -e "${GREEN}✅${NC} setup_permissions.sh made executable"
fi

echo ""
echo "========================================"
echo -e "${GREEN}✅ Permission setup complete!${NC}"
echo "========================================"
echo ""
echo "Summary:"
echo "  - .env:        600 (owner only)"
echo "  - .env.example: 644 (readable)"
echo "  - naukri.log:  600 (owner only)"
echo "  - chrome_profile: 700 (owner only)"
echo ""
echo "💡 Tip: Run this script after cloning or pulling changes:"
echo "   bash setup_permissions.sh"
echo ""