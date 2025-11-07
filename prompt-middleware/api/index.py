"""
Vercel serverless function for the prompt server.
This handles all routes for the prompt modification server.
"""
from flask import Flask, request, jsonify, render_template_string
import os
import json

app = Flask(__name__)

# Store for prompts (in production, use a database like Vercel KV or MongoDB)
prompts_store = []

HTML_TEMPLATE = """
<!DOCTYPE html>
<html>
<head>
    <title>Prompt Modification Server</title>
    <style>
        body { font-family: Arial, sans-serif; max-width: 1000px; margin: 50px auto; padding: 20px; }
        .prompt-box { border: 2px solid #ccc; padding: 20px; margin: 20px 0; background: #f9f9f9; border-radius: 5px; }
        .prompt-box.pending { border-color: #ffc107; background: #fff3cd; }
        .prompt-box.ready { border-color: #28a745; background: #d4edda; }
        .prompt-id { color: #666; font-size: 12px; margin-bottom: 10px; }
        textarea { width: 100%; min-height: 150px; padding: 10px; font-family: monospace; border: 1px solid #ccc; border-radius: 3px; resize: vertical; }
        textarea:focus { outline: 2px solid #007bff; border-color: #007bff; }
        button { background: #007bff; color: white; padding: 10px 20px; border: none; cursor: pointer; margin: 5px; border-radius: 3px; }
        button:hover { background: #0056b3; }
        .btn-success { background: #28a745; }
        .btn-success:hover { background: #218838; }
        .status { display: inline-block; padding: 5px 10px; border-radius: 3px; font-weight: bold; margin-left: 10px; }
        .status-pending { background: #ffc107; color: #000; }
        .status-ready { background: #28a745; color: white; }
    </style>
    <script>
        function modifyPrompt(id) {
            const textarea = document.getElementById('prompt-' + id);
            const modifiedText = textarea.value;
            
            fetch('/api/prompt/' + id, {
                method: 'PUT',
                headers: {'Content-Type': 'application/json'},
                body: JSON.stringify({modified_prompt: modifiedText})
            })
            .then(response => response.json())
            .then(data => {
                alert('Prompt updated!');
                location.reload();
            })
            .catch(error => alert('Error: ' + error));
        }
        
        function approvePrompt(id) {
            fetch('/api/prompt/' + id + '/approve', {
                method: 'POST'
            })
            .then(response => response.json())
            .then(data => {
                alert('Prompt approved and ready for processing!');
                location.reload();
            })
            .catch(error => alert('Error: ' + error));
        }
        
        let refreshInterval = setInterval(function() {
            const activeElement = document.activeElement;
            const isTextareaFocused = activeElement && activeElement.tagName === 'TEXTAREA';
            if (!isTextareaFocused) {
                location.reload();
            }
        }, 10000);
    </script>
</head>
<body>
    <h1>Prompt Modification Server</h1>
    <p>Modify prompts below. Once approved, they will be processed.</p>
    <button onclick="location.reload()" style="margin-bottom: 20px;">Manual Refresh</button>
    
    <h2>Pending Prompts:</h2>
    {% for prompt in prompts %}
    <div class="prompt-box {{ 'ready' if prompt.status == 'ready' else 'pending' }}">
        <div class="prompt-id">
            ID: {{ prompt.id }} | Time: {{ prompt.timestamp }}
            <span class="status status-{{ prompt.status }}">{{ prompt.status.upper() }}</span>
        </div>
        <h3>Original Prompt:</h3>
        <p style="background: white; padding: 10px; border-radius: 3px;">{{ prompt.original_prompt }}</p>
        
        <h3>Modified Prompt:</h3>
        <textarea id="prompt-{{ prompt.id }}" placeholder="Edit the prompt here..." style="resize: vertical;">{{ prompt.modified_prompt if prompt.modified_prompt else prompt.original_prompt }}</textarea>
        
        <div>
            <button onclick="modifyPrompt({{ prompt.id }})">Update Prompt</button>
            <button class="btn-success" onclick="approvePrompt({{ prompt.id }})">Approve & Mark Ready</button>
        </div>
    </div>
    {% endfor %}
    
    {% if not prompts %}
    <p>No pending prompts. Prompts will appear here when sent to the server.</p>
    {% endif %}
</body>
</html>
"""

