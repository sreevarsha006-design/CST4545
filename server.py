import pickle
import socket
import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.preprocessing import LabelEncoder, StandardScaler

print('Server is initializing and training the model...')

# Load training data
train_df = pd.read_csv(
    r'C:\Users\varsh\Desktop\PythonProject1\IntrusionDetection\Train.csv'
)

# Encode categorical columns
for col in train_df.select_dtypes(include=['object']).columns:
  le = LabelEncoder()
  train_df[col] = le.fit_transform(train_df[col].astype(str))

X_train = train_df.drop(columns=['label', 'attack_type'], errors='ignore')
y_train = train_df['label']

# Scale features
scaler = StandardScaler()
X_train_scaled = scaler.fit_transform(X_train)

# Train Random Forest Model
model = RandomForestClassifier(n_estimators=20, random_state=42)
model.fit(X_train_scaled, y_train)
print('Model ready! Starting socket server...')

# Set up socket server with reuse address enabled to prevent port errors
server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
server_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
server_socket.bind(('127.0.0.1', 65432))
server_socket.listen(1)
print('IDS Server is listening on port 65432...')

conn, addr = server_socket.accept()
print(f'Connection established with client: {addr}')

while True:
  data = conn.recv(4096)
  if not data:
    break

  # Receive network record from client
  record = pickle.loads(data)

  # Scale and predict
  scaled_record = scaler.transform(np.array(record).reshape(1, -1))
  prediction = model.predict(scaled_record)[0]

  result = (
      '🚨 ANOMALOUS / ATTACK DETECTED!'
      if prediction == 1
      else '✅ NORMAL TRAFFIC'
  )
  print(f'Received traffic record -> Verdict: {result}')

  # Send result back to client
  conn.sendall(result.encode('utf-8'))

conn.close()
server_socket.close()