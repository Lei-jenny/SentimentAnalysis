#!/usr/bin/env python3
"""
AI Hospitality Sentiment Dashboard - Vercel Compatible Version
"""

import csv
import os
import json
from datetime import datetime
from flask import Flask, render_template_string, jsonify, request
from flask_cors import CORS

app = Flask(__name__)
CORS(app)

# Global variables
reviews_data = []
last_updated = None

def load_real_data():
    """Load real data from CSV file"""
    reviews = []
    
    # For Vercel deployment, we'll use a static CSV file
    csv_file = 'data.csv'
    
    if os.path.exists(csv_file):
        try:
            # Try different encodings
            encodings = ['utf-8', 'latin-1', 'cp1252', 'iso-8859-1']
            
            for encoding in encodings:
                try:
                    temp_reviews = []
                    
                    with open(csv_file, 'r', encoding=encoding) as file:
                        reader = csv.DictReader(file)
                        
                        for row in reader:
                            # Handle different column structures
                            hotel_name = row.get('hotel_name', '') or row.get('Hotel Name', '') or row.get('hotel', '')
                            city = row.get('city', '') or row.get('City', '') or row.get('location', '')
                            review_text = row.get('review_text', '') or row.get('Review Text', '') or row.get('review', '')
                            sentiment = row.get('sentiment', '') or row.get('Sentiment', '') or row.get('sentiment_score', '')
                            rating = row.get('rating', '') or row.get('Rating', '') or row.get('score', '')
                            date = row.get('date', '') or row.get('Date', '') or row.get('review_date', '')
                            categories = row.get('categories', '') or row.get('Categories', '') or row.get('category', '')
                            keywords = row.get('keywords', '') or row.get('Keywords', '') or row.get('keyword', '')
                            
                            # Skip empty rows
                            if not review_text or not hotel_name:
                                continue
                            
                            # Convert rating to float if possible
                            try:
                                rating_float = float(rating) if rating else 0.0
                            except (ValueError, TypeError):
                                rating_float = 0.0
                            
                            # Convert sentiment to float if possible
                            try:
                                sentiment_float = float(sentiment) if sentiment else 0.0
                            except (ValueError, TypeError):
                                sentiment_float = 0.0
                            
                            review = {
                                'hotel_name': hotel_name.strip(),
                                'city': city.strip(),
                                'review_text': review_text.strip(),
                                'sentiment': sentiment_float,
                                'rating': rating_float,
                                'date': date.strip(),
                                'categories': categories.strip(),
                                'keywords': keywords.strip()
                            }
                            
                            temp_reviews.append(review)
                    
                    if temp_reviews:
                        reviews.extend(temp_reviews)
                        print(f"Loaded {len(temp_reviews)} reviews from {csv_file} using {encoding} encoding")
                        break
                        
                except Exception as e:
                    print(f"Failed to load {csv_file} with {encoding} encoding: {str(e)}")
                    continue
            
            if not reviews:
                print(f"Could not load {csv_file} with any encoding")
                
        except Exception as e:
            print(f"Error loading {csv_file}: {str(e)}")
    else:
        print(f"File {csv_file} not found")
    
    return reviews

# Load data on startup
try:
    reviews_data = load_real_data()
    last_updated = datetime.now()
    print(f"Data loaded successfully: {len(reviews_data)} reviews")
except Exception as e:
    print(f"Error loading data: {str(e)}")
    reviews_data = []
    last_updated = datetime.now()

@app.route('/')
def index():
    """Serve the main dashboard"""
    try:
        with open('ai_hospitality_sentiment_dashboard.html', 'r', encoding='utf-8') as f:
            html_content = f.read()
        return html_content
    except Exception as e:
        return f"Error loading dashboard: {str(e)}", 500

@app.route('/api/data')
def api_data():
    """API endpoint for dashboard data"""
    try:
        # Simple data response for testing
        return jsonify({
            'status': 'success',
            'total_reviews': len(reviews_data),
            'message': 'API is working',
            'last_updated': last_updated.isoformat() if last_updated else None
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/test')
def test():
    """Test endpoint"""
    return jsonify({
        'status': 'success',
        'message': 'Vercel deployment is working!',
        'data_count': len(reviews_data)
    })

# Vercel entry point
def handler(request):
    return app(request.environ, lambda *args: None)

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
