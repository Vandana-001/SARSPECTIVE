from flask import Flask, render_template, request, jsonify
import os
from model_class import DummyModel
import wave

app = Flask(__name__)

@app.route('/')
def home():
    return render_template('index.html')

@app.route('/predict', methods=['POST'])
def predict():
    try:
        if 'audio' not in request.files:
            return jsonify({'error': 'No audio file uploaded'}), 400
        
        file = request.files['audio']
        if file.filename == '':
            return jsonify({'error': 'No selected file'}), 400
            
        # Save uploaded file
        upload_path = os.path.join('received_audio', file.filename)
        os.makedirs('received_audio', exist_ok=True)
        file.save(upload_path)
        
        # Make prediction using dummy model
        model = DummyModel()
        dummy_features = [[0] * 1024]
        result = model.predict(dummy_features)[0]
        
        return jsonify({'prediction': result})
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

app = app

if __name__ == "__main__":
    app.run(debug=True)

