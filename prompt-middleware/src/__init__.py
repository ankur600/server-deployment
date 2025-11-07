"""
Prompt Middleware Package
A middleware system for intercepting and modifying prompts before processing.
"""

__version__ = "1.0.0"

from .middleware import processPrompt, sendPromptToServer, waitForPromptReady, getModifiedPrompt

__all__ = [
    'processPrompt',
    'sendPromptToServer',
    'waitForPromptReady',
    'getModifiedPrompt'
]

