from flask import Flask, render_template, request, jsonify
import pandas as pd
import folium
from geopy.geocoders import Nominatim

app = Flask(__name__)

# Initialize geocoder
geolocator = Nominatim(user_agent="geoapiExercises")

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/upload', methods=['POST'])
def upload_file():
    if 'file' not in request.files:
        return jsonify({'error': 'No file part'}), 400

    file = request.files['file']
    if file.filename == '':
        return jsonify({'error': 'No selected file'}), 400

    if file and allowed_file(file.filename):
        try:
            # Load the Excel file into a pandas DataFrame
            df = pd.read_excel(file)

            # Check and print columns to ensure the correct column names are used
            print("Columns in the uploaded file:", df.columns)

            # Check if 'location' column exists
            if 'location' not in df.columns:
                return jsonify({'error': "'location' column not found in the file"}), 400

            # Initialize a map centered on a default location
            m = folium.Map(location=[13.0827, 80.2707], zoom_start=12)

            # Iterate through the rows of the DataFrame
            for index, row in df.iterrows():
                location = row.get('location', 'Unknown Location')
                
                # Geocode the location to get latitude and longitude
                location_data = geolocator.geocode(location)
                if location_data:
                    lat, lon = location_data.latitude, location_data.longitude
                    folium.Marker([lat, lon], popup=f'Location: {location}').add_to(m)

            # Save the map as an HTML file
            map_html = 'templates/map.html'
            m.save(map_html)

            # Render the map in the browser
            return render_template('map.html')

        except Exception as e:
            return jsonify({'error': str(e)}), 500

    return jsonify({'error': 'Invalid file format'}), 400

def allowed_file(filename):
    allowed_extensions = {'xls', 'xlsx'}
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in allowed_extensions

if __name__ == '__main__':
    app.run(debug=True)
