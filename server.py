# Author: Mert Efe Sensoy
# CMPE361 HW2 - Country Capital Prediction Server
# TCP server that quizzes clients on country capitals using data from an Excel file.

import socket
import openpyxl
import random
import sys

# Load country-capital data from Excel
EXCEL_FILE = "country_capital_list.xlsx"
wb = openpyxl.load_workbook(EXCEL_FILE)
ws = wb.active

countries = {}          # country -> capital (original case)
capitals_reverse = {}   # capital (lowercase) -> country (for hints on wrong guesses)

for row in ws.iter_rows(min_row=2, values_only=True):
    country = row[0].strip()
    capital = row[1].strip()
    countries[country] = capital
    capitals_reverse[capital.lower()] = country

country_list = list(countries.keys())

# Setup TCP server
HOST = '127.0.0.1'
PORT = 65432
MAX_ATTEMPTS = 3

server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
server_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
server_socket.bind((HOST, PORT))
server_socket.listen()
print(f"Server is listening on {HOST}:{PORT}")

# Main loop - handle one client at a time
client_num = 1

while True:
    print(f"Waiting for client #{client_num} ...")
    conn, addr = server_socket.accept()
    print(f"Client connected from {addr}")

    country = random.choice(country_list)
    capital = countries[country]

    # Send the selected country name to the client
    conn.sendall(country.encode('utf-8'))

    for attempt in range(1, MAX_ATTEMPTS + 1):
        data = conn.recv(1024).decode('utf-8').strip()

        if data.upper() == "END":
            conn.close()
            print("END received. Shutting down server.")
            server_socket.close()
            sys.exit(0)

        # Only letters and spaces are valid input
        if not all(c.isalpha() or c.isspace() for c in data) or len(data.strip()) == 0:
            response = "Numeric input is not allowed for capital names. Connection will close."
            conn.sendall(response.encode('utf-8'))
            print("Numeric input is not allowed; closing connection.")
            break

        guess_lower = data.strip().lower()

        if guess_lower == capital.lower():
            response = f"Correct! {capital} is the capital of {country}. Closing connection."
            conn.sendall(response.encode('utf-8'))
            print("Correct; closing connection.")
            break

        # Wrong answer
        attempts_left = MAX_ATTEMPTS - attempt

        # If the guess matches another country's capital, give a hint
        if guess_lower in capitals_reverse:
            other_country = capitals_reverse[guess_lower]
            hint = f"'{guess_lower}' is the capital of {other_country}, not {country}.\n"
        else:
            hint = ""

        if attempts_left > 0:
            response = f"{hint}Wrong answer. Attempts left: {attempts_left}. Try again:"
            conn.sendall(response.encode('utf-8'))
        else:
            response = f"{hint}Maximum attempts reached ({MAX_ATTEMPTS}). The correct answer is {capital}. Closing connection."
            conn.sendall(response.encode('utf-8'))
            print("Max attempts reached; closing connection.")
            break

    conn.close()
    client_num += 1
