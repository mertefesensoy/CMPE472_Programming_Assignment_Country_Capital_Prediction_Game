# 🌍 Country Capital Prediction Game

> **CMPE 472 - Programming Assignment 1**
> *Author: Mert Efe Sensoy*

A TCP client–server application where the server quizzes connected clients on **country capitals**. The server reads a dataset from an Excel spreadsheet, picks a random country, and challenges the client to guess its capital within a limited number of attempts, complete with smart hints when wrong guesses match *other* countries' capitals.

---

## 📑 Table of Contents

- [Overview](#overview)
- [Features](#features)
- [Architecture](#architecture)
- [Prerequisites](#prerequisites)
- [Installation](#installation)
- [Usage](#usage)
  - [Starting the Server](#1-starting-the-server)
  - [Running the Client](#2-running-the-client)
  - [Gameplay Walkthrough](#3-gameplay-walkthrough)
  - [Shutting Down the Server](#4-shutting-down-the-server)
- [Protocol Specification](#protocol-specification)
- [Input Validation Rules](#input-validation-rules)
- [Project Structure](#project-structure)
- [Configuration](#configuration)
- [Example Sessions](#example-sessions)
- [Troubleshooting](#troubleshooting)
- [License](#license)

---

## Overview

This project implements a simple **quiz game** over TCP sockets. When a client connects, the server:

1. Randomly selects a country from `country_capital_list.xlsx`.
2. Sends the country name to the client.
3. Accepts up to **3 guesses** from the client.
4. Provides feedback (correct / wrong / hint) after each guess.
5. Closes the connection when the session ends.

The server handles clients **sequentially,** one at a time, and keeps running until an `END` command is received.

---

## Features

| Feature                              | Description                                                                                                              |
| ------------------------------------ | ------------------------------------------------------------------------------------------------------------------------ |
| 🎲**Random Country Selection** | A different country is chosen for every new client connection.                                                           |
| 🔢**3-Attempt Limit**          | Clients get up to 3 tries before the correct answer is revealed.                                                         |
| 💡**Smart Hints**              | If a wrong guess is actually the capital of*another* country, the server tells the client which country it belongs to. |
| 🚫**Input Validation**         | Numeric or empty inputs are rejected immediately with a descriptive message.                                             |
| 📊**Excel Data Source**        | Country–capital pairs are loaded from a `.xlsx` spreadsheet, making the dataset easy to update.                       |
| 🔌**Graceful Shutdown**        | Sending `END` from any client cleanly shuts down the server.                                                           |

---

## Architecture

```
┌──────────────┐       TCP (port 65432)       ┌──────────────┐
│              │ ◄──────────────────────────►  │              │
│    Server    │    1. Server sends country    │    Client    │
│  (server.py) │    2. Client sends guess      │  (client.py) │
│              │    3. Server sends feedback   │              │
└──────┬───────┘                               └──────────────┘
       │
       ▼
 ┌─────────────────────────┐
 │ country_capital_list.xlsx│
 │  (Excel data source)    │
 └─────────────────────────┘
```

**Communication Flow:**

```
Server                          Client
  │                               │
  │◄───── TCP Connect ────────────│
  │                               │
  │── Country Name ──────────────►│
  │                               │
  │◄───── Capital Guess ──────────│
  │                               │
  │── Feedback (correct/wrong) ──►│
  │         ...                   │
  │── Session End ───────────────►│
  │                               │
  │◄───── TCP Close ──────────────│
```

---

## Prerequisites

- **Python 3.6+**
- **openpyxl** — for reading the Excel data file

> ℹ️ The `socket`, `random`, and `sys` modules are part of the Python standard library and require no additional installation.

---

## Installation

### 1. Clone or Download the Project

```bash
# If using git:
git clone <repository-url>
cd CMPE472_hw1

# Or simply extract the provided .zip file
```

### 2. Install Dependencies

```bash
pip install openpyxl
```

### 3. Verify the Data File

Make sure `country_capital_list.xlsx` exists in the project root directory. The file should have:

| Column A (Country) | Column B (Capital) |
| ------------------ | ------------------ |
| Turkey             | Ankara             |
| France             | Paris              |
| Japan              | Tokyo              |
| ...                | ...                |

> ⚠️ **Important:** The first row is treated as a header and is skipped. Data must start from row 2.

---

## Usage

### 1. Starting the Server

Open a terminal and run:

```bash
python server.py
```

**Expected output:**

```
Server is listening on 127.0.0.1:65432
Waiting for client #1 ...
```

The server is now ready and waiting for client connections.

---

### 2. Running the Client

Open a **separate** terminal window and run:

```bash
python client.py
```

You will see a prompt like:

```
What is the capital city of Turkey? Your guess (or 'END' to finish):
```

---

### 3. Gameplay Walkthrough

#### ✅ Correct Guess

```
What is the capital city of Turkey? Your guess (or 'END' to finish): Ankara
Correct! Ankara is the capital of Turkey. Closing connection.
```

#### ❌ Wrong Guess (with hint)

```
What is the capital city of Turkey? Your guess (or 'END' to finish): Paris
'paris' is the capital of France, not Turkey.
Wrong answer. Attempts left: 2. Try again:
Your guess (or 'END' to finish): Istanbul
Wrong answer. Attempts left: 1. Try again:
Your guess (or 'END' to finish): Izmir
Maximum attempts reached (3). The correct answer is Ankara. Closing connection.
```

#### 🚫 Invalid Input (numeric characters)

```
What is the capital city of Japan? Your guess (or 'END' to finish): Tokyo123
Numeric input is not allowed for capital names. Connection will close.
```

---

### 4. Shutting Down the Server

From any client session, type `END` (case-insensitive) at the guess prompt:

```
What is the capital city of Brazil? Your guess (or 'END' to finish): END
Session ended by client. Goodbye.
```

**Server output:**

```
END received. Shutting down server.
```

> ℹ️ This is the **only** way to gracefully shut down the server (besides `Ctrl+C`).

---

## Protocol Specification

The application uses a custom text-based protocol over **TCP**:

| Step | Direction        | Message                | Description                                                      |
| ---- | ---------------- | ---------------------- | ---------------------------------------------------------------- |
| 1    | Server → Client | `<country_name>`     | The country whose capital the client must guess                  |
| 2    | Client → Server | `<guess>` or `END` | The client's capital guess, or `END` to shut down              |
| 3    | Server → Client | `<feedback>`         | Result: correct, wrong (with remaining attempts), hint, or error |

### Server Response Types

| Response Pattern                                            | Meaning                                                |
| ----------------------------------------------------------- | ------------------------------------------------------ |
| `Correct! ... Closing connection.`                        | The guess was correct; session ends                    |
| `Wrong answer. Attempts left: N. Try again:`              | Incorrect guess; more attempts remain                  |
| `'x' is the capital of Y, not Z.`                         | Hint — the guessed capital belongs to another country |
| `Maximum attempts reached (3). The correct answer is ...` | All attempts used; answer revealed                     |
| `Numeric input is not allowed ... Connection will close.` | Invalid input; session terminated                      |

---

## Input Validation Rules

The server enforces the following rules on client guesses:

| Rule                                | Behavior                                                     |
| ----------------------------------- | ------------------------------------------------------------ |
| **Letters and spaces only**   | Guesses containing digits or special characters are rejected |
| **Non-empty**                 | Blank/whitespace-only input is rejected                      |
| **Case-insensitive matching** | `ankara`, `ANKARA`, and `Ankara` are all accepted      |
| **`END` keyword**           | Typing `END` (any case) shuts down the server              |

---

## Project Structure

```
CMPE472_hw1/
│
├── server.py                                # TCP server — quiz logic, data loading, hint system
├── client.py                                # TCP client — user interaction and I/O
├── country_capital_list.xlsx                 # Excel dataset of country–capital pairs
├── Programming_Assignment_1-Mert_Efe_Sensoy.pdf   # Assignment report / documentation
├── Programming_Assignment_1-Mert_Efe_Sensoy.zip   # Submission archive
└── README.md                                # This file
```

### File Details

#### `server.py` (96 lines)

| Component    | Lines  | Description                                                                                                                                                           |
| ------------ | ------ | --------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Data Loading | 10–24 | Reads `country_capital_list.xlsx` using openpyxl; builds two dictionaries — `countries` (country→capital) and `capitals_reverse` (capital→country for hints) |
| Server Setup | 26–34 | Creates and binds a TCP socket on `127.0.0.1:65432`                                                                                                                 |
| Main Loop    | 40–95 | Accepts one client at a time; sends a random country; processes up to 3 guesses with validation, hints, and feedback                                                  |

#### `client.py` (36 lines)

| Component  | Lines  | Description                                                                                                                     |
| ---------- | ------ | ------------------------------------------------------------------------------------------------------------------------------- |
| Connection | 7–11  | Connects to the server at `127.0.0.1:65432`                                                                                   |
| Game Loop  | 16–33 | Receives the country name; prompts the user for guesses; displays server responses; exits on session-ending messages or `END` |

---

## Configuration

The following constants can be modified to customize behaviour:

### Server (`server.py`)

| Constant         | Default                         | Description                           |
| ---------------- | ------------------------------- | ------------------------------------- |
| `HOST`         | `'127.0.0.1'`                 | IP address to bind the server to      |
| `PORT`         | `65432`                       | Port number for the TCP connection    |
| `MAX_ATTEMPTS` | `3`                           | Number of guesses allowed per session |
| `EXCEL_FILE`   | `"country_capital_list.xlsx"` | Path to the data source               |

### Client (`client.py`)

| Constant | Default         | Description                     |
| -------- | --------------- | ------------------------------- |
| `HOST` | `'127.0.0.1'` | Server IP address to connect to |
| `PORT` | `65432`       | Server port to connect to       |

> ⚠️ The `HOST` and `PORT` values must match between server and client.

---

## Example Sessions

<details>
<summary>📗 <b>Session 1 — Correct on First Try</b></summary>

**Client Terminal:**

```
$ python client.py
What is the capital city of Germany? Your guess (or 'END' to finish): Berlin
Correct! Berlin is the capital of Germany. Closing connection.
```

**Server Terminal:**

```
Server is listening on 127.0.0.1:65432
Waiting for client #1 ...
Client connected from ('127.0.0.1', 52341)
Correct; closing connection.
Waiting for client #2 ...
```

</details>

<details>
<summary>📙 <b>Session 2 — Wrong Guesses with Hints</b></summary>

**Client Terminal:**

```
$ python client.py
What is the capital city of Australia? Your guess (or 'END' to finish): Sydney
Wrong answer. Attempts left: 2. Try again:
Your guess (or 'END' to finish): Melbourne
Wrong answer. Attempts left: 1. Try again:
Your guess (or 'END' to finish): Canberra
Correct! Canberra is the capital of Australia. Closing connection.
```

</details>

<details>
<summary>📕 <b>Session 3 — All Attempts Exhausted</b></summary>

**Client Terminal:**

```
$ python client.py
What is the capital city of Myanmar? Your guess (or 'END' to finish): Yangon
Wrong answer. Attempts left: 2. Try again:
Your guess (or 'END' to finish): Mandalay
Wrong answer. Attempts left: 1. Try again:
Your guess (or 'END' to finish): Bagan
Maximum attempts reached (3). The correct answer is Naypyidaw. Closing connection.
```

</details>

<details>
<summary>🔴 <b>Session 4 — Server Shutdown via END</b></summary>

**Client Terminal:**

```
$ python client.py
What is the capital city of Italy? Your guess (or 'END' to finish): END
Session ended by client. Goodbye.
```

**Server Terminal:**

```
END received. Shutting down server.
```

</details>

---

## Troubleshooting

<details>
<summary>❓ <b>Connection refused / Cannot connect</b></summary>

- Make sure the server is running **before** you start the client.
- Verify that `HOST` and `PORT` match in both files.
- Check that port `65432` is not in use by another process:
  ```bash
  # Windows
  netstat -ano | findstr 65432

  # Linux / macOS
  lsof -i :65432
  ```

</details>

<details>
<summary>❓ <b>FileNotFoundError: country_capital_list.xlsx</b></summary>

- Ensure the Excel file is in the **same directory** as `server.py`.
- The file name must be exactly `country_capital_list.xlsx` (case-sensitive on some systems).

</details>

<details>
<summary>❓ <b>ModuleNotFoundError: No module named 'openpyxl'</b></summary>

Install it with:

```bash
pip install openpyxl
```

If using a virtual environment, make sure it is activated first.

</details>

<details>
<summary>❓ <b>Address already in use</b></summary>

The previous server instance may not have shut down cleanly. Wait a moment and try again, or kill the process:

```bash
# Windows
taskkill /F /PID <pid>

# Linux / macOS
kill -9 <pid>
```

</details>

<details>
<summary>❓ <b>Server only accepts one client at a time</b></summary>

This is **by design**. The server handles clients sequentially. A new client can connect once the previous session ends (correct answer, max attempts, invalid input, or `END`).

</details>

---

## License

This project was developed as a homework assignment for **CMPE 472** at TED University. It is intended for educational purposes only.

---

<p align="center">
  <i>Made with 🐍 Python & TCP Sockets</i>
</p>