@app.route('/')
def index():
    """Display the web interface."""
    return render_template_string(HTML_TEMPLATE, prompts=list(reversed(prompts_store[-20:])))

@app.route('/api/prompt', methods=['POST'])
def receivePrompt():
    """Receive a new prompt from the middleware."""
    data = request.get_json() or {}
    prompt_text = data.get('prompt', '')
    
    prompt_id = len(prompts_store) + 1
    from datetime import datetime
    prompt_entry = {
        'id': prompt_id,
        'original_prompt': prompt_text,
        'modified_prompt': None,
        'modified': False,
        'status': 'pending',
        'timestamp': request.headers.get('X-Timestamp', datetime.now().isoformat())
    }
    
    prompts_store.append(prompt_entry)
    
    return jsonify({
        'id': prompt_id,
        'status': 'received',
        'message': 'Prompt received successfully'
    }), 201

@app.route('/api/prompt/<int:prompt_id>', methods=['GET'])
def getPrompt(prompt_id):
    """Get a specific prompt by ID."""
    for prompt in prompts_store:
        if prompt['id'] == prompt_id:
            return jsonify(prompt), 200
    return jsonify({'error': 'Prompt not found'}), 404

@app.route('/api/prompt/<int:prompt_id>', methods=['PUT'])
def modifyPrompt(prompt_id):
    """Modify a prompt."""
    data = request.get_json() or {}
    modified_text = data.get('modified_prompt', '')
    
    for prompt in prompts_store:
        if prompt['id'] == prompt_id:
            prompt['modified_prompt'] = modified_text
            prompt['modified'] = True
            return jsonify({
                'id': prompt_id,
                'status': 'modified',
                'modified_prompt': modified_text
            }), 200
    
    return jsonify({'error': 'Prompt not found'}), 404

@app.route('/api/prompt/<int:prompt_id>/approve', methods=['POST'])
def approvePrompt(prompt_id):
    """Approve a prompt and mark it as ready for processing."""
    for prompt in prompts_store:
        if prompt['id'] == prompt_id:
            prompt['status'] = 'ready'
            if not prompt.get('modified_prompt'):
                prompt['modified_prompt'] = prompt['original_prompt']
            return jsonify({
                'id': prompt_id,
                'status': 'ready',
                'message': 'Prompt approved and ready for processing'
            }), 200
    
    return jsonify({'error': 'Prompt not found'}), 404

@app.route('/api/prompt/<int:prompt_id>/status', methods=['GET'])
def getPromptStatus(prompt_id):
    """Check if a prompt is ready for processing."""
    for prompt in prompts_store:
        if prompt['id'] == prompt_id:
            return jsonify({
                'id': prompt_id,
                'status': prompt.get('status', 'pending'),
                'is_ready': prompt.get('status') == 'ready',
                'modified_prompt': prompt.get('modified_prompt') or prompt.get('original_prompt')
            }), 200
    
    return jsonify({'error': 'Prompt not found'}), 404

@app.route('/api/prompts', methods=['GET'])
def listPrompts():
    """List all prompts."""
    return jsonify(prompts_store), 200

@app.route('/api/latest', methods=['GET'])
def getLatest():
    """Get the latest prompt (modified if available, otherwise original)."""
    if not prompts_store:
        return jsonify({'error': 'No prompts found'}), 404
    
    latest = prompts_store[-1]
    prompt_to_return = latest.get('modified_prompt') or latest['original_prompt']
    
    return jsonify({
        'id': latest['id'],
        'prompt': prompt_to_return,
        'is_modified': latest['modified']
    }), 200

# Vercel serverless function handler
# For Vercel Python, we need to export the app
# The @vercel/python builder will automatically wrap it