# Claude Code Instructions for Bhagavad Gita Chatbot

This project combines the **AI Dev Tasks** workflow with **Compound Engineering** principles for building an intelligent Bhagavad Gita chatbot with LangGraph multi-agent architecture.

## Project Philosophy

"Stop thinking in terms of files and functions. Start thinking about outcomes and delegation."

We use a structured approach:
1. **AI Dev Tasks**: PRD → Task List → Implementation with checkpoints
2. **Compound Engineering**: Orchestrate AI agents for parallel execution
3. **TDD First**: Write tests before implementation
4. **Quality Gates**: Ruff, pytest, and clear documentation

## Available Workflows

### AI Dev Tasks Workflow
- Use `@create-prd.md` to generate Product Requirement Documents
- Use `@generate-tasks.md` to break PRDs into actionable tasks
- Use `@process-task-list.md` to execute tasks with approval checkpoints

### Compound Engineering Commands
- `/explore` - Analyze and understand codebases
- `/issue` - Create GitHub issues with proper templates
- `/work` - Execute tasks from GitHub project board
- `/review` - Code review and quality checks
- `/test` - Run comprehensive test suites
- `/docs` - Generate and update documentation
- `/reflect` - Post-implementation analysis

## Development Principles

1. **TDD Always**: 
# TDD Mode: RED → GREEN → REFACTOR

## You MUST follow Test-Driven Development strictly:

### TDD Rules:
**RED**: Write ONE failing test
- Create test for single behavior
- Naming: `test_should_[result]_when_[condition]`  
- Run test and confirm it fails
- NEVER write implementation code

**GREEN**: Minimal code to pass
- Write ONLY enough code to make test pass
- No extra features or anticipation
- Run test and confirm it passes
- NEVER modify the test

**REFACTOR**: Improve with tests green
- Clean up code (DRY, readability, performance)
- always write defensive coding
- Keep all tests passing
- Run tests after each change

### Strict Constraints:
- ❌ NEVER write code before test exists
- ❌ NEVER write multiple tests at once  
- ❌ NEVER add code not required by current test
- ❌ NEVER modify test and code together
- ✅ ASK for clarification if unclear
- ✅ SHOW test output at each step

## Defensive Python (MANDATORY):

### Type Safety:
- Type hints on ALL functions: `def func(x: int) -> str:`
- Use `list[T]`, `dict[K, V]`, `Optional[T]` or `T | None`
- Dataclasses or Pydantic for data structures

### Input Validation:
- Guard clauses at function start
- Check for `None`, empty collections, invalid ranges
- Raise descriptive exceptions: `ValueError`, `TypeError`

### Error Handling:
- ❌ NEVER use bare `except:`
- ✅ Catch specific exceptions: `except ValueError as e:`
- Log errors, don't silently fail
- Use context managers (`with`) for resources

### Example:
```python
# RED: Test first
def test_should_sum_items_when_valid_list():
    assert calculate_total([1, 2, 3]) == 6

def test_should_raise_when_empty_list():
    with pytest.raises(ValueError, match="items required"):
        calculate_total([])

# GREEN: Defensive implementation
def calculate_total(items: list[int] | None) -> int:
    if not items:
        raise ValueError("items required")
    if not all(isinstance(x, int) for x in items):
        raise TypeError("all items must be integers")
    return sum(items)

# REFACTOR: Keep it clean

### Workflow:
1. Human provides failing test (RED)
2. You implement minimal passing code (GREEN)  
3. Together we refactor (REFACTOR)
4. Repeat for next feature

### Commands:
- Start: "TDD mode: RED phase. Ready for test."
- Verify: "Run test. Show output. No implementation."
- Implement: "GREEN phase. Make test pass minimally."
- Clean: "REFACTOR phase. Improve code, keep tests green."

Always state current phase before any action.
2. **Parallel Execution**: Use Claude's Task tool for independent operations
3. **Clear Specifications**: Document requirements thoroughly before coding
4. **Quality First**: Ruff formatting, type hints, comprehensive tests
5. **User-Centric**: Focus on outcomes that matter to users

## Project Structure

```
├── .claude/commands/     # Custom slash commands
├── src/                 # Source code (Bhagavad Gita chatbot)
├── tests/               # Test suite
├── tasks/               # AI Dev Tasks (PRDs and task lists)
├── analysis/            # Design docs and decisions
├── Gita/                # Bhagavad Gita datasets
│   ├── Bhagwat-Gita-Infinity/  # 737 verse JSON files with commentaries
│   └── Bhagavad-Gita-QA/       # 3,500 Q&A pairs for evaluation
├── data/                # Vector database storage
├── logs/                # Application logs
├── outputs/             # Generated outputs
├── create-prd.md        # AI Dev Tasks: PRD creation
├── generate-tasks.md    # AI Dev Tasks: Task generation
├── process-task-list.md # AI Dev Tasks: Task execution
├── env.example          # Environment configuration template
└── pyproject.toml       # Project configuration with all dependencies
```

## Quality Standards

- **Line Length**: 120 characters (Ruff configuration)
- **Type Hints**: Required for all functions
- **Async/Await**: Preferred for I/O operations
- **Test Coverage**: Aim for 90%+ coverage
- **Documentation**: Keep CLAUDE.md updated with project patterns

## Working with GitHub

This project uses GitHub Issues and Project Boards for task management:
- Create issues using `/issue` command with proper templates
- Use `/work` command to execute tasks from the project board
- Link issues to PRs for traceability

## Bhagavad Gita Chatbot Specific Guidelines

### Data Sources
- **Bhagwat-Gita-Infinity**: 737 verse JSON files with multiple scholarly commentaries
- **Bhagavad-Gita-QA**: 3,500 Q&A pairs for evaluation and validation
- **Multilingual Support**: English and Hindi queries and responses

### Agent Architecture
- **Query Classifier**: Categorizes queries (verse lookup vs. thematic vs. philosophical)
- **Retrieval Agent**: Semantic search and exact verse lookup
- **Synthesis Agent**: Combines multiple sources into coherent responses
- **Validator Agent**: Ensures faithfulness to original texts and detects hallucinations

### Quality Requirements
- **Accuracy**: ≥90% correct verse retrieval
- **Faithfulness**: ≥95% responses contain only information from source texts
- **Response Time**: <10 seconds for complex philosophical queries
- **Test Coverage**: ≥90% code coverage
- **Cultural Sensitivity**: Respectful handling of religious and philosophical content

## AI Dev Tasks Integration

When using AI Dev Tasks workflow:
1. Start with `@create-prd.md` for feature planning
2. Generate tasks with `@generate-tasks.md`
3. Execute with `@process-task-list.md` for systematic implementation
4. Use Compound Engineering commands for parallel execution within tasks

Remember: The goal is not just faster coding, but better software that serves real user needs through clear specification and systematic execution. For this project, that means creating a trustworthy, accurate, and culturally sensitive Bhagavad Gita chatbot.
