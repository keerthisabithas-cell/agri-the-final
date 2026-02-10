"""
Simple analytics tracking for Flask application
Tracks page views, user actions, and API calls
"""
from datetime import datetime
import json
import os

class Analytics:
    def __init__(self, app=None):
        self.app = app
        if app:
            self.init_app(app)
    
    def init_app(self, app):
        """Initialize analytics with Flask app"""
        app.before_request(self.track_request)
        app.after_request(self.track_response)
    
    def track_request(self):
        """Track incoming requests"""
        from flask import request, g
        g.start_time = datetime.now()
        g.analytics_data = {
            'timestamp': g.start_time.isoformat(),
            'method': request.method,
            'path': request.path,
            'ip': request.remote_addr,
            'user_agent': request.headers.get('User-Agent', ''),
            'referrer': request.referrer
        }
    
    def track_response(self, response):
        """Track response and calculate duration"""
        from flask import g
        if hasattr(g, 'start_time'):
            duration = (datetime.now() - g.start_time).total_seconds()
            g.analytics_data['duration_ms'] = duration * 1000
            g.analytics_data['status_code'] = response.status_code
            
            # Log to console (Vercel will capture this)
            self.log_event(g.analytics_data)
        
        return response
    
    def log_event(self, data):
        """Log analytics event"""
        # In production, this goes to Vercel logs
        # You can also send to external analytics service
        print(f"[ANALYTICS] {json.dumps(data)}")
    
    def track_custom_event(self, event_name, properties=None):
        """Track custom events"""
        event_data = {
            'timestamp': datetime.now().isoformat(),
            'event': event_name,
            'properties': properties or {}
        }
        self.log_event(event_data)

# Global analytics instance
analytics = Analytics()
