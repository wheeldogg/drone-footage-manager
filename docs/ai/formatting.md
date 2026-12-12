# Formatting

## Language Version

- **[Language]**: [Version] (e.g., Python 3.11, Node 20)
- **[Additional tools]**: [Versions]

## Formatters

### Primary Formatter

- **Tool**: [black/prettier/gofmt/etc.]
- **Config file**: [path to config]

```bash
# Format all files
[format command]

# Check formatting
[format check command]
```

### Linter

- **Tool**: [ruff/eslint/golint/etc.]
- **Config file**: [path to config]

```bash
# Run linter
[lint command]

# Auto-fix issues
[lint fix command]
```

## Style Rules

### Line Length

- Maximum: [80/100/120] characters

### Indentation

- Style: [spaces/tabs]
- Size: [2/4] spaces

### Quotes

- Strings: [single/double] quotes
- Docstrings: [triple quotes style]

## Import Organization

### Order

1. Standard library imports
2. Third-party imports
3. Local application imports

### Grouping

- Separate groups with blank line
- Alphabetize within groups

### Example

```python
# Standard library
import os
import sys

# Third-party
import requests
from django.db import models

# Local
from myapp.utils import helper
from myapp.models import User
```

## Type Hints

[Document type hint requirements and style]

- Required for: public functions, class methods
- Optional for: local variables, private functions

## Comments

### Docstrings

[Document docstring format - Google, NumPy, etc.]

### Inline Comments

- Use sparingly
- Explain "why", not "what"
- Keep up to date

## Pre-commit Hooks

[Document any pre-commit hooks in use]

```yaml
# .pre-commit-config.yaml example
repos:
  - repo: [repo-url]
    hooks:
      - id: [hook-id]
```
