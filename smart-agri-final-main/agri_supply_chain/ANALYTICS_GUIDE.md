# Analytics Guide for Flask on Vercel

## Important Note

`@vercel/analytics` is for **Next.js/React** applications only. Since your app is **Flask (Python)**, I've created a Python-based analytics solution.

## What I've Added

### 1. [`analytics.py`](analytics.py) - Python Analytics Module
Tracks:
- Page views
- API calls
- Response times
- User agents
- IP addresses
- HTTP status codes

### 2. Integration in [`app.py`](app.py)
Analytics is automatically initialized and tracks all requests.

## How It Works

### Automatic Tracking
Every request is automatically logged:
```json
{
  "timestamp": "2026-02-06T15:48:00",
  "method": "GET",
  "path": "/farmer",
  "ip": "192.168.1.1",
  "user_agent": "Mozilla/5.0...",
  "duration_ms": 45.2,
  "status_code": 200
}
```

### View Analytics in Vercel

1. **Go to Vercel Dashboard**
2. **Click your project** → **Deployments**
3. **Click a deployment** → **Runtime Logs**
4. **Search for** `[ANALYTICS]`

All analytics events are logged and visible in Vercel's logging system.

## Custom Event Tracking

Add custom tracking in your routes:

```python
from analytics import analytics

@app.route('/farmer')
def farmer():
    # Track custom event
    analytics.track_custom_event('farmer_dashboard_view', {
        'user_id': session.get('user_id'),
        'role': 'farmer'
    })
    return render_template('farmer.html')
```

## Advanced Analytics Options

### Option 1: Vercel Web Analytics (Recommended)

For visual analytics dashboard:

1. **Go to Vercel Dashboard** → Your Project
2. **Click "Analytics" tab**
3. **Enable Web Analytics**
4. **Add tracking script to templates**

Add to [`templates/base.html`](templates/) or each template:
```html
<script defer src="https://va.vercel-scripts.com/v1/script.debug.js"></script>
```

**Benefits:**
- Visual dashboard
- Page views
- Unique visitors
- Geographic data
- Device/browser stats
- **Free tier:** 100k events/month

### Option 2: Google Analytics

Add to your templates:
```html
<!-- Google Analytics -->
<script async src="https://www.googletagmanager.com/gtag/js?id=G-XXXXXXXXXX"></script>
<script>
  window.dataLayer = window.dataLayer || [];
  function gtag(){dataLayer.push(arguments);}
  gtag('js', new Date());
  gtag('config', 'G-XXXXXXXXXX');
</script>
```

### Option 3: PostHog (Open Source)

For advanced analytics:
```bash
pip install posthog
```

```python
import posthog
posthog.api_key = 'your-api-key'
posthog.capture('user_id', 'event_name')
```

### Option 4: Mixpanel

For user behavior tracking:
```bash
pip install mixpanel
```

## Current Setup Benefits

✅ **Zero cost** - Uses Vercel's built-in logging
✅ **No external dependencies** - Pure Python
✅ **Automatic tracking** - No code changes needed
✅ **Vercel integration** - View in dashboard
✅ **Privacy-friendly** - Data stays in your logs

## Viewing Your Analytics

### In Vercel Dashboard:

1. **Real-time logs:**
   - Project → Deployments → Select deployment → Runtime Logs

2. **Search and filter:**
   - Search: `[ANALYTICS]`
   - Filter by status code, path, etc.

3. **Download logs:**
   - Export for analysis in Excel/Python

### Example Queries:

**Most visited pages:**
```bash
grep "[ANALYTICS]" logs.txt | jq '.path' | sort | uniq -c | sort -rn
```

**Average response time:**
```bash
grep "[ANALYTICS]" logs.txt | jq '.duration_ms' | awk '{sum+=$1; count++} END {print sum/count}'
```

**Error rate:**
```bash
grep "[ANALYTICS]" logs.txt | jq 'select(.status_code >= 400)' | wc -l
```

## Upgrade to Vercel Web Analytics

For visual dashboard (recommended for production):

1. **Enable in Vercel Dashboard:**
   - Project Settings → Analytics → Enable

2. **Add to your base template:**
   ```html
   <!DOCTYPE html>
   <html>
   <head>
       <title>Agri Supply Chain</title>
       <!-- Vercel Analytics -->
       <script defer src="https://va.vercel-scripts.com/v1/script.debug.js"></script>
   </head>
   <body>
       {% block content %}{% endblock %}
   </body>
   </html>
   ```

3. **View analytics:**
   - Vercel Dashboard → Your Project → Analytics tab

## Metrics You Can Track

### Automatic (Current Setup):
- ✅ Page views
- ✅ API calls
- ✅ Response times
- ✅ Error rates
- ✅ User agents
- ✅ Geographic data (from IP)

### With Vercel Web Analytics:
- ✅ Unique visitors
- ✅ Page views over time
- ✅ Top pages
- ✅ Referrers
- ✅ Devices/browsers
- ✅ Geographic distribution

### With Custom Events:
- ✅ User actions (crop listings, orders)
- ✅ Feature usage
- ✅ Conversion tracking
- ✅ User journeys

## Cost Comparison

| Solution | Cost | Features |
|----------|------|----------|
| **Current (Logs)** | Free | Basic tracking, Vercel logs |
| **Vercel Web Analytics** | Free (100k events) | Visual dashboard, real-time |
| **Google Analytics** | Free | Advanced features, unlimited |
| **PostHog** | Free (1M events) | Product analytics, self-hosted option |
| **Mixpanel** | Free (100k users) | User behavior, funnels |

## Recommendation

1. **Start with current setup** - Already integrated, zero cost
2. **Add Vercel Web Analytics** - For visual dashboard (free tier)
3. **Consider Google Analytics** - If you need advanced features
4. **Use PostHog/Mixpanel** - For product analytics and user behavior

## Next Steps

1. **Deploy your updated code:**
   ```bash
   git add analytics.py app.py
   git commit -m "Add analytics tracking"
   git push origin main
   ```

2. **View logs in Vercel:**
   - Dashboard → Deployments → Runtime Logs
   - Search for `[ANALYTICS]`

3. **Enable Vercel Web Analytics (optional):**
   - Project Settings → Analytics → Enable
   - Add script to templates

Your Flask app now has comprehensive analytics tracking that works perfectly with Vercel!
