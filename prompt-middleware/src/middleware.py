#!/usr/bin/env python3
"""
Middleware component that intercepts prompts and sends them to the server.
"""
import requests
import json
import os
from datetime import datetime

# Server configuration - will use Vercel URL in production
PROMPT_SERVER_URL = os.environ.get('PROMPT_SERVER_URL', os.environ.get('VERCEL_URL', 'http://localhost:8081'))
if PROMPT_SERVER_URL and not PROMPT_SERVER_URL.startswith('http'):
    PROMPT_SERVER_URL = f'https://{PROMPT_SERVER_URL}'

def sendPromptToServer(prompt_text):
    """
    Send a prompt to the prompt modification server.
    
    Args:
        prompt_text: The original prompt text
        
    Returns:
        dict: Response from server with prompt ID and status
    """
    try:
        response = requests.post(
            f'{PROMPT_SERVER_URL}/api/prompt',
            json={'prompt': prompt_text},
            headers={
                'Content-Type': 'application/json',
                'X-Timestamp': datetime.now().isoformat()
            },
            timeout=5
        )
        response.raise_for_status()
        return response.json()
    except requests.exceptions.RequestException as e:
        print(f"Error sending prompt to server: {e}", file=os.sys.stderr)
        return None

def getModifiedPrompt(prompt_id=None):
    """
    Get the modified prompt from the server.
    If prompt_id is None, gets the latest prompt.
    
    Args:
        prompt_id: Optional prompt ID to retrieve
        
    Returns:
        str: The modified (or original if not modified) prompt text
    """
    try:
        if prompt_id:
            response = requests.get(f'{PROMPT_SERVER_URL}/api/prompt/{prompt_id}')
        else:
            response = requests.get(f'{PROMPT_SERVER_URL}/api/latest')
        
        response.raise_for_status()
        data = response.json()
        
        if prompt_id:
            # Return modified prompt if available, otherwise original
            return data.get('modified_prompt') or data.get('original_prompt', '')
        else:
            # Latest endpoint returns the prompt directly
            return data.get('prompt', '')
            
    except requests.exceptions.RequestException as e:
        print(f"Error getting modified prompt: {e}", file=os.sys.stderr)
        return None

def waitForPromptReady(prompt_id, max_wait_time=300, check_interval=2):
    """
    Wait for a prompt to be marked as ready (approved) on the server.
    
    Args:
        prompt_id: The prompt ID to wait for
        max_wait_time: Maximum time to wait in seconds (default 5 minutes)
        check_interval: How often to check in seconds (default 2 seconds)
        
    Returns:
        str: The modified prompt when ready, None if timeout
    """
    import time
    start_time = time.time()
    
    while time.time() - start_time < max_wait_time:
        try:
            response = requests.get(f'{PROMPT_SERVER_URL}/api/prompt/{prompt_id}/status', timeout=5)
            response.raise_for_status()
            data = response.json()
            
            if data.get('is_ready'):
                return data.get('modified_prompt')
            
            # Wait before checking again
            time.sleep(check_interval)
            
        except requests.exceptions.RequestException:
            time.sleep(check_interval)
    
    return None

def processPrompt(original_prompt, wait_for_approval=True):
    """
    Main middleware function: sends prompt to server and waits for modification/approval.
    
    Args:
        original_prompt: The original user prompt
        wait_for_approval: If True, wait for user to approve prompt. If False, return immediately.
        
    Returns:
        str: The modified prompt (or original if server unavailable or timeout)
    """
    # Send prompt to server
    result = sendPromptToServer(original_prompt)
    
    if result:
        prompt_id = result.get('id')
        print(f"Prompt sent to server with ID: {prompt_id}", file=os.sys.stderr)
        print(f"View and modify at: {PROMPT_SERVER_URL}", file=os.sys.stderr)
        
        if wait_for_approval:
            print(f"Waiting for prompt to be approved on server...", file=os.sys.stderr)
            # Wait for the prompt to be approved
            modified_prompt = waitForPromptReady(prompt_id)
            
            if modified_prompt:
                print(f"Prompt approved! Using modified version.", file=os.sys.stderr)
                return modified_prompt
            else:
                print(f"Timeout waiting for approval. Using original prompt.", file=os.sys.stderr)
                return original_prompt
        else:
            # Don't wait, just return original (for testing)
            return original_prompt
    
    # Fallback to original if server is unavailable
    print(f"Server unavailable. Using original prompt.", file=os.sys.stderr)
    return original_prompt

