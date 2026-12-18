import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.preprocessing import MultiLabelBinarizer
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score
import joblib
import json

# Load and prepare the dataset
data = pd.read_csv('vuln_dataset.csv')
data['input_types'] = data['input_types'].apply(lambda x: x.split(','))

mlb = MultiLabelBinarizer()
X_encoded = mlb.fit_transform(data['input_types'])
y = data['vulnerable']

# Train-test split
X_train, X_test, y_train, y_test = train_test_split(X_encoded, y, test_size=0.2, random_state=42)

# Train model
model = RandomForestClassifier(n_estimators=100, random_state=42)
model.fit(X_train, y_train)

# Save model and encoder
joblib.dump(model, 'ai_vulnerability_classifier.pkl')
joblib.dump(mlb, 'encoder.pkl')

# Evaluate
y_pred = model.predict(X_test)
metrics = {
    "Accuracy": accuracy_score(y_test, y_pred),
    "Precision": precision_score(y_test, y_pred),
    "Recall": recall_score(y_test, y_pred),
    "F1 Score": f1_score(y_test, y_pred)
}

with open('ml_metrics.json', 'w') as f:
    json.dump(metrics, f)

print("✅ Model trained and metrics saved to ml_metrics.json")
