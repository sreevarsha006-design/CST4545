import numpy as np
import pandas as pd
from flask import Flask, render_template, request
from sklearn.ensemble import RandomForestClassifier
from sklearn.preprocessing import LabelEncoder, StandardScaler

app = Flask(__name__)

print('Initializing ML Model for Web Dashboard...')
# Load training data and train model
train_df = pd.read_csv(
    r'C:\Users\varsh\Desktop\PythonProject1\IntrusionDetection\Train.csv'
)
for col in train_df.select_dtypes(include=['object']).columns:
  le = LabelEncoder()
  train_df[col] = le.fit_transform(train_df[col].astype(str))

X_train = train_df.drop(columns=['label', 'attack_type'], errors='ignore')
y_train = train_df['label']

scaler = StandardScaler()
X_train_scaled = scaler.fit_transform(X_train)

model = RandomForestClassifier(n_estimators=20, random_state=42)
model.fit(X_train_scaled, y_train)
print('Model ready for web app!')

# Load test data to pull samples from
test_df = pd.read_csv(
    r'C:\Users\varsh\Desktop\PythonProject1\IntrusionDetection\Test.csv'
)


@app.route('/')
def home():
  return render_template('index.html', verdict=None)


@app.route('/predict', methods=['POST'])
def predict():
  # Grab a sample network record from the test set
  sample_record = (
      test_df.drop(columns=['label', 'attack_type'], errors='ignore')
      .sample(1)
      .values[0]
  )

  # Scale and predict
  scaled_record = scaler.transform(np.array(sample_record).reshape(1, -1))
  prediction = model.predict(scaled_record)[0]

  if prediction == 1:
    verdict = '🚨 ANOMALOUS / ATTACK DETECTED!'
  else:
    verdict = '✅ NORMAL TRAFFIC'

  return render_template('index.html', verdict=verdict)


if __name__ == '__main__':
  app.run(debug=True)