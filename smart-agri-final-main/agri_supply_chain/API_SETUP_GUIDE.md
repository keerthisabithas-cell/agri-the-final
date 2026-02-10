# API Setup Guide

This guide will help you configure the API keys for the AgriChain Intelligence platform.

## ✅ Completed: Google Maps API

The Google Maps API has been successfully integrated into the application.

**API Key:** `AIzaSyBcs7i8wWajgphPXMd5iBf_zq2NZ5KSGrQ`

**Location:** The API key is configured in:
- [`templates/farmer.html`](templates/farmer.html) (line 10)
- [`.env`](.env) file (for reference)

**Features Enabled:**
- Interactive market distance maps
- Route visualization to nearest markets
- Color-coded market markers based on profitability scores
- Farmer location markers
- Auto-fitting map bounds

---

## 🔧 To Configure: OpenWeather API

The application is ready to use the OpenWeather API for live weather data, but you need to add your API key.

### Step 1: Get Your OpenWeather API Key

1. Visit [OpenWeatherMap](https://openweathermap.org/api)
2. Sign up for a free account
3. Navigate to "API keys" section
4. Copy your API key

### Step 2: Add the API Key to .env File

Open the [`.env`](.env) file and replace `your_openweather_api_key_here` with your actual API key:

```env
OPENWEATHER_API_KEY=your_actual_api_key_here
```

### Step 3: Install Dependencies

Run the following command to install the required packages:

```bash
pip install -r requirements.txt
```

This will install `python-dotenv` which loads the environment variables from the `.env` file.

### Step 4: Restart the Application

After adding the API key, restart your Flask application:

```bash
python app.py
```

### API Usage in the Application

The OpenWeather API is used in the following locations:

1. **Live Weather Box** ([`templates/farmer.html`](templates/farmer.html) line 622-630)
   - Shows current temperature
   - Displays weather description
   - Updates in real-time based on farmer's location

2. **Weather Function** ([`app.py`](app.py) line 212-238)
   - Fetches weather data using coordinates (latitude, longitude)
   - API URL format: `https://api.openweathermap.org/data/2.5/weather?lat={lat}&lon={lon}&appid={API_KEY}&units=metric`
   - Returns temperature, humidity, wind speed, and weather description

### What Happens Without the API Key?

If the OpenWeather API key is not configured:
- The "Live Weather" box will show "Not available"
- A message will display: "Set OPENWEATHER_API_KEY"
- All other features will continue to work normally

---

## 📊 Optional: Data.gov.in API (for Live Mandi Prices)

If you want to enable live mandi price data, you can also configure:

```env
DATAGOVIN_API_KEY=your_datagovin_api_key_here
AGMARKNET_RESOURCE_ID=your_resource_id_here
```

Get these from [data.gov.in](https://data.gov.in/)

---

## 🚀 Deployment Notes

### For Local Development
- The [`.env`](.env) file will be automatically loaded by `python-dotenv`
- Make sure `.env` is in your `.gitignore` to keep API keys secure

### For Vercel Deployment
- Add environment variables in Vercel dashboard:
  - Go to Project Settings → Environment Variables
  - Add `OPENWEATHER_API_KEY` with your API key
  - Add `GOOGLE_MAPS_API_KEY` (already configured in code)

### For Other Hosting Platforms
- Set environment variables through your hosting platform's dashboard
- Or use the `.env` file if supported

---

## 🔒 Security Best Practices

1. **Never commit API keys to Git**
   - The `.env` file should be in `.gitignore`
   - Use environment variables for production

2. **Restrict API Key Usage**
   - For Google Maps: Restrict to your domain in Google Cloud Console
   - For OpenWeather: Monitor usage to stay within free tier limits

3. **Rotate Keys Regularly**
   - Change API keys periodically
   - Revoke old keys after rotation

---

## ✅ Verification

To verify your API keys are working:

1. **Google Maps**: Check if maps display correctly on the farmer dashboard
2. **OpenWeather**: Check if the "Live Weather" box shows temperature and weather data
3. **Console Logs**: Check browser console for any API errors

---

## 📞 Support

If you encounter any issues:
- Check that the API key is correctly copied (no extra spaces)
- Verify the API key is active in the provider's dashboard
- Check API usage limits haven't been exceeded
- Review browser console for specific error messages
