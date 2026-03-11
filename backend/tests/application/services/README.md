# Application Services Unit Tests

This directory contains comprehensive unit tests for the application layer services.

## Test Files

### 1. `test_subagent_service.py`
Tests for the SubagentService which manages subagent lifecycle and result collection.

**Test Coverage:**
- **Initialization**: Service setup with default and custom parameters
- **Lifecycle**: Start and stop service operations
- **Message Handling**: Processing finish messages and lock acquisition
- **Phase Management**: Two-phase completion system (request summary, store result)
- **Subagent Spawning**: Creating new subagent conversations
- **Result Management**: Storing, retrieving, and clearing pending results
- **Waiting**: Blocking wait for subagent completion with timeout handling
- **Helper Methods**: Parent conversation ID retrieval, summary extraction

**Key Test Cases:**
- 40+ test cases covering all major functionality
- Lock acquisition and release testing
- Database session mocking for conversation creation
- Cache operations for phase and result storage
- Timeout handling in wait operations
- Edge cases like missing parent conversations

### 2. `test_tool_service.py`
Tests for the ToolService which executes tool calls and manages tool execution.

**Test Coverage:**
- **Initialization**: Service setup, consumer name generation
- **Lifecycle**: Start and stop service operations
- **Message Handling**: Processing tool execution messages
- **Tool Execution**: Single and multiple tool call execution
- **Timeout Handling**: Regular and long-running tool timeouts
- **Background Tasks**: Async processing for long-running tools
- **Error Handling**: Exception handling and error reporting
- **Result Sending**: Message routing to CMD_STREAM

**Key Test Cases:**
- 35+ test cases
- Regular tool execution with 30s timeout
- Long-running tools (wait_for_subagent) with 600s timeout
- Tool registry mocking
- JSON argument parsing (string and dict)
- Background task management
- Error result formatting

### 3. `test_file_service.py`
Tests for the FileService which provides file upload, download, and management.

**Test Coverage:**
- **Initialization**: Service setup, configuration validation
- **File Upload**: Success cases, validation, size limits
- **File Download**: Retrieving files and metadata
- **File Deletion**: Removing files with permission checks
- **File Listing**: Listing user files with various states
- **Validation**: Content type validation, size limits
- **Edge Cases**: Empty files, binary files, special characters

**Key Test Cases:**
- 40+ test cases
- Content type validation (50+ supported types)
- File size limits (5MB max)
- Multiple file formats (images, PDFs, code files)
- Upload/download/delete workflow
- Permission checks (user-specific operations)
- Binary and special character handling

### 4. `test_vector_db_service.py`
Tests for the VectorDBService which provides vector storage and retrieval.

**Test Coverage:**
- **Initialization**: Service setup with database interface
- **Collection Management**: Create, delete, list, check existence
- **Document Management**: Add, delete, retrieve, count documents
- **Vector Search**: Similarity search with filtering
- **Input Validation**: Empty checks, length matching
- **Error Handling**: Database operation failures
- **Batch Operations**: Multiple document operations

**Key Test Cases:**
- 50+ test cases
- Collection lifecycle (create, check, delete)
- Document operations with metadata
- ID generation and custom IDs
- Vector search with n_results and where filters
- Input validation (empty texts, mismatched lengths)
- Batch operations (add 10+ documents)
- Error propagation from database layer

## Test Structure

### Common Patterns

All test files follow these patterns:

1. **Fixtures**: Each file has fixtures for mocking dependencies
2. **Async Tests**: All tests use `@pytest.mark.asyncio`
3. **Descriptive Names**: Test names clearly describe what is being tested
4. **Mocking**: All external dependencies are mocked
5. **Coverage**: Tests cover success, failure, and edge cases

### Test Class Organization

Tests are organized into classes:

```python
@pytest.mark.asyncio
class TestFeatureCategory:
    """Tests for a specific feature category"""

    async def test_specific_behavior(self):
        """Test a specific behavior"""
        # Arrange
        # Act
        # Assert
```

### Common Fixtures

Each test file uses these fixture patterns:

- `mock_{dependency}`: Mocks external dependencies
- `{service}_service`: Creates the service instance with mocked dependencies
- `sample_*`: Provides sample data for testing

## Running Tests

### Run All Service Tests
```bash
pytest tests/application/services/
```

### Run Specific Test File
```bash
pytest tests/application/services/test_subagent_service.py
```

### Run Specific Test Class
```bash
pytest tests/application/services/test_subagent_service.py::TestSubagentServiceInitialization
```

### Run Specific Test
```bash
pytest tests/application/services/test_subagent_service.py::TestSubagentServiceInitialization::test_initialization
```

### Run with Coverage
```bash
pytest tests/application/services/ --cov=app.application.services --cov-report=html
```

### Run with Verbose Output
```bash
pytest tests/application/services/ -v
```

## Test Statistics

- **Total Test Files**: 4
- **Total Test Cases**: 155+
- **Lines of Test Code**: ~800+
- **Coverage Areas**:
  - Initialization
  - Lifecycle management
  - Core functionality
  - Error handling
  - Edge cases
  - Integration scenarios

## Dependencies

Test dependencies:
- `pytest`: Testing framework
- `pytest-asyncio`: Async test support
- `unittest.mock`: Mocking utilities

## Best Practices Followed

1. **Isolation**: Each test is independent and can run alone
2. **Clarity**: Test names describe what is being tested
3. **Completeness**: Tests cover success, failure, and edge cases
4. **Maintainability**: Fixtures reduce code duplication
5. **Async Support**: Proper async/await patterns throughout
6. **Mocking**: All external dependencies are mocked
7. **Documentation**: Each test class and method is documented

## Future Enhancements

Potential improvements:
- Add performance benchmarks
- Add stress tests for concurrent operations
- Add integration tests with real dependencies
- Add property-based testing for complex operations
- Increase code coverage to 100%
