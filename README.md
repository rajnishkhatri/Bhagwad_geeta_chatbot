# Bhagavad Gita Chatbot

An intelligent chatbot that specializes in answering questions about the Bhagavad Gita using **LangGraph multi-agent architecture**, combining **AI Dev Tasks** workflow with **Compound Engineering** principles for systematic AI-assisted development.

## 🚀 Philosophy

This project implements a structured approach to AI-assisted development:

- **AI Dev Tasks**: PRD → Task List → Implementation with checkpoints
- **Compound Engineering**: Orchestrate AI agents for parallel execution  
- **TDD First**: Write tests before implementation
- **Quality Gates**: Ruff, pytest, and clear documentation

> "Stop thinking in terms of files and functions. Start thinking about outcomes and delegation."

## 🛠️ Quick Start

### Prerequisites
- Python 3.11+ (recommended)
- uv (Python package manager)
- Git
- GitHub account (for project board integration)
- API keys for LLM providers (Claude/OpenAI)
- LangSmith account (for tracing and evaluation)

### Setup
```bash
# Clone and initialize
git clone <your-repo> bhagavad-gita-chatbot
cd bhagavad-gita-chatbot

# Install dependencies using uv
uv sync

# Activate virtual environment
source .venv/bin/activate  # Windows: .venv\Scripts\activate

# Copy environment configuration
cp env.example .env
# Edit .env with your API keys

# Run tests to verify setup (using uv)
uv run pytest -v

# Run tests with coverage
uv run pytest --cov=src --cov-report=term-missing

# Format and lint (using uv)
uv run ruff format .
uv run ruff check . --fix

# Or use the test script
./scripts/test.sh
```

## 📋 Workflows

### AI Dev Tasks Workflow
1. **Create PRD**: Use `@create-prd.md` to define features
2. **Generate Tasks**: Use `@generate-tasks.md` to break down work
3. **Execute**: Use `@process-task-list.md` for systematic implementation

### Compound Engineering Commands
- `/explore` - Analyze codebases and understand architecture
- `/issue` - Create GitHub issues with proper templates
- `/work` - Execute tasks from project board with TDD
- `/review` - Code review and quality checks
- `/test` - Run comprehensive test suites
- `/docs` - Generate and update documentation
- `/reflect` - Post-implementation analysis

## 🏗️ Project Structure

```
├── .claude/commands/     # Custom slash commands for Claude Code
├── src/                 # Source code (Bhagavad Gita chatbot)
├── tests/               # Test suite (TDD approach)
├── tasks/               # AI Dev Tasks (PRDs and task lists)
├── analysis/            # Design docs and decisions
├── Gita/                # Bhagavad Gita datasets
│   ├── Bhagwat-Gita-Infinity/  # 737 verse JSON files
│   └── Bhagavad-Gita-QA/       # 3,500 Q&A pairs
├── data/                # Vector database storage
├── logs/                # Application logs
├── outputs/             # Generated outputs
├── create-prd.md        # AI Dev Tasks: PRD creation
├── generate-tasks.md    # AI Dev Tasks: Task generation
├── process-task-list.md # AI Dev Tasks: Task execution
├── CLAUDE.md            # Project-specific AI instructions
├── env.example          # Environment configuration template
└── pyproject.toml       # Modern Python project configuration
```

## 📚 About the Bhagavad Gita Chatbot

This chatbot provides intelligent answers about the Bhagavad Gita using:

- **Multi-Agent Architecture**: Query classification, retrieval, synthesis, and validation agents
- **Rich Data Sources**: 737 verses with scholarly commentaries + 3,500 Q&A pairs
- **Multilingual Support**: English and Hindi queries and responses
- **Faithful Responses**: Validator agent ensures responses align with original texts
- **Comprehensive Evaluation**: Automated testing with accuracy, relevance, and faithfulness metrics
- **Interactive UI**: Chainlit-based interface for real-time agent visualization and debugging

### 🎨 New: Chainlit UI (Week 1 Complete!)

