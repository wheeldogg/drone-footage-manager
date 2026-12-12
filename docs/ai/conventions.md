# Conventions

## File Structure

```
project/
├── src/                    # Source code
│   ├── components/         # UI components
│   ├── services/           # Business logic
│   ├── models/             # Data models
│   ├── utils/              # Utility functions
│   └── config/             # Configuration
├── tests/                  # Test files
├── docs/                   # Documentation
└── scripts/                # Build/deploy scripts
```

## Naming Conventions

### Files

- **Components**: PascalCase (`UserProfile.tsx`)
- **Utilities**: camelCase (`formatDate.ts`)
- **Tests**: `test_*.py` or `*.test.ts`
- **Constants**: SCREAMING_SNAKE_CASE

### Functions

- Use descriptive verbs: `getUserById`, `calculateTotal`
- Boolean returns: `isValid`, `hasPermission`, `canEdit`
- Event handlers: `handleClick`, `onSubmit`

### Classes

- PascalCase: `UserService`, `PaymentProcessor`
- Interfaces: `IUserService` or `UserServiceInterface`

### Variables

- camelCase: `userName`, `totalAmount`
- Constants: `MAX_RETRY_COUNT`, `API_BASE_URL`
- Private: `_privateVar` or `#privateField`

### Database

- Tables: snake_case plural (`user_accounts`)
- Columns: snake_case (`created_at`)
- Foreign keys: `<table>_id` (`user_id`)

## API Conventions

### REST Endpoints

- Use plural nouns: `/users`, `/orders`
- Nested resources: `/users/:id/orders`
- Actions: `/users/:id/activate`

### HTTP Methods

- GET: Retrieve resources
- POST: Create new resources
- PUT/PATCH: Update resources
- DELETE: Remove resources

### Response Format

```json
{
  "data": {},
  "meta": {
    "page": 1,
    "total": 100
  },
  "errors": []
}
```

## Error Handling

### Error Response Format

```json
{
  "error": {
    "code": "VALIDATION_ERROR",
    "message": "Invalid input",
    "details": []
  }
}
```

### Exception Classes

[Document custom exception hierarchy]

## Pagination

### Query Parameters

- `page`: Page number (1-indexed)
- `limit`: Items per page (default: 20, max: 100)

### Response Headers

- `X-Total-Count`: Total items
- `X-Page-Count`: Total pages

## Logging

### Log Levels

- ERROR: Application errors requiring attention
- WARN: Unexpected but handled situations
- INFO: Important business events
- DEBUG: Detailed debugging information

### Log Format

```
[TIMESTAMP] [LEVEL] [MODULE] Message - {context}
```

## Git Conventions

### Branch Names

- Feature: `feature/description`
- Bug fix: `fix/description`
- Hotfix: `hotfix/description`

### Commit Messages

```
type(scope): description

[optional body]

[optional footer]
```

Types: feat, fix, docs, style, refactor, test, chore
