# Contributing to Backtester

Thank you for your interest in contributing to Backtester!

## Development Setup

1. Clone the repository
```bash
git clone <repository-url>
cd backtester
```

2. Create a virtual environment
```bash
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. Install dependencies
```bash
pip install -r requirements.txt
pip install pytest
```

## Running Tests

Run all tests:
```bash
pytest tests/
```

Run with coverage:
```bash
pytest tests/ --cov=backtester --cov-report=html
```

Run specific test:
```bash
pytest tests/test_data_manager.py::TestDataManager::test_clean_data_removes_duplicates -v
```

## Code Style

- Follow PEP 8 guidelines
- Use meaningful variable and function names
- Add docstrings to all public methods
- Keep functions focused and single-purpose
- Add type hints where appropriate

## Adding New Features

1. Create a new branch
```bash
git checkout -b feature/your-feature-name
```

2. Write tests first (TDD approach)
```python
def test_new_feature(self):
    # Test your new feature
    pass
```

3. Implement the feature
4. Ensure all tests pass
5. Update documentation (README.md, docstrings)
6. Submit a pull request

## Testing Guidelines

- Write unit tests for all new functionality
- Aim for high test coverage (>80%)
- Use mocking for external dependencies (yfinance)
- Test edge cases and error conditions
- Keep tests isolated and independent

## Documentation

- Add docstrings to all public methods
- Follow Google docstring format
- Include examples in docstrings
- Update README.md for user-facing changes
- Add inline comments for complex logic

## Pull Request Process

1. Update tests and documentation
2. Ensure all tests pass locally
3. Write a clear PR description
4. Link related issues
5. Wait for review and address feedback

## Bug Reports

When reporting bugs, please include:
- Python version
- Operating system
- Steps to reproduce
- Expected vs actual behavior
- Error messages and stack traces

## Feature Requests

For feature requests, please provide:
- Use case description
- Expected behavior
- Example code (if applicable)
- Why this feature would be useful

## Questions?

Open an issue with the "question" label.

Thank you for contributing!
