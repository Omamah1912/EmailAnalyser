import json
import pandas as pd
from sklearn.feature_extraction.text import CountVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score
import joblib
import os

def train_and_save_models():
    # 1. Load the dataset
    print("Loading dataset...")
    try:
        with open('dataset.json', 'r') as f:
            data = json.load(f)
        df = pd.DataFrame(data)
        print(f"Loaded {len(df)} examples.")
    except FileNotFoundError:
        print("Error: dataset.json not found!")
        return

    # 2. Preprocess: Convert text to numbers (Vectorization)
    print("\nVectorizing text...")
    # we use CountVectorizer to turn words into features (0 or 1)
    vectorizer = CountVectorizer(stop_words='english', lowercase=True)
    X = vectorizer.fit_transform(df['text'])
    
    # Save the vectorizer so we can process new user input the same way
    if not os.path.exists('models'):
        os.makedirs('models')
    
    joblib.dump(vectorizer, 'models/vectorizer.pkl')
    print("Vectorizer saved to models/vectorizer.pkl")

    # 3. Train a Classifier for EACH label
    # We have 5 targets: greeting, explicit_request, context, sender_identity, closing
    target_columns = ['greeting', 'explicit_request', 'context', 'sender_identity', 'closing']
    
    print("\nTraining models...")
    for target in target_columns:
        y = df[target]
        
        # Initialize and train Logistic Regression
        model = LogisticRegression()
        model.fit(X, y)
        
        # Evaluate (simple check on training data since dataset is small)
        predictions = model.predict(X)
        acc = accuracy_score(y, predictions)
        print(f"  - Model for '{target}': Accuracy = {acc:.2f}")
        
        # Save the trained model
        model_path = f'models/model_{target}.pkl'
        joblib.dump(model, model_path)
    
    print("\nAll models trained and saved successfully!")
    print("You can now build the GUI to load these models.")

if __name__ == "__main__":
    train_and_save_models()
