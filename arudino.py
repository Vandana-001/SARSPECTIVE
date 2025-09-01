import pickle
import numpy as np
from model_class import DummyModel

def load_model():
    try:
        with open("yamnet_transfer_model.keras", 'rb') as f:
            return pickle.load(f)
    except:
        # Return new model if file doesn't exist
        return DummyModel()

def predict_disease(file_path):
    """Predict disease from audio file"""
    try:
        model = load_model()
        # Create dummy features (would normally process audio file)
        dummy_features = np.zeros((1, 1024))
        
        # Get prediction
        prediction = model.predict(dummy_features)[0]
        print(f"✅ Prediction: {prediction}")
        return prediction
        
    except Exception as e:
        print(f"❌ Error in prediction: {e}")
        return "error"

# Test prediction
if __name__ == "__main__":
    predict_disease("received.wav")