# Deployment Guide

## Deploying to Vercel

### Prerequisites

1. Install Vercel CLI:
```bash
npm i -g vercel
```

2. Login to Vercel:
```bash
vercel login
```

### Deployment Steps

1. Navigate to the project directory:
```bash
cd prompt-middleware
```

2. Deploy to Vercel:
```bash
vercel
```

3. Follow the prompts:
   - Link to existing project? **No** (for first deployment)
   - Project name: **prompt-middleware** (or your preferred name)
   - Directory: **./** (current directory)
   - Override settings? **No**

4. For production deployment:
```bash
vercel --prod
```

### Environment Variables

Set environment variables in Vercel dashboard or via CLI:

```bash
vercel env add PROMPT_SERVER_URL
```

For production:
```bash
vercel env add PROMPT_SERVER_URL production
```

### Post-Deployment

After deployment, Vercel will provide you with a URL like:
`https://your-project.vercel.app`

Update your middleware configuration to use this URL:
```python
PROMPT_SERVER_URL = "https://your-project.vercel.app"
```

## GitHub Integration

### Setting up GitHub Repository

1. Initialize git (if not already done):
```bash
git init
git add .
git commit -m "Initial commit"
```

2. Create a new repository on GitHub

3. Add remote and push:
```bash
git remote add origin https://github.com/yourusername/prompt-middleware.git
git branch -M main
git push -u origin main
```

### Automatic Deployment with Vercel

1. Go to Vercel Dashboard
2. Import your GitHub repository
3. Vercel will automatically deploy on every push to main branch

## Local Testing

Before deploying, test locally:

```bash
# Install dependencies
pip install -r requirements.txt

# Run the server
cd api
python index.py
```

Visit `http://localhost:8081` to test the web interface.

## Troubleshooting

### Common Issues

1. **Module not found errors**: Make sure all dependencies are in `requirements.txt`

2. **Routes not working**: Check `vercel.json` configuration

3. **Environment variables**: Ensure they're set in Vercel dashboard

4. **Function timeout**: Vercel has a 10-second timeout for Hobby plan, 60 seconds for Pro

## Production Considerations

For production use, consider:

1. **Database**: Replace in-memory storage with a database (Vercel KV, MongoDB, etc.)
2. **Authentication**: Add authentication to protect the web interface
3. **Rate Limiting**: Implement rate limiting for API endpoints
4. **Error Handling**: Add comprehensive error handling and logging
5. **Monitoring**: Set up monitoring and alerts

