from flask import Flask, request, jsonify
from flask_cors import CORS
import numpy as np
import pandas as pd
from tensorflow.keras.models import load_model
import joblib

app = Flask(__name__)
CORS(app)

# Load model and scaler
model = load_model("lstm_model.keras")
scaler = joblib.load("scaler.pkl")

# Feature columns used in training
FEATURES = ["temperature", "relative_humidity", "pressure_msl (hPa)"]

@app.route("/predict", methods=["POST"])
def predict():
    try:
        data = request.get_json()
        recent_data = data.get("recent_data")

        if not recent_data or len(recent_data) < 24:
            return jsonify({"error": "At least 24 recent hourly records required"}), 400

        df = pd.DataFrame(recent_data, columns=FEATURES)
        scaled = scaler.transform(df)

        # Reshape for LSTM (1 sample, 24 timesteps, 3 features)
        X_input = np.array(scaled[-24:]).reshape(1, 24, len(FEATURES))

        prediction = model.predict(X_input)
        prediction = scaler.inverse_transform(prediction)[0]

        result = {
            "predicted_temperature": float(prediction[0]),
            "predicted_humidity": float(prediction[1]),
            "predicted_pressure": float(prediction[2])
        }

        return jsonify(result)
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/", methods=["GET"])
def home():
    return "✅ LSTM Weather Forecast API is running!"

if __name__ == "__main__":
    app.run(debug=True)
