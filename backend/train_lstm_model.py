import pandas as pd
import numpy as np
from sklearn.preprocessing import MinMaxScaler
from tensorflow.keras.models import Sequential
from tensorflow.keras.layers import LSTM, Dense, Dropout
from tensorflow.keras.callbacks import EarlyStopping
import joblib

print("✅ Starting LSTM model training...")
# Load dataset
data = pd.read_csv("Weather_Data_1980_2024(hourly).csv")

# Select relevant columns
features = ["temperature", "relative_humidity", "pressure_msl (hPa)"]
data = data[features].dropna()

# Normalize features
scaler = MinMaxScaler()
scaled_data = scaler.fit_transform(data)

# Save scaler for later use
joblib.dump(scaler, "scaler.pkl")

# Create sequences
def create_sequences(dataset, seq_length=24):
    X, y = [], []
    for i in range(len(dataset) - seq_length):
        X.append(dataset[i:i+seq_length])
        y.append(dataset[i+seq_length])
    return np.array(X), np.array(y)

SEQ_LENGTH = 24
X, y = create_sequences(scaled_data, SEQ_LENGTH)

# Split data
split = int(0.8 * len(X))
X_train, X_test = X[:split], X[split:]
y_train, y_test = y[:split], y[split:]

# Build LSTM model
model = Sequential([
    LSTM(64, return_sequences=True, input_shape=(SEQ_LENGTH, len(features))),
    Dropout(0.2),
    LSTM(64, return_sequences=False),
    Dropout(0.2),
    Dense(32, activation='relu'),
    Dense(len(features))
])

model.compile(optimizer='adam', loss='mse')

# Train model
early_stop = EarlyStopping(monitor='val_loss', patience=5, restore_best_weights=True)
model.fit(X_train, y_train, validation_data=(X_test, y_test),
          epochs=30, batch_size=32, callbacks=[early_stop], verbose=1)

# Save model
model.save("lstm_model.keras")
print("✅ Model training complete. Saved as 'lstm_model.keras' and 'scaler.pkl'")

