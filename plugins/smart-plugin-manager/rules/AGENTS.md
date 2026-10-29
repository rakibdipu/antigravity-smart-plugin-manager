# Smart Plugin Manager Rules

1. Heavy plugins are kept disabled by default to minimize context token usage.
2. Only activate a plugin when the user's explicit task requires it.
3. Automatically deactivate the plugin when the task is complete to prevent token leaks.
