# Fixing Vercel 404 Error

If you're getting a 404 error on Vercel, try these steps:

## 1. Check File Structure

Make sure your files are in the correct location:
```
prompt-middleware/
├── api/
│   └── index.py    ← This must exist
├── vercel.json     ← This must exist
└── requirements.txt ← This must exist
```

## 2. Update vercel.json

The `vercel.json` should route all requests to `api/index.py`:

```json
{
  "version": 2,
  "builds": [
    {
      "src": "api/index.py",
      "use": "@vercel/python"
    }
  ],
  "routes": [
    {
      "src": "/(.*)",
      "dest": "api/index.py"
    }
  ]
}
```

## 3. Redeploy

After making changes:

```bash
cd prompt-middleware
vercel --prod
```

## 4. Check Build Logs

In Vercel dashboard:
1. Go to your deployment
2. Click on "Build Logs"
3. Look for any errors

## 5. Test Locally First

Before deploying, test locally:

```bash
cd api
python index.py
```

Visit `http://localhost:5000` (Flask default port)

## 6. Alternative: Use Individual API Routes

If the single file approach doesn't work, you can split into individual serverless functions:

Create separate files in `api/`:
- `api/index.py` - for `/` route
- `api/prompt.py` - for `/api/prompt` routes

But the current structure should work with the updated `vercel.json`.

## Common Issues

1. **Missing requirements.txt**: Make sure it exists and has Flask
2. **Wrong Python version**: Vercel uses Python 3.9 by default
3. **Import errors**: Make sure all imports are in requirements.txt
4. **Route conflicts**: Check that routes don't conflict

## Still Not Working?

1. Check Vercel function logs in the dashboard
2. Try deploying with `vercel --debug` for more info
3. Make sure you're deploying from the `prompt-middleware` directory

