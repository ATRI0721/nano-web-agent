# Quick Start Guide - Application Services Tests

## Prerequisites

Ensure you have the required testing dependencies:
```bash
pip install pytest pytest-asyncio
```

## Test Files

The following test files have been created in `tests/application/services/`:

1. **test_subagent_service.py** - Tests for SubagentService (40+ tests)
2. **test_tool_service.py** - Tests for ToolService (35+ tests)
3. **test_file_service.py** - Tests for FileService (40+ tests)
4. **test_vector_db_service.py** - Tests for VectorDBService (50+ tests)

## Running Tests

### Run All Tests
```bash
pytest tests/application/services/ -v
```

### Run Specific Test File
```bash
# SubagentService tests
pytest tests/application/services/test_subagent_service.py -v

# ToolService tests
pytest tests/application/services/test_tool_service.py -v

# FileService tests
pytest tests/application/services/test_file_service.py -v

# VectorDBService tests
pytest tests/application/services/test_vector_db_service.py -v
```

### Run Specific Test Class
```bash
pytest tests/application/services/test_subagent_service.py::TestSubagentServiceInitialization -v
```

### Run Specific Test Method
```bash
pytest tests/application/services/test_subagent_service.py::TestSubagentServiceInitialization::test_initialization -v
```

### Run Tests by Pattern
```bash
# Run all initialization tests
pytest tests/application/services/ -k "initialization" -v

# Run all error handling tests
pytest tests/application/services/ -k "error" -v

# Run all upload tests
pytest tests/application/services/ -k "upload" -v
```

### Run with Coverage
```bash
pytest tests/application/services/ --cov=app.application.services --cov-report=html --cov-report=term
```

### Run with Detailed Output
```bash
pytest tests/application/services/ -vv --tb=short
```

## Test Statistics

- **Total Tests**: 153+
- **Test Files**: 4
- **Test Classes**: 34+
- **Lines of Test Code**: ~900+

## What's Tested

### SubagentService
- ✓ Initialization and lifecycle
- ✓ Message handling and lock management
- ✓ Two-phase completion system
- ✓ Subagent spawning
- ✓ Result storage and retrieval
- ✓ Timeout handling
- ✓ Phase management

### ToolService
- ✓ Initialization and lifecycle
- ✓ Tool execution (regular and long-running)
- ✓ Timeout handling (30s and 600s)
- ✓ Background task management
- ✓ JSON argument parsing
- ✓ Error handling
- ✓ Result routing

### FileService
- ✓ Initialization and configuration
- ✓ File upload with validation
- ✓ File download
- ✓ File deletion
- ✓ File listing
- ✓ Content type validation (50+ types)
- ✓ Size limit validation (5MB)
- ✓ Edge cases (empty, binary, special chars)

### VectorDBService
- ✓ Initialization
- ✓ Collection management (CRUD)
- ✓ Document management (CRUD)
- ✓ Vector search with filters
- ✓ Input validation
- ✓ Batch operations
- ✓ Error handling

## Common Test Patterns

All tests follow this pattern:

```python
@pytest.mark.asyncio
class TestFeatureCategory:
    """Tests for a specific feature"""

    async def test_specific_behavior(self):
        """Test a specific behavior with clear name"""
        # Arrange: Set up test data and mocks
        # Act: Execute the code being tested
        # Assert: Verify expected outcomes
```

## Troubleshooting

### Import Errors
If you see import errors, ensure:
1. You're in the backend directory
2. The virtual environment is activated
3. All dependencies are installed

### Test Discovery Issues
If tests aren't being discovered:
```bash
# Clear pytest cache
pytest --cache-clear

# Re-run with verbose output
pytest tests/application/services/ -vv --collect-only
```

### Async Test Issues
Ensure pytest-asyncio is installed:
```bash
pip install pytest-asyncio
```

## Next Steps

1. Run the full test suite to identify any issues
2. Fix any failing tests
3. Add additional tests for edge cases as needed
4. Consider adding integration tests
5. Set up CI/CD to run tests automatically

## Documentation

- **README.md** - Detailed test documentation
- **TEST_SUMMARY.md** - Comprehensive test summary
- **conftest.py** - Shared test fixtures

## Support

For questions or issues with the tests, refer to:
- pytest documentation: https://docs.pytest.org/
- pytest-asyncio documentation: https://pytest-asyncio.readthedocs.io/
