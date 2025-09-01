import numpy as np

class DummyModel:
    def __init__(self):
        self.classes = ['asthma', 'bronchial', 'copd', 'healthy', 'pneumonia']
    
    def predict(self, X):
        # Always predict "healthy" for testing
        return ['healthy'] * len(X)