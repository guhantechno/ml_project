import numpy as np
import pandas as pd
from typing import List, Tuple
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import Pipeline
from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import OneHotEncoder, StandardScaler

# Hardcoded keyword mapping for fallback/initial boot
DEFAULT_KEYWORDS = {
    "waste": ["fine", "penalty", "lost", "unused", "impulse", "junk", "gamble", "bet", "lotto", "waste", "expired"],
    "need": ["groceries", "milk", "vegetables", "medicine", "rent", "petrol", "electricity", "water", "wifi", "service", "hospital", "doctor", "insurance"],
    "want": ["netflix", "spotify", "restaurant", "cafe", "movie", "picnic", "game", "clothes", "gadget", "party", "gift", "gym", "travel"]
}

class ExpenseClassifier:
    def __init__(self):
        # We define a scikit-learn Pipeline with text vectorization and categorical encoding.
        # It takes input columns: 'title', 'category_name', 'amount'
        preprocessor = ColumnTransformer(
            transformers=[
                ('text', TfidfVectorizer(max_features=100), 'title'),
                ('cat', OneHotEncoder(handle_unknown='ignore'), ['category_name']),
                ('num', StandardScaler(), ['amount'])
            ])
        
        self.pipeline = Pipeline(steps=[
            ('preprocessor', preprocessor),
            ('classifier', LogisticRegression(max_iter=500, C=1.0))
        ])
        self.is_trained = False

    def rule_based_classify(self, title: str, category_name: str, amount: float) -> str:
        """Fallback rule-based classification based on keywords and category type."""
        title_lower = title.lower()
        cat_lower = category_name.lower()
        
        # Check explicit waste keywords first
        if any(w in title_lower for w in DEFAULT_KEYWORDS["waste"]):
            return "Waste"
            
        # Check standard categories
        if cat_lower in ["groceries", "food", "petrol", "medical", "bike service", "rent", "utilities", "electricity"]:
            return "Need"
        elif cat_lower in ["shopping", "picnic", "subscriptions", "gym", "clothes", "travel", "entertainment"]:
            # If the amount is excessively large for a discretionary category, it might represent a potential waste/impulse, but default to Want
            return "Want"
            
        # Keyword checks in the title
        if any(n in title_lower for n in DEFAULT_KEYWORDS["need"]):
            return "Need"
        if any(w in title_lower for w in DEFAULT_KEYWORDS["want"]):
            return "Want"
        if any(ws in title_lower for ws in DEFAULT_KEYWORDS["waste"]):
            return "Waste"
            
        return "Want"  # Default fallback

    def train(self, expenses: List[dict]):
        """Fits the ML model using historical expenses."""
        if len(expenses) < 10:
            # Not enough data to train a reliable model, stick with rule-based
            self.is_trained = False
            return
            
        df = pd.DataFrame(expenses)
        X = df[['title', 'category_name', 'amount']]
        y = df['classification']
        
        # Verify if we have at least 2 distinct classes in y
        if len(np.unique(y)) < 2:
            self.is_trained = False
            return
            
        try:
            self.pipeline.fit(X, y)
            self.is_trained = True
        except Exception as e:
            print(f"Error training expense classifier: {e}")
            self.is_trained = False

    def predict(self, title: str, category_name: str, amount: float) -> str:
        """Classifies a new expense, combining ML (if trained) and Rule-based logic."""
        if not self.is_trained:
            return self.rule_based_classify(title, category_name, amount)
            
        try:
            single_df = pd.DataFrame([{
                'title': title,
                'category_name': category_name,
                'amount': amount
            }])
            prediction = self.pipeline.predict(single_df)[0]
            return prediction
        except Exception:
            return self.rule_based_classify(title, category_name, amount)

# Global singleton instance for easy import
classifier_instance = ExpenseClassifier()
