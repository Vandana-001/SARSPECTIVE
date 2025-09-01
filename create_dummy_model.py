import pickle
import numpy as np

class DummyModel:
    def __init__(self):
        self.classes = ['asthma', 'bronchial', 'copd', 'healthy', 'pneumonia']
    
    def predict(self, X):
        # Always predict "healthy" for testing
        return np.array(['healthy'] * len(X))

# Create and save the model
model = DummyModel()
with open('yamnet_transfer_model.keras', 'wb') as f:
    pickle.dump(model, f)

print("✅ Created dummy model file: yamnet_transfer_model.keras")
