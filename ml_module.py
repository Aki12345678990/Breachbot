import joblib
from sklearn.preprocessing import MultiLabelBinarizer

# Load trained model and encoder
model = joblib.load('ai_vulnerability_classifier.pkl')
encoder = joblib.load('encoder.pkl')

def predict_vulnerability(form):
    """
    Predict vulnerability based on form input types using the trained ML model.
    
    Args:
    - form: BeautifulSoup form object
    
    Returns:
    - bool: True if predicted vulnerable, else False
    """
    input_types = [input_tag.get("type") for input_tag in form.find_all("input")]
    encoded = encoder.transform([input_types])
    prediction = model.predict(encoded)
    return prediction[0] == 1
