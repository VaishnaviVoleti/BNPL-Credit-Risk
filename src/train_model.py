import pandas as pd
import sqlite3
import os
from sklearn.model_selection import train_test_split
from xgboost import XGBClassifier
from sklearn.metrics import classification_report, confusion_matrix
from imblearn.over_sampling import SMOTE
import joblib

# Setup Paths
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB_PATH = os.path.join(BASE_DIR, "database", "bnpl_banking.db")

def load_and_clean_data():
    """
    Loads data from the SQL database, performs cleaning and prepares features.
    """
    print("Connecting to database and loading data...")
    conn = sqlite3.connect(DB_PATH)
    df = pd.read_sql("Select * from transactions",conn)
    conn.close()
    
    # 1. Check for duplicates based on all columns 
    duplicates = df.duplicated().sum()
    print(f"Data Quality Check: Found {duplicates} duplicate rows.")
    if duplicates > 0:
        #df = df.drop_duplicates()
        pass

    # 2 Check for Nulls
    null_counts = df.isnull().sum().sum()
    print(f"Data Quality Check: Found {null_counts} null values in the dataset.")
    if null_counts > 0:
        df = df.dropna()   

    # 3. Target Encoding  
    print("Encoding target...")
    df['target'] = df['repayment_status'].map({
        'Paid On Time' : 0,
        'Late Payment' : 1,
        'Defaulted' : 1
    })

    # 4. Feature Selection & One-Hot Encoding
    # Dropping 'transaction_id' and 'repayment_status' since they are not useful for modeling
    cols_to_drop = ['transaction_id', 'repayment_status', 'customer_id']
    
    # Safety: Only drop columns that actually exist
    existing_drop_cols = [c for c in cols_to_drop if c in df.columns]
    df_clean = df.drop(columns=existing_drop_cols)

    #5. One-Hot Encoding 4
    categorical_cols = df_clean.select_dtypes(include=['object']).columns.tolist()
    print(f"One-Hot Encoding columns: {categorical_cols}")

    df_final = pd.get_dummies(df_clean, columns=categorical_cols, drop_first=True)

    #6 Seperate features X and target y
    X = df_final.drop(columns=['target'])
    y = df_final['target']

    print(f"Data loaded successfully. Features: {X.shape}, Target: {y.shape}")
    return X, y
'''
if __name__ == "__main__":
    X, y = load_and_clean_data()
    print(X.head())
    '''

def train_model():
    #1. Load data
    X, y = load_and_clean_data()

    #2. Split data (80% train, 20% test)
    print("Splitting data...")
    X_train, X_test, y_train, y_test = train_test_split(X,y,test_size=0.2,random_state=42,stratify=y)

    #3. Handle Class Imbalance with SMOTE
    # If we SMOTE the test set, we will be leaking information from the training set into the test set.
    print("Balancing data with SMOTE...")
    smote = SMOTE(random_state=42)
    X_train_balanced, y_train_balanced = smote.fit_resample(X_train, y_train)

    #4. Train XGBoost Classifier
    print("Training XGBoost Classifier...")
    model = XGBClassifier(
        n_estimators=100,
        max_depth=5,
        learning_rate=0.1,
        subsample=0.8,
        random_state=42,
        eval_metric='logloss'
    )
    model.fit(X_train_balanced, y_train_balanced)

    #5. Evaluate
    print("Evaluating model.(Test Set)..")
    y_pred = model.predict(X_test)
    print(classification_report(y_test, y_pred))

    #6. Save Model
    model_path = os.path.join(BASE_DIR, "models", "risk_model.pkl")
    joblib.dump(model, model_path)
    print(f"Model trained and saved to {model_path}")

if __name__ == "__main__":
    train_model()