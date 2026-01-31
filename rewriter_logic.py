import joblib
import os
import random
import re

class EmailRewriter:
    def __init__(self, models_dir='models'):
        self.models_dir = models_dir
        self.vectorizer = None
        self.models = {}
        self.targets = ['greeting', 'explicit_request', 'context', 'sender_identity', 'closing']
        self.load_models()

        # --- Dictionaries ---
        self.substitutions_formal = {
            "do this": "kindly attend to this matter",
            "asap": "at your earliest convenience",
            "tell me": "please inform me",
            "check this": "please review this",
            "fix": "resolve",
            "thanks": "thank you",
            "i want": "I would like to request",
            "can you": "would you be able to",
            "urgent": "time-sensitive",
            "let me know": "please keep me updated",
            "bad": "unfavorable",
            "waiting": "awaiting your response",
            "give me": "please provide me with",
            "call me": "please contact me via telephone",
            "help": "assistance",
            "sorry": "please accept my apologies",
            "but": "however,",
            "i need": "I require",
            "got it": "acknowledged",
            "bye": "farewell"
        }

        self.substitutions_friendly = {
            "do this": "can you help with this?",
            "asap": "whenever you have a moment",
            "tell me": "let me know",
            "check this": "take a look at this",
            "fix": "fix",
            "thanks": "thanks so much!",
            "i want": "I'd love to get",
            "can you": "can you",
            "urgent": "pretty important",
            "let me know": "hit me up",
            "i need": "I'm looking for",
            "regards": "Best,",
            "sincerely": "Cheers,",
            "call me": "give me a ring",
            "sorry": "my bad"
        }
        
        self.substitutions_concise = {
            "do this": "action required:",
            "asap": "immediately",
            "tell me": "report:",
            "check this": "review:",
            "fix": "fix",
            "i want": "requesting",
            "can you": "please",
            "let me know": "update me",
            "give me": "provide",
            "sorry": "apologies"
        }

    def load_models(self):
        """Loads the saved vectorizer and logistic regression models."""
        try:
            self.vectorizer = joblib.load(os.path.join(self.models_dir, 'vectorizer.pkl'))
            for target in self.targets:
                self.models[target] = joblib.load(os.path.join(self.models_dir, f'model_{target}.pkl'))
            print("Models loaded successfully.")
        except Exception as e:
            print(f"Error loading models: {e}")

    def analyze(self, text):
        """
        Analyzes the text and returns a dictionary of predictions AND probabilities.
        Includes a Rule-Based Fallback because the ML model has a small vocab.
        """
        if not self.vectorizer or not self.models:
            return {t: {'prediction': -1, 'confidence': 0.0} for t in self.targets}

        # Transform input text to numbers
        X_input = self.vectorizer.transform([text])
        lower_text = text.lower()
        
        results = {}
        for target, model in self.models.items():
            prediction = model.predict(X_input)[0]
            probs = model.predict_proba(X_input)[0]
            prob_present = probs[1]
            
            # --- Rule-Based Override (Hybrid Logic - Strict) ---
            # The ML model is overfitted on small data (e.g. thinking "do" is a greeting).
            # We must use strict keyword checking for structural elements.
            
            # Keywords List
            greeting_kws = ['hi', 'hello', 'dear', 'hey', 'greetings', 'good morning', 'good afternoon', 'good evening', 'respected', 'to whom']
            closing_kws = ['regards', 'sincerely', 'cheers', 'best', 'thanks', 'thank you', 'yours', 'bye', 'talk soon', 'later', 'warmly', 'respectfully']
            req_kws = ['request', 'need', 'please', 'could you', 'would you', 'can you', 'kindly', 'i want']

            # Greetings: Force logic
            if target == 'greeting':
                # Check start of string more loosely
                has_kw = any(lower_text.strip().startswith(kw) for kw in greeting_kws)
                if has_kw:
                    prediction, prob_present = 1, 0.99
                else:
                    prediction, prob_present = 0, 0.05
            
            # Closings: Force logic
            elif target == 'closing':
                has_kw = any(kw in lower_text for kw in closing_kws)
                if has_kw:
                    prediction, prob_present = 1, 0.99
                else:
                    prediction, prob_present = 0, 0.05

            # Explicit Request: Trust ML but boost if keyword found
            elif target == 'explicit_request':
                has_kw = any(kw in lower_text for kw in req_kws)
                if has_kw:
                     prediction, prob_present = 1, 0.90
            
            # Context/Identity: Keep ML or simple checks
            elif target == 'sender_identity':
                # Heuristic: Name usually at the very end?? Hard to say without NER. 
                # Trust ML for now, or check for brackets []
                pass

            results[target] = {
                'prediction': int(prediction),
                'confidence': round(prob_present, 2)
            }
        
        return results

    def rewrite(self, text, analysis_results, tone='Formal'):
        """
        Takes the original text and the analysis results, and applies changes based on Tone.
        """
        rewritten_text = text.strip()
        
        # Select Dictionary
        if tone == 'Friendly':
            subs = self.substitutions_friendly
        elif tone == 'Concise':
            subs = self.substitutions_concise
        else: # Default Formal
            subs = self.substitutions_formal

        # 1. Apply Context Substitutions
        formatted_body = rewritten_text
        lower_body = formatted_body.lower()
        
        for informal, replacement in subs.items():
            if informal in lower_body:
                pattern = re.compile(re.escape(informal), re.IGNORECASE)
                formatted_body = pattern.sub(replacement, formatted_body)
        
        rewritten_text = formatted_body

        # 2. Structural Changes (Greeting/Closing)
        needs_greeting = analysis_results.get('greeting', {}).get('prediction') == 0
        needs_closing = analysis_results.get('closing', {}).get('prediction') == 0
        needs_identity = analysis_results.get('sender_identity', {}).get('prediction') == 0

        # Anti-Duplication Checks
        # We manually check the text AGAIN to be absolutely sure we don't double add.
        # This covers cases where 'analyze' might have missed it (e.g. rare typo) but we want to be conservative.
        
        current_lower = rewritten_text.lower().strip()
        
        # Check Greeting Presence
        greeting_markers = ["hi", "hello", "dear", "hey", "good morning", "good afternoon", "respected"]
        has_existing_greeting = any(current_lower.startswith(x) for x in greeting_markers)

        # Check Closing Presence (look at the last few words)
        closing_markers = ["regards", "sincerely", "cheers", "best", "thanks", "thank you", "yours", "bye"]
        # We check if any closing marker is in the last 50 chars 
        has_existing_closing = any(m in current_lower[-50:] for m in closing_markers) if len(current_lower) > 5 else False


        if tone == 'Concise':
             # Concise: Add simple "Hi," only if absolutely nothing is there.
             if needs_greeting and not has_existing_greeting:
                 rewritten_text = "Hi,\n" + rewritten_text
             # Concise: Add "Best," if closing missed
             if needs_closing and not has_existing_closing:
                 rewritten_text += "\n\nBest,"
        
        elif tone == 'Friendly':
            if needs_greeting and not has_existing_greeting:
                rewritten_text = "Hi there,\n\n" + rewritten_text
            if needs_closing and not has_existing_closing:
                rewritten_text += "\n\nCheers,"
                if needs_identity:
                    rewritten_text += "\n[Your Name]"
        
        else: # Formal
            if needs_greeting and not has_existing_greeting:
                rewritten_text = "Dear Sir/Madam,\n\n" + rewritten_text
            if needs_closing and not has_existing_closing:
                rewritten_text += "\n\nBest Regards,"
                if needs_identity:
                     rewritten_text += "\n[Your Name]"
        
        # Fallback for identity
        if needs_identity and not needs_closing and not has_existing_closing and tone != 'Concise':
             if not rewritten_text.strip().endswith("]"):
                 rewritten_text += "\n[Your Name]"

        return rewritten_text

if __name__ == "__main__":
    # Test
    rewriter = EmailRewriter()
    sample = "do this task asap"
    print(f"Original: {sample}")
    
    # Test Formal
    analysis = rewriter.analyze(sample)
    print(f"Analysis: {analysis}")
    print(f"Rewritten (Formal): {rewriter.rewrite(sample, analysis, 'Formal')}")
    print(f"Rewritten (Friendly): {rewriter.rewrite(sample, analysis, 'Friendly')}")
