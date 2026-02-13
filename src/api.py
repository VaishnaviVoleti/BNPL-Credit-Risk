from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import joblib
import pandas as pd
import os

# 1. Initialize the App
app = FastAPI(title="BNPL Credit Risk Engine", description="API for predicting loan defaults")

# 2. Define the Paths and Load the Model
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MODEL_PATH = os.path.join(BASE_DIR, "models", "risk_model.pkl")

# Load model globally so it only loads once when the server starts
try:
    model = joblib.load(MODEL_PATH)
    print("Model loaded successfully.")
except Exception as e:
    print(f"Error loading model: {e}")
    model = None

# 3. Define the Input Schema (The Contract)
# This strictly defines what the API expects from the user
class LoanApplication(BaseModel):
    customer_age: int
    annual_income: float
    credit_score: int
    purchase_amount: float
    gender: str             # 'Male', 'Female', 'Non-Binary'
    purchase_category: str  # 'Electronics', 'Fashion', etc.
    bnpl_provider: str      # 'Klarna', 'Afterpay', etc.

# 4. The Prediction Endpoint
@app.post("/predict_risk")
def predict_risk(application: LoanApplication):
    if model is None:
        raise HTTPException(status_code=500, detail="Model is not loaded.")

    # 1. Initialize the features dictionary with ALL 0s
    # These keys MUST match the column names from X_train.columns EXACTLY.
    # We found these in your 'df_final.columns' output earlier.
    features = {
        'customer_age': application.customer_age,
        'annual_income': application.annual_income,
        'credit_score': application.credit_score,
        'purchase_amount': application.purchase_amount,
        
        # Categorical Columns (Initialized to 0)
        'gender_Male': 0,
        'gender_Non-Binary': 0,
        
        'purchase_category_Electronics': 0,
        'purchase_category_Fashion': 0,
        'purchase_category_Groceries': 0,
        'purchase_category_Home & Furniture': 0, # Ensure the space matches your data
        'purchase_category_Travel': 0,
        
        'bnpl_provider_Afterpay': 0,
        'bnpl_provider_Klarna': 0,
        'bnpl_provider_Sezzle': 0
    }

    # 2. Manual "One-Hot Encoding" (The Translator)
    
    # Handle Gender
    if application.gender == "Male":
        features['gender_Male'] = 1
    elif application.gender == "Non-Binary":
        features['gender_Non-Binary'] = 1
    # If "Female", both remain 0 (This is the 'drop_first' logic)

    # Handle Category
    # We construct the key (e.g., 'purchase_category_Electronics') and check if it exists
    cat_key = f"purchase_category_{application.purchase_category}"
    if cat_key in features:
        features[cat_key] = 1
    
    # Handle Provider
    prov_key = f"bnpl_provider_{application.bnpl_provider}"
    if prov_key in features:
        features[prov_key] = 1

    # 3. Convert to DataFrame
    # The model expects a DataFrame, not a dict
    df_input = pd.DataFrame([features])

    # 4. Predict
    # .predict() returns [0] or [1]
    # .predict_proba() returns [[prob_0, prob_1]] -> We want prob_1 (Risk Probability)
    try:
        prediction = int(model.predict(df_input)[0])
        risk_probability = float(model.predict_proba(df_input)[0][1])
        
        # Business Logic: Return a clear status
        status = "REJECT" if prediction == 1 else "APPROVE"
        
        return {
            "status": status,
            "risk_score": round(risk_probability, 2), # 0.85 = 85% Risk
            "explanation": f"Customer has a {round(risk_probability*100)}% probability of default."
        }
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Prediction Error: {str(e)}")

# 5. Health Check Endpoint
@app.get("/")
def health_check():
    return {"status": "API is running. Model is loaded."}