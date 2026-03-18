from transformers import AutoTokenizer, AutoModelForSequenceClassification
import torch

# Load the model and tokenizer from the current directory
model_path = r"c:\Users\hp\Videos\fyp\psychi model\zip\saved_model_roberta_accuracy"
print("Loading model and tokenizer...")
tokenizer = AutoTokenizer.from_pretrained(model_path)
model = AutoModelForSequenceClassification.from_pretrained(model_path)
print("Model loaded successfully!")

# Labels mapping
labels = {0: "minimum", 1: "mild", 2: "moderate", 3: "severe"}

def classify_text(text):
    """Classify a single text input"""
    # Tokenize
    inputs = tokenizer(text, return_tensors="pt", truncation=True, max_length=512, padding=True)
    
    # Run inference
    with torch.no_grad():
        outputs = model(**inputs)
    
    # Get predictions
    predictions = torch.nn.functional.softmax(outputs.logits, dim=-1)
    predicted_class = torch.argmax(predictions, dim=-1).item()
    confidence = predictions[0][predicted_class].item()
    
    return {
        "text": text,
        "predicted_class": labels[predicted_class],
        "confidence": f"{confidence:.2%}",
        "all_scores": {labels[i]: f"{predictions[0][i].item():.2%}" for i in range(4)}
    }

# Example usage
if __name__ == "__main__":
    # Example texts - replace with your own
    test_texts = [
        "I feel really happy and content with my life.",
        "I'm feeling a bit anxious about upcoming events.",
        "I can't concentrate and feel very worried all the time.",
        "I feel completely overwhelmed and unable to cope."
    ]
    
    print("\n" + "="*60)
    print("Running Model Predictions")
    print("="*60 + "\n")
    
    for text in test_texts:
        result = classify_text(text)
        print(f"Text: {result['text']}")
        print(f"Prediction: {result['predicted_class']} (confidence: {result['confidence']})")
        print(f"All scores: {result['all_scores']}")
        print("-" * 60 + "\n")
    
    # Interactive mode
    print("\nEnter your own text to classify (or 'quit' to exit):")
    while True:
        user_input = input("\n> ")
        if user_input.lower() in ['quit', 'exit', 'q']:
            break
        if user_input.strip():
            result = classify_text(user_input)
            print(f"\nPrediction: {result['predicted_class']} (confidence: {result['confidence']})")
            print(f"All scores: {result['all_scores']}")
