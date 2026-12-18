import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.preprocessing import MultiLabelBinarizer
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score
import joblib
import json

# Load the dataset
data = pd.read_csv('vuln_dataset.csv')

# Split input_types by comma and convert to list
data['input_types'] = data['input_types'].apply(lambda x: x.split(','))

# One-hot encode the input types
mlb = MultiLabelBinarizer()
input_types_encoded = mlb.fit_transform(data['input_types'])

# Create a DataFrame from the encoded input types
input_types_df = pd.DataFrame(input_types_encoded, columns=mlb.classes_)

# Add the target column (vulnerable)
input_types_df['vulnerable'] = data['vulnerable']

# Define features (X) and target (y)
X = input_types_df.drop(columns=['vulnerable'])
y = input_types_df['vulnerable']

# Split the data into training and testing sets
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

# Train a RandomForest model
model = RandomForestClassifier(n_estimators=100, random_state=42)
model.fit(X_train, y_train)

# Save the trained model and encoder
joblib.dump(model, 'ai_vulnerability_classifier.pkl')
joblib.dump(mlb, 'encoder.pkl')

print("Model and encoder saved!")

# Make predictions on the test set
y_pred = model.predict(X_test)

# Calculate evaluation metrics
metrics = {
    "Accuracy": accuracy_score(y_test, y_pred),
    "Precision": precision_score(y_test, y_pred),
    "Recall": recall_score(y_test, y_pred),
    "F1 Score": f1_score(y_test, y_pred)
}

# Save the metrics to 'ml_metrics.json'
with open('ml_metrics.json', 'w') as f:
    json.dump(metrics, f)

print(f"Model metrics saved to ml_metrics.json")
