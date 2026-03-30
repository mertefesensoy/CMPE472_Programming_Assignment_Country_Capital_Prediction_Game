# Author: Mert Efe Sensoy
# CMPE361 HW2 - Country Capital Prediction Client
# TCP client that connects to the server, receives a country, and lets the user guess the capital.

import socket

HOST = '127.0.0.1'
PORT = 65432

sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
sock.connect((HOST, PORT))

# Server sends the country name first
country = sock.recv(1024).decode('utf-8')

guess = input(f"What is the capital city of {country}? Your guess (or 'END' to finish): ")

while True:
    if guess.strip().upper() == "END":
        sock.sendall("END".encode('utf-8'))
        print("Session ended by client. Goodbye.")
        break

    sock.sendall(guess.encode('utf-8'))

    response = sock.recv(4096).decode('utf-8')
    print(response)

    # Server responses containing these phrases indicate the session is over
    if "Closing connection" in response or "Connection will close" in response:
        break

    guess = input("Your guess (or 'END' to finish): ")

sock.close()
