# Prompt Middleware

A middleware system for intercepting and modifying prompts before processing. This allows you to review, edit, and approve prompts through a web interface before they are processed.

## Features

- 🚀 **Serverless Ready**: Deployable on Vercel
- 🔄 **Prompt Interception**: Automatically intercepts prompts before processing
- ✏️ **Web Interface**: Edit and approve prompts through a user-friendly web UI
- ⏱️ **Approval System**: Wait for prompt approval before processing
- 📦 **Modular Design**: Clean package structure for easy integration

## Project Structure

```
prompt-middleware/
├── src/
│   ├── __init__.py          # Package initialization
│   └── middleware.py        # Core middleware functions
├── api/
│   └── index.py             # Vercel serverless function (Flask app)
├── tests/                   # Test files
├── requirements.txt          # Python dependencies
├── vercel.json              # Vercel configuration
├── .gitignore              # Git ignore rules
└── README.md               # This file
```

## Installation

1. Clone the repository:
```bash
git clone <your-repo-url>
cd prompt-middleware
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

## Local Development

1. Run the server locally:
```bash
cd api
python index.py
```

The server will start on `http://localhost:8081`

2. Use the middleware in your code:
```python
from src.middleware import processPrompt

# This will send prompt to server and wait for approval
approved_prompt = processPrompt("your prompt here", wait_for_approval=True)
```

## Deployment to Vercel

1. Install Vercel CLI:
```bash
npm i -g vercel
```

2. Deploy:
```bash
vercel
```

3. Set environment variables (optional):
```bash
vercel env add PROMPT_SERVER_URL
```

## Usage

### Basic Usage

```python
from src.middleware import processPrompt

# Send prompt and wait for approval
approved_prompt = processPrompt("Create a web app", wait_for_approval=True)

# Use the approved prompt
print(f"Processing: {approved_prompt}")
```

### Advanced Usage

```python
from src.middleware import sendPromptToServer, waitForPromptReady

# Send prompt without waiting
result = sendPromptToServer("Your prompt")
prompt_id = result['id']

# Check status later
approved = waitForPromptReady(prompt_id, max_wait_time=300)
```

## API Endpoints

- `GET /` - Web interface for viewing and editing prompts
- `POST /api/prompt` - Submit a new prompt
- `GET /api/prompt/<id>` - Get a specific prompt
- `PUT /api/prompt/<id>` - Modify a prompt
- `POST /api/prompt/<id>/approve` - Approve a prompt
- `GET /api/prompt/<id>/status` - Check prompt status
- `GET /api/prompts` - List all prompts
- `GET /api/latest` - Get the latest prompt

## Environment Variables

- `PROMPT_SERVER_URL` - URL of the prompt server (defaults to localhost:8081)
- `VERCEL_URL` - Automatically set by Vercel

## Development

### Running Tests

```bash
python -m pytest tests/
```

### Code Style

This project follows PEP 8 style guidelines.

## License

MIT License

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Submit a pull request

## Support

For issues and questions, please open an issue on GitHub.

