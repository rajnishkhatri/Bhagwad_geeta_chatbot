#!/bin/bash
# Test script using uv for the Bhagavad Gita chatbot project

set -e

echo "🧪 Running Bhagavad Gita Chatbot Tests with uv"
echo "=============================================="

# Run all tests with coverage
echo "📊 Running tests with coverage..."
uv run pytest tests/ --cov=src --cov-report=term-missing --cov-report=html

# Run linting
echo "🔍 Running linting..."
uv run ruff check . --fix

# Run formatting check
echo "🎨 Checking code formatting..."
uv run ruff format --check .

echo "✅ All tests and checks passed!"
echo "📁 Coverage report generated in htmlcov/index.html"
