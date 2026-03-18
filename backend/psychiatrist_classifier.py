from transformers import AutoTokenizer, AutoModelForSequenceClassification
import torch
import os

class PsychiatristClassifier:
    def __init__(self):
        model_path = os.path.join(os.path.dirname(__file__), "psychi_classify_model")
        print(f"Loading psychiatrist classification model from {model_path}...")
        
        self.tokenizer = AutoTokenizer.from_pretrained(model_path)
        self.model = AutoModelForSequenceClassification.from_pretrained(model_path)
        self.labels = {0: "minimum", 1: "mild", 2: "moderate", 3: "severe"}
        
        print("Psychiatrist classification model loaded successfully")
    
    def classify(self, text: str):
        inputs = self.tokenizer(
            text, 
            return_tensors="pt", 
            truncation=True, 
            max_length=512, 
            padding=True
        )
        
        with torch.no_grad():
            outputs = self.model(**inputs)
        
        predictions = torch.nn.functional.softmax(outputs.logits, dim=-1)
        predicted_class = torch.argmax(predictions, dim=-1).item()
        confidence = predictions[0][predicted_class].item()
        
        return {
            "classification": self.labels[predicted_class],
            "confidence": round(confidence, 4),
            "all_scores": {
                self.labels[i]: round(predictions[0][i].item(), 4) 
                for i in range(4)
            }
        }

# Global instance
classifier_instance = None

def get_classifier():
    global classifier_instance
    if classifier_instance is None:
        classifier_instance = PsychiatristClassifier()
    return classifier_instance
