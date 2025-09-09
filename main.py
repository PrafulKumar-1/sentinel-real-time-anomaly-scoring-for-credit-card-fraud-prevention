import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import classification_report, roc_auc_score
from sklearn.preprocessing import StandardScaler
from datetime import datetime, timedelta

# Generate synthetic data
def generate_synthetic_data(n_samples=1000):
    data = {
        'transaction_id': range(n_samples),
        'timestamp': [datetime.now() - timedelta(days=i) for i in range(n_samples)],
        'amount': np.random.uniform(10, 200, n_samples),
        'merchant': np.random.choice(['Merchant A', 'Merchant B', 'Merchant C'], n_samples),
        'location': np.random.choice(['City X', 'City Y', 'City Z'], n_samples),
        'card_present': np.random.choice([True, False], n_samples),
        'is_fraud': np.random.choice([0, 0, 0, 0, 1], n_samples) # Imbalanced data
    }
    return pd.DataFrame(data)

# Preprocess the data
def preprocess_data(df):
    # Convert categorical features to numerical using one-hot encoding
    df = pd.get_dummies(df, columns=['merchant', 'location', 'card_present'])

    # Convert timestamp to numerical (seconds since epoch)
    df['timestamp'] = df['timestamp'].astype('int64') // 10**9

    return df

# Train the model
def train_model(df):
    X = df.drop(['transaction_id', 'is_fraud'], axis=1)
    y = df['is_fraud']

    # Scale numerical features
    scaler = StandardScaler()
    X = scaler.fit_transform(X)

    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

    model = RandomForestClassifier(n_estimators=100, random_state=42, class_weight='balanced') # Handle imbalanced data
    model.fit(X_train, y_train)

    y_pred = model.predict(X_test)
    y_proba = model.predict_proba(X_test)[:, 1]

    print("Classification Report:\n", classification_report(y_test, y_pred))
    print("AUC Score:", roc_auc_score(y_test, y_proba))

    return model, scaler

# Generate a fraud score for a new transaction
def predict_fraud_score(model, scaler, transaction_data):
    # Ensure transaction_data is a DataFrame
    transaction_df = pd.DataFrame([transaction_data])

    # Preprocess the new transaction data
    transaction_df = pd.get_dummies(transaction_df, columns=['merchant', 'location', 'card_present'])
    transaction_df['timestamp'] = transaction_df['timestamp'].astype('int64') // 10**9

    # Ensure the new transaction data has the same columns as the training data
    # Get the columns used during training
    training_columns = ['timestamp', 'amount', 'merchant_Merchant A', 'merchant_Merchant B',
                        'merchant_Merchant C', 'location_City X', 'location_City Y',
                        'location_City Z', 'card_present_False', 'card_present_True']

    # Add missing columns to the new transaction data and fill with 0
    for col in training_columns:
        if col not in transaction_df.columns:
            transaction_df[col] = 0

    # Select only the columns used during training and ensure the order is correct
    transaction_df = transaction_df[training_columns]

    # Scale the data
    transaction_scaled = scaler.transform(transaction_df)

    # Predict the probability of fraud
    fraud_probability = model.predict_proba(transaction_scaled)[:, 1][0]

    return fraud_probability

# Main execution
if __name__ == "__main__":
    # Generate synthetic data
    df = generate_synthetic_data()

    # Preprocess the data
    df = preprocess_data(df)

    # Train the model
    model, scaler = train_model(df)

    # Simulate a new transaction
    new_transaction = {
        'timestamp': datetime.now(),
        'amount': 150,
        'merchant': 'Merchant B',
        'location': 'City X',
        'card_present': False
    }

    # Predict the fraud score
    fraud_score = predict_fraud_score(model, scaler, new_transaction)
    print("Fraud Score:", fraud_score)