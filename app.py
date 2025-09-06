from flask import Flask, request, jsonify, render_template
import analysis
import json

app = Flask(__name__)

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/analyze')
def analyze_location():
    lat = float(request.args.get('lat'))
    lng = float(request.args.get('lng'))
    restaurant_type = request.args.get('type', 'casual')
    
    try:
        result = analysis.analyze_location(lat, lng, restaurant_type)
        return jsonify(result)
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/health')
def health():
    return {'status': 'ok', 'data_loaded': analysis.data_ready()}

if __name__ == '__main__':
    print("Loading restaurant data...")
    analysis.initialize_data()
    print("Starting server at http://localhost:5000")
    app.run(debug=True, port=5000)