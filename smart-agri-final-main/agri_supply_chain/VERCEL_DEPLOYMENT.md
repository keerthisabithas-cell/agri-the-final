# Vercel Deployment Guide

## Files Modified for Vercel

1. **`api/index.py`** - Serverless function entry point
2. **`vercel.json`** - Vercel configuration
3. **`.vercelignore`** - Files to exclude from deployment
4. **`app.py`** - Modified to handle serverless database initialization
5. **`requirements.txt`** - Python dependencies

## Deployment Steps

### Option 1: Deploy via Vercel Dashboard

1. **Push your code to GitHub/GitLab/Bitbucket**
   ```bash
   git add .
   git commit -m "Configure for Vercel deployment"
   git push origin main
   ```

2. **Go to [Vercel Dashboard](https://vercel.com/dashboard)**

3. **Click "Add New Project"**

4. **Import your repository**

5. **Configure Project:**
   - Framework Preset: **Other**
   - Root Directory: **.**
   - Build Command: (leave empty)
   - Output Directory: (leave empty)

6. **Add Environment Variables (Optional):**
   - `SECRET_KEY` - Your Flask secret key
   - `OPENWEATHER_API_KEY` - For weather features
   - `DATAGOVIN_API_KEY` - For mandi price data
   - `AGMARKNET_RESOURCE_ID` - For mandi price data

7. **Click "Deploy"**

### Option 2: Deploy via Vercel CLI

1. **Install Vercel CLI:**
   ```bash
   npm install -g vercel
   ```

2. **Login to Vercel:**
   ```bash
   vercel login
   ```

3. **Deploy:**
   ```bash
   vercel
   ```

4. **For production deployment:**
   ```bash
   vercel --prod
   ```

## Important Notes

### Database Limitations

⚠️ **SQLite on Vercel has limitations:**
- Vercel uses serverless functions that are stateless
- Database is stored in `/tmp` which is ephemeral
- Data will be lost between deployments and after inactivity
- Each serverless function instance has its own `/tmp` directory

### Recommended Solutions:

1. **Use PostgreSQL (Recommended):**
   - Sign up for [Vercel Postgres](https://vercel.com/docs/storage/vercel-postgres)
   - Or use [Supabase](https://supabase.com/) (free tier available)
   - Or use [Neon](https://neon.tech/) (free tier available)

2. **Use MongoDB:**
   - [MongoDB Atlas](https://www.mongodb.com/cloud/atlas) (free tier available)

3. **Keep SQLite for testing only:**
   - Current setup works but data is temporary
   - Good for demos and testing

## Testing Locally

Before deploying, test locally:

```bash
# Install dependencies
pip install -r requirements.txt

# Run locally
python app.py
```

Visit: http://localhost:5000

## Vercel Deployment URL

After deployment, your app will be available at:
- `https://your-project-name.vercel.app`

## Troubleshooting

### Issue: Database not persisting
**Solution:** Use an external database service (PostgreSQL, MongoDB)

### Issue: Import errors
**Solution:** Ensure all dependencies are in `requirements.txt`

### Issue: Static files not loading
**Solution:** Vercel automatically serves the `static/` folder

### Issue: Templates not found
**Solution:** Vercel automatically includes the `templates/` folder

## Environment Variables

Set these in Vercel Dashboard → Project Settings → Environment Variables:

```
SECRET_KEY=your-secret-key-here
OPENWEATHER_API_KEY=your-api-key (optional)
DATAGOVIN_API_KEY=your-api-key (optional)
AGMARKNET_RESOURCE_ID=your-resource-id (optional)
```

## Monitoring

- View logs in Vercel Dashboard → Your Project → Deployments → Click deployment → Runtime Logs
- Monitor function execution time and errors

## Cost

- Vercel Free Tier includes:
  - 100 GB bandwidth
  - Unlimited deployments
  - Serverless function execution limits
  
For production apps with high traffic, consider upgrading to Pro plan.
