import pickle
import socket
import pandas as pd

print('--- IDS CLIENT STARTING ---')

# Load test data to grab a sample network connection record
test_df = pd.read_csv(
    r'C:\Users\varsh\Desktop\PythonProject1\IntrusionDetection\Test.csv'
)
sample_record = (
    test_df.drop(columns=['label', 'attack_type'], errors='ignore')
    .iloc[0]
    .values.tolist()
)

# Connect to server
client_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
print('Connecting to IDS Server on port 65432...')
client_socket.connect(('127.0.0.1', 65432))
print('Connected! Transmitting network traffic record...')

# Send data
serialized_data = pickle.dumps(sample_record)
client_socket.sendall(serialized_data)

# Receive response from server
response = client_socket.recv(1024).decode('utf-8')
print(f'\n[SUCCESS] Response received from Server:')
print(f'Server Verdict --> {response}')

client_socket.close()