Development testing interface with:
- **Real-time Agent Visualization**: Watch each agent execute with live status updates
- **Performance Dashboard**: Track response times, token usage, and cache hits
- **Mock & Real Modes**: Test with simulated data or actual LangGraph agents
- **Session Analytics**: Aggregate statistics across multiple queries
- **Confidence Scoring**: Visual indicators for classification confidence

```bash
# Start the UI
chainlit run src/bhagavad_gita_chatbot/ui/app.py -w

# Or use uv
uv run chainlit run src/bhagavad_gita_chatbot/ui/app.py -w
```

📚 **Documentation**: See [Chainlit UI Guide](docs/chainlit-ui-guide.md) for complete usage instructions.

## 🚀 Development with uv

This project uses **uv** for fast and reliable dependency management:

```bash
# Install dependencies
uv sync

# Run tests
uv run pytest -v

# Run tests with coverage
uv run pytest --cov=src --cov-report=term-missing

# Format code
uv run ruff format .

# Lint code
uv run ruff check . --fix

# Run the full test suite
./scripts/test.sh
```

**Benefits of uv:**
- ⚡ **Fast**: 10-100x faster than pip
- 🔒 **Reliable**: Deterministic dependency resolution
- 🐍 **Python-aware**: Built-in virtual environment management
- 📦 **Compatible**: Works with existing Python projects

## 🎯 Development Principles

1. **TDD Always**: Write tests first, implementation second
2. **Parallel Execution**: Use Claude's Task tool for independent operations
3. **Clear Specifications**: Document requirements thoroughly before coding
4. **Quality First**: Ruff formatting, type hints, comprehensive tests
5. **User-Centric**: Focus on outcomes that matter to users

## 🔧 GitHub Integration

### Project Board Setup
1. Create a GitHub project board: https://github.com/YOUR_USERNAME?tab=projects
2. Enable automation for issue management
3. Link to your repository

### Issue Templates
- Epic: Large features requiring breakdown
- Story: User-facing features (1-3 day implementation)
- Bug: Issues and unexpected behavior
- Infra: Infrastructure and tooling improvements

## 📊 Quality Standards

- **Line Length**: 120 characters (Ruff configuration)
- **Type Hints**: Required for all functions
- **Test Coverage**: Aim for 90%+ coverage
- **Documentation**: Keep CLAUDE.md updated with project patterns
- **Code Review**: All changes reviewed before merge

## 🚀 Getting Started with AI Dev Tasks

### Step 1: Create a PRD
```
Use @create-prd.md
Here's the feature I want to build: [Describe your feature in detail]
```

### Step 2: Generate Tasks
```
Now take @MyFeature-PRD.md and create tasks using @generate-tasks.md
```

### Step 3: Execute Tasks
```
Please start on task 1.1 and use @process-task-list.md
```

## 📚 Documentation

### User Guides
- [Chainlit UI Guide](docs/chainlit-ui-guide.md) - Complete guide to using the interactive UI
- [Quick Start](QUICKSTART.md) - Get started in 5 minutes
- [LangSmith Quick Reference](LANGSMITH_QUICK_REFERENCE.md) - Common LangSmith operations

### Developer Documentation
- [API Reference](docs/api-reference.md) - Complete API documentation
- [Developer Guide](docs/developer-guide.md) - Development workflows and TDD practices
- [Contributing Guide](CONTRIBUTING.md) - How to contribute to the project

### Integration & Deployment
- [LangSmith Integration](docs/langsmith-integration.md) - Tracing and evaluation setup
- [LangSmith Testing Guide](docs/langsmith-testing-guide.md) - Testing with LangSmith
- [LangGraph Local Development](docs/langgraph-local-development.md) - Running LangGraph locally

### Resources
- [AI Dev Tasks Repository](https://github.com/snarktank/ai-dev-tasks)
- [Compound Engineering Article](https://every.to/source-code/how-i-use-claude-code-to-ship-like-a-team-of-five)
- [Claude Code Best Practices](https://www.anthropic.com/engineering/claude-code-best-practices)

## 🤝 Contributing

This project follows Compound Engineering principles:
1. Create issues using `/issue` command
2. Work on tasks using `/work` command
3. Review using `/review` command
4. Document using `/docs` command
5. Reflect using `/reflect` command

## 📄 License

MIT License - see LICENSE file for details.

---

