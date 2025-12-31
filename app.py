from flask import Flask, render_template, request, flash, redirect, url_for
import requests
import os
from datetime import datetime
import logging

app = Flask(__name__)
app.secret_key = os.urandom(24)  # Required for flash messages

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Weatherstack API settings
API_KEY = "c833d022fc5dd20984546219f5b1b724"  # Updated Weatherstack API key
BASE_URL = "http://api.weatherstack.com/current"

@app.route('/', methods=['GET', 'POST'])
def index():
    weather_data = None
    error = None
    city = None

    if request.method == 'POST':
        city = request.form.get('city')
        
        if not city:
            error = "Please enter a city name."
        else:
            # Format city name - trim spaces and ensure proper format
            city = city.strip()
            
            try:
                # Make API request
                params = {
                    'access_key': API_KEY,
                    'query': city,
                    'units': 'm'  # Use metric units
                }
                
                logger.info(f"Making API request for city: {city}")
                response = requests.get(BASE_URL, params=params, timeout=10)
                
                # Check if request was successful
                if response.status_code == 200:
                    data = response.json()
                    logger.info(f"Received data for {city}: {data}")
                    
                    # Check if error exists in response
                    if 'error' in data:
                        error_code = data['error']['code']
                        error_type = data['error']['type']
                        error_info = data['error']['info']
                        logger.error(f"API error: {error_code} - {error_type}: {error_info}")
                        error = f"Weather service error: {error_info}"
                    else:
                        # Format the data for display
                        weather_data = {
                            'city': data['location']['name'],
                            'country': data['location']['country'],
                            'temperature': data['current']['temperature'],
                            'feels_like': data['current']['feelslike'],
                            'description': data['current']['weather_descriptions'][0] if data['current']['weather_descriptions'] else "Unknown",
                            'icon': data['current']['weather_icons'][0] if data['current']['weather_icons'] else "",
                            'humidity': data['current']['humidity'],
                            'pressure': data['current']['pressure'],
                            'wind_speed': data['current']['wind_speed'],
                            'observation_time': data['current']['observation_time'],
                            'local_time': data['location']['localtime'],
                            'current_time': datetime.now().strftime('%A, %B %d, %Y %H:%M')
                        }
                elif response.status_code == 401:
                    logger.error("API key authentication failed")
                    error = "Weather service authentication failed. Please check the API key."
                elif response.status_code == 404:
                    logger.error(f"City not found: {city}")
                    error = f"Could not find weather data for '{city}'. Please check the spelling and try again."
                elif response.status_code == 429:
                    logger.error("API rate limit exceeded")
                    error = "Weather service request limit exceeded. Please try again later."
                else:
                    logger.error(f"API error: {response.status_code}, {response.text}")
                    error = f"Weather service error (code {response.status_code}). Please try again later."
            
            except requests.exceptions.Timeout:
                logger.error("API request timed out")
                error = "Weather service request timed out. Please try again later."
            except requests.exceptions.ConnectionError:
                logger.error("API connection error")
                error = "Could not connect to weather service. Please check your internet connection."
            except Exception as e:
                logger.error(f"Unexpected error: {str(e)}")
                error = f"An unexpected error occurred: {str(e)}"
    
    return render_template('index.html', weather_data=weather_data, error=error, city=city)

@app.errorhandler(404)
def page_not_found(e):
    return render_template('index.html', error="Page not found"), 404

@app.errorhandler(500)
def internal_server_error(e):
    return render_template('index.html', error="Internal server error. Please try again later."), 500

if __name__ == '__main__':
    # Check if the API key is valid (not a placeholder)
    if API_KEY == "4698bad472b2a278ac6bac3e6385dbf6":
        logger.warning("Warning: You need to replace the API key with your own Weatherstack API key.")
        print("================================================================")
        print("ERROR: You must get your own API key from Weatherstack")
        print("Visit: https://weatherstack.com/signup to register")
        print("Replace 'YOUR_API_KEY_HERE' with your actual API key")
        print("================================================================")
    
    app.run(debug=True)
