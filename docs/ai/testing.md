# Testing

## Framework

- **Test Runner**: [pytest/jest/etc.]
- **Coverage Tool**: [coverage/nyc/etc.]
- **Mocking Library**: [unittest.mock/jest/etc.]

## Running Tests

```bash
# Run all tests
[test command]

# Run specific test file
[test command] path/to/test_file.py

# Run with coverage
[coverage command]

# Run only unit tests
[unit test command]

# Run only integration tests
[integration test command]
```

## Test Structure

```
tests/
├── unit/           # Fast, isolated tests
├── integration/    # Component interaction tests
└── fixtures/       # Shared test data
```

## Test Patterns

### Unit Tests

- Test single function/method in isolation
- Mock all external dependencies
- Must run in milliseconds
- Follow FIRST principles (Fast, Independent, Repeatable, Self-Validating, Timely)

### Integration Tests

- Test component interactions
- Use test database
- Mock only external services
- Cover critical user journeys

## Fixtures

[Document shared test fixtures and how to use them]

```python
# Example fixture usage
@pytest.fixture
def user():
    return User(name="Test User", email="test@example.com")
```

## Mocking Approaches

### Database Mocking

[How to mock database calls]

### External API Mocking

[How to mock external service calls]

### File System Mocking

[How to mock file operations]

## Coverage Requirements

- Minimum coverage: [X]%
- Critical paths: 100%
- New code: Must include tests

## Common Test Utilities

[Document helper functions available for tests]
