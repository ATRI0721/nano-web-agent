"""
Prompts module for managing AI prompt templates.

This module automatically loads all markdown files from subdirectories
and organizes them into a nested dictionary structure.

Example:
    prompts["builtin"]["chat"] returns the content of builtin/chat.md
"""

from pathlib import Path

# Get the current directory
_CURRENT_DIR = Path(__file__).parent

# Load all prompts from subdirectories
_prompts: dict[str, dict[str, str]] = {}

for category_dir in _CURRENT_DIR.iterdir():
    # Skip non-directories and directories starting with underscore
    if not category_dir.is_dir() or category_dir.name.startswith('_'):
        continue

    category_prompts: dict[str, str] = {}

    # Load all .md files in this category directory
    for prompt_file in category_dir.glob('*.md'):
        prompt_name = prompt_file.stem  # filename without extension
        try:
            content = prompt_file.read_text(encoding='utf-8')
            category_prompts[prompt_name] = content
        except Exception as e:
            # Skip files that can't be read
            continue

    _prompts[category_dir.name] = category_prompts


def get_prompts() -> dict[str, dict[str, str]]:
    """
    Get all loaded prompts.

    Returns:
        A nested dictionary where the first key is the category name
        and the second key is the prompt name.
    """
    return _prompts


def get_prompt(category: str, name: str) -> str | None:
    """
    Get a specific prompt by category and name.

    Args:
        category: The category directory name (e.g., "builtin")
        name: The prompt file name without extension (e.g., "chat")

    Returns:
        The prompt content as a string, or None if not found.
    """
    return _prompts.get(category, {}).get(name)


# Export the prompts dictionary
prompts = _prompts
