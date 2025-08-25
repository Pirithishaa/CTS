from flask import Flask, request, jsonify, send_file, send_from_directory
from flask_cors import CORS
import pandas as pd
from sqlalchemy import create_engine

import numpy as np
import os
import pickle

CWD = os.getcwd()
app = Flask(__name__, static_folder="static")
CORS(app, supports_credentials=True)

# MySQL connection
user = "root"
# URL-encode the password because it contains '@'
password = "Piri%402005"
host = "localhost"
port = 3306
database = "fuel"
engine = create_engine(f"mysql+mysqlconnector://{user}:{password}@{host}:{port}/{database}")


# Serve index.html
@app.route("/")
def serve_index():
    return send_from_directory(CWD, "index.html")

# Serve static files (css/js)
@app.route('/static/<path:filename>')
def serve_static(filename):
    return send_from_directory(os.path.join(CWD, 'static'), filename)

# Upload test data
@app.route("/upload", methods=["POST"])
def upload():
    if "file" not in request.files:
        return jsonify({"ok": False, "message": "No file uploaded"}), 400
    file = request.files["file"]
    if file.filename == "":
        return jsonify({"ok": False, "message": "No file selected"}), 400
    try:
        df = pd.read_csv(file)
        df.to_sql("test", engine, if_exists="replace", index=False)
        return jsonify({"ok": True, "message": "Test data uploaded successfully."})
    except Exception as e:
        return jsonify({"ok": False, "message": f"Upload failed: {str(e)}"}), 500

# Predict route using the trained model pickle file
@app.route("/predict", methods=["POST"])
def predict():
    try:
        # Load test data
        test = pd.read_sql("SELECT * FROM test", engine)
        X_test = test.copy()
        if "ID" in X_test.columns:
            X_test = X_test.drop(columns=["ID"])

        # Load the trained model
        with open("model.pkl", "rb") as f:
            model = pickle.load(f)

        # Predict
        predictions = model.predict(X_test)

        # If predictions is 2D, create DataFrame with appropriate columns
        if len(predictions.shape) == 2:
            pred_df = pd.DataFrame(predictions, columns=[f"target_{i+1}" for i in range(predictions.shape[1])])
        else:
            pred_df = pd.DataFrame({"prediction": predictions})

        # Optionally add back ID column if present
        if "ID" in test.columns:
            pred_df.insert(0, "ID", test["ID"].values)

        pred_df.to_sql("test_predictions", engine, if_exists="replace", index=False)
        pred_df.to_csv("predictions.csv", index=False)
        return jsonify({"ok": True, "message": "Predictions generated!"})
    except Exception as e:
        return jsonify({"ok": False, "message": f"Prediction failed: {str(e)}"}), 500

# Download predictions
@app.route("/download_predictions", methods=["GET"])
def download_predictions():
    pred_path = os.path.join(os.getcwd(), "predictions.csv")
    if not os.path.exists(pred_path):
        return jsonify({"ok": False, "message": "No predictions available"}), 400
    return send_file(pred_path, as_attachment=True)

if __name__ == "__main__":
    app.run(debug=True, port=5000, host="0.0.0.0")
