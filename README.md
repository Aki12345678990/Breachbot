# Breachbot: AI-Assisted Penetration Testing Tool for Web Applications

A web application vulnerability scanner built with Python and Streamlit.
It combines heuristic scanning techniques with a small machine-learning classifier and an interactive browser-based UI.

---

## Features

- **Login screen** backed by a local admin account (scrypt-hashed password with a per-user salt)
- **Streamlit-based UI** with live per-form results and a progress bar
- **ML vulnerability prediction**: a scikit-learn RandomForest classifier that flags forms as risky based on their input field types
- **Form crawler**:
  - `crawler.py`: static HTML crawling (follows links, depth 2)
  - `js_crawler.py`: Selenium-powered crawler for JavaScript-rendered forms (optional, requires Chrome)
- **SQL injection checks** (error-string heuristic)
- **Reflected XSS checks** (payload reflection heuristic)
- **CSRF token detection** in forms
- **Clickjacking protection check** (`X-Frame-Options` / `Content-Security-Policy` headers)
- **Open redirect check** (`redirect=` / `url=` query parameters)
- **Login rate-limit bypass and CAPTCHA detection** for URLs containing `login`
- **Results dashboard**: vulnerability pie chart and comparison table/bar chart side by side, with the scan timestamp
- **PDF report** (`vulnerability_report.pdf`) generated after each scan and downloadable from the UI
- **Benchmark CSV export** of the comparison table
- **Model metrics**: accuracy, recall and F1 from `ml_metrics.json`, plus the training accuracy and confusion matrix charts

The Burp Suite and OWASP ZAP columns in the comparison table are fixed reference values hard-coded in `app.py`; they are not measured by this tool.

---

## Tech Stack

| Library          | Purpose                                     |
|------------------|---------------------------------------------|
| `streamlit`      | Web-based UI                                |
| `selenium`       | JavaScript-enabled crawling                 |
| `beautifulsoup4` | HTML parsing and form extraction            |
| `requests`       | Form submission and HTTP payloads           |
| `scikit-learn`   | RandomForest vulnerability classifier       |
| `pandas`         | Dataset handling and comparison table       |
| `matplotlib`     | Dashboard charts                            |
| `fpdf`           | PDF report generation                       |
| `hashlib`        | scrypt password hashing for login           |

---

## Project Structure

```
Breachbot/
├── app.py                            # Streamlit app (entry point)
├── auth.py                           # Login and admin account creation
├── crawler.py                        # Static crawler
├── js_crawler.py                     # JS-aware crawler (Selenium)
├── sqli_scanner.py                   # SQL injection checks
├── xss_scanner.py                    # Reflected XSS checks
├── advanced_scanner.py               # CSRF, open redirect, clickjacking checks
├── bypass_detector.py                # Login rate-limit bypass / CAPTCHA detection
├── ml_module.py                      # Loads the trained model and predicts
├── train_model.py                    # Trains the model from vuln_dataset.csv
├── ml_metrics.py                     # Alternative training script that also writes metrics
├── vuln_dataset.csv                  # Training data (form input types -> vulnerable)
├── ai_vulnerability_classifier.pkl   # Trained model
├── encoder.pkl                       # Input-type encoder for the model
├── ml_metrics.json                   # Model evaluation metrics
├── report_generator.py               # PDF report generation
├── header_scanner.py                 # Security header scanner (not wired into the UI)
├── network_scanner.py                # Port scanner (not wired into the UI)
├── scan_history.py                   # Scan history helper (not wired into the UI)
├── pdf_export.py                     # Duplicate of the PDF report generator
├── confusion_matrix.png
├── training_accuracy.png
├── requirements.txt
├── deploy_guide.txt
├── demo_script.txt
├── LICENSE
└── SECURITY.md
```

---

## Setup

Requires Python 3.11 (the pinned dependencies in `requirements.txt` were tested with 3.11). Google Chrome is only needed if you enable JavaScript rendering.

```bash
# Create and activate a virtual environment
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Set the admin password (used to create users.json on first run)
export BREACHBOT_ADMIN_PASSWORD='choose-a-strong-password'   # Windows: set BREACHBOT_ADMIN_PASSWORD=...

# Run the app
streamlit run app.py
```

On first run the app creates `users.json` with a single `admin` user whose password is taken from `BREACHBOT_ADMIN_PASSWORD`. If `users.json` does not exist and the variable is not set, the app refuses to start. To reset the password, delete `users.json` and start the app again with the variable set. `users.json` is git-ignored and must never be committed.

Log in with username `admin` and the password you set.

---

## Model Metrics

The classifier is trained on a small dataset (`vuln_dataset.csv`, 40 rows), so treat its predictions as a hint rather than a finding. Retrain with `python train_model.py`.

![Training accuracy](training_accuracy.png)

![Confusion matrix](confusion_matrix.png)

---

## Legal Notice

Only scan systems you own or have written permission to test.

The scanners send real attack payloads (including SQL statements such as `DROP TABLE`) to the target and make repeated requests with spoofed IP headers. Running them against systems without authorization may be illegal.

---

## License

Released under the Apache License 2.0. See [LICENSE](LICENSE).
