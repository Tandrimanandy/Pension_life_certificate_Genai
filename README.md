# Pension_life_certificate_Genai

# Life Certificate Assistance

![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white)
![Streamlit](https://img.shields.io/badge/Streamlit-Web%20App-FF4B4B?logo=streamlit&logoColor=white)
![SQLite](https://img.shields.io/badge/SQLite-Database-003B57?logo=sqlite&logoColor=white)
![Google Gemini](https://img.shields.io/badge/Google%20Gemini-Generative%20AI-8E75B2)
![License](https://img.shields.io/badge/License-MIT-green.svg)

A demonstration web application that simulates the submission and verification of pensioner life certificates. It checks submitted details against registered records, explains any rejection in plain language using Google Gemini, and provides a general-purpose pension guidance chatbot.

> **Disclaimer:** This is an educational demonstration. It is not an official government, pension authority, or bank portal, and its verification results are not official pension approvals.

---

## Table of Contents

- [Overview](#overview)
- [Key Features](#key-features)
- [Technology Stack](#technology-stack)
- [Screenshots](#screenshots)
- [System Architecture](#system-architecture)
- [Flowcharts](#flowcharts)
- [Methods and Functions Used](#methods-and-functions-used)
- [Project Structure](#project-structure)
- [Getting Started](#getting-started)
- [Usage Guide](#usage-guide)
- [Database Schema](#database-schema)
- [Security and Privacy Considerations](#security-and-privacy-considerations)
- [Limitations](#limitations)
- [Future Enhancements](#future-enhancements)
- [License](#license)
- [Author](#author)

---

## Overview

A life certificate is a periodic declaration that a pensioner is alive and eligible to receive pension payments. Submissions are often rejected because a PPO number, bank account number, or IFSC code does not match the registered record. This application demonstrates how such a process can be made easier to understand:

1. The pensioner's registered record is located by PPO number.
2. The submitted details are compared against the registered details.
3. Every submission is stored with its outcome and, where applicable, the exact reasons for rejection.
4. A generative AI model explains the rejection in simple language and suggests next steps.

---

## Key Features

| Feature | Description |
|---|---|
| Dashboard | Summary cards for pensioners, submissions, approvals, and rejections, with a recent-submissions table and an outcomes chart. |
| Submit / Resubmit Certificate | Locates a pensioner by PPO number, verifies submitted details, and records the result. |
| Rejection Notifications | Generates a WhatsApp-style message preview and can send an email notification through Gmail SMTP. |
| AI Rejection Explanation | Uses Google Gemini to explain a rejection reason in simple English with corrective steps. |
| AI Pension Chatbot | Answers general questions about life certificates, with guardrails that direct users to their bank or pension authority for account-specific matters. |
| Certificate History | Displays every submission recorded under a given PPO number. |
| Pensioner Records | Lists registered demo pensioners with account numbers masked for display. |

---

## Technology Stack

| Category | Technology | Role in the Project |
|---|---|---|
| User Interface | Streamlit | Builds the complete web interface in Python, including navigation, forms, tables, and charts. |
| Data Processing | pandas | Reads database tables into data frames for the dashboard and for display tables. |
| Database | SQLite (sqlite3) | Stores pensioner records and certificate submissions in a single local file. |
| Generative AI | Google Gemini (google-genai SDK) | Produces plain-language explanations of rejections and answers general pension questions. |
| Configuration | python-dotenv | Loads API keys and email credentials from a local `.env` file. |
| Email | smtplib and email.message (standard library) | Sends rejection notifications through Gmail's SMTP server over a secure connection. |

---

## Screenshots

**Dashboard**

<img width="1920" height="1080" alt="Home_page" src="https://github.com/user-attachments/assets/521a7b7a-1462-469c-85ce-4f581729bf3f" />


**Submit or Resubmit a Certificate**

<img width="1920" height="1080" alt="submit_resubmit_certificate" src="https://github.com/user-attachments/assets/a8650b4d-d017-41af-8ef8-5c6605c1e6ef" />


**Rejection Explanation (Gemini)**
<img width="1920" height="1080" alt="AI_Rejections" src="https://github.com/user-attachments/assets/dde3949b-f041-4509-a453-12073524fec7" />


**Rejection Notification Email**
<img width="1600" height="837" alt="Rejection_Mail_WHY" src="https://github.com/user-attachments/assets/00fd2db2-73f5-4a5f-af44-60d178f52673" />


**AI Pension Chatbot**

<img width="1920" height="1080" alt="Penssion_chatbot" src="https://github.com/user-attachments/assets/c33c6c45-67a1-4958-bff6-f13d2ac6e47d" />


**Pensioner Records**

<img width="1920" height="1080" alt="Pensionner_records" src="https://github.com/user-attachments/assets/b2b983bc-1eec-4355-ae6c-c7502983c960" />


---

## System Architecture

The application is organized into a presentation layer (`app.py`) and a set of service modules, each responsible for one concern. The UI never talks to the database or the AI service directly; it calls the service functions instead.

```mermaid
flowchart LR
    U[Pensioner or Officer] --> UI[Streamlit UI - app.py]
    UI --> PS[pensioner_service.py]
    UI --> VS[verification_service.py]
    UI --> CS[certificate_service.py]
    UI --> GS[gemini_service.py]
    UI --> NS[notification_service.py]
    UI --> ES[email_service.py]
    PS --> DB[(SQLite pension.db)]
    VS --> DB
    CS --> DB
    GS --> G[Google Gemini API]
    ES --> SMTP[Gmail SMTP Server]
```

---

## Flowcharts

### 1. Certificate Submission and Verification

```mermaid
flowchart TD
    A[Enter registered PPO number] --> B{Pensioner found?}
    B -- No --> C[Show error and ask user to retry]
    B -- Yes --> D[Show registered profile]
    D --> E[Enter PPO, account number and IFSC]
    E --> F{All fields filled?}
    F -- No --> G[Show field error]
    F -- Yes --> H[verify_certificate]
    H --> I{Any mismatch?}
    I -- Yes --> J[Status set to REJECTED with reasons]
    I -- No --> K[Status set to APPROVED]
    J --> L[Save record to life_certificates]
    K --> L
    L --> M{Outcome}
    M -- REJECTED --> N[Show WhatsApp preview and email option]
    M -- APPROVED --> O[Show demo success message]
```

### 2. AI Rejection Explanation

```mermaid
flowchart TD
    A[Rejected result stored in session] --> B[Rejection reason displayed]
    B --> C[User clicks Explain this rejection]
    C --> D[explain_rejection builds the prompt]
    D --> E{GEMINI_API_KEY configured?}
    E -- No --> F[ValueError shown as an error message]
    E -- Yes --> G[Call Gemini generate_content]
    G --> H{Response contains text?}
    H -- Yes --> I[Explanation displayed to user]
    H -- No --> J[RuntimeError shown as an error message]
```

### 3. AI Pension Chatbot

```mermaid
flowchart TD
    A[User selects a suggestion or types a question] --> B{Question is empty?}
    B -- Yes --> C[Warning: enter a question first]
    B -- No --> D[generate_pension_guidance builds the prompt]
    D --> E[generate_ai_text applies system instruction]
    E --> F[Gemini generates the answer]
    F --> G[Answer displayed in the chat panel]
```

### 4. Rejection Notification by Email

```mermaid
flowchart TD
    A[User clicks Send email notification] --> B{Sender credentials in .env?}
    B -- No --> C[Return error: settings missing]
    B -- Yes --> D[Build EmailMessage]
    D --> E[Connect to smtp.gmail.com on port 587]
    E --> F[Start TLS and log in with app password]
    F --> G{Message sent?}
    G -- Yes --> H[Success message shown]
    G -- No --> I[Error message shown with reason]
```

### 5. Data Model

```mermaid
erDiagram
    PENSIONERS ||--o{ LIFE_CERTIFICATES : submits
    PENSIONERS {
        INTEGER pensioner_id PK
        TEXT name
        TEXT ppo_number UK
        TEXT date_of_birth
        TEXT bank_name
        TEXT account_number
        TEXT ifsc
        TEXT email
        TEXT mobile
    }
    LIFE_CERTIFICATES {
        INTEGER certificate_id PK
        INTEGER pensioner_id FK
        TEXT submitted_ppo
        TEXT submitted_account
        TEXT submitted_ifsc
        TEXT status
        TEXT rejection_reason
        TEXT submission_date
    }
```

---

## Methods and Functions Used

This section explains each function in the project, what it does, and why it was written that way.

### Service Modules

| File | Function | What It Does | Why It Is Used |
|---|---|---|---|
| `database.py` | `get_connection()` | Opens a connection to the SQLite file, creates the `database/` folder if needed, and turns on foreign-key enforcement. | Every module gets its connection from one place, so the database settings are defined once. Returning rows as `sqlite3.Row` makes them easy to convert to dictionaries. |
| `database.py` | `create_tables()` | Creates the `pensioners` and `life_certificates` tables if they do not already exist. | Uses `CREATE TABLE IF NOT EXISTS`, so it is safe to run every time the app starts. |
| `seed_data.py` | `insert_dummy_records()` | Inserts demonstration pensioner records. | Gives the app realistic data to work with. `INSERT OR IGNORE` prevents duplicate rows when the script is run again, because `ppo_number` is unique. |
| `pensioner_service.py` | `get_pensioner_by_ppo(ppo_number)` | Finds one pensioner by PPO number. Surrounding spaces are removed first. | Used by the submission page and the history page. The `?` placeholder keeps the query safe from SQL injection. |
| `pensioner_service.py` | `get_pensioner_by_id(pensioner_id)` | Finds one pensioner by internal ID. | A lookup helper for internal use. It is defined but not called by the current user interface. |
| `pensioner_service.py` | `get_all_pensioners()` | Returns all pensioners in a list of dictionaries. | Feeds the Pensioner Records table. Account numbers are masked later, at display time. |
| `verification_service.py` | `verify_certificate(pensioner, ppo, account, ifsc)` | Compares the submitted PPO, account number, and IFSC with the registered record. It builds a list of mismatch messages, sets the status to APPROVED or REJECTED, saves the attempt to the database, and returns the result. | This is the core business rule of the application. PPO and IFSC are compared without regard to letter case, which is how these codes are normally treated. The account number is compared exactly. Saving every attempt creates an audit trail that the history page and dashboard can use. |
| `certificate_service.py` | `get_certificate_history(pensioner_id)` | Returns all certificate submissions for one pensioner, newest first. | Powers the Certificate History page. |
| `certificate_service.py` | `get_all_certificates()` | Returns every submission joined with the pensioner's name and PPO number. | Intended for a report of all submissions. It is imported in `app.py` but is not currently shown in the user interface. |
| `gemini_service.py` | `generate_ai_text(prompt)` | Sends a prompt to Gemini with a fixed system instruction, a low temperature of 0.3, and a 700-token output limit. Raises a clear error if the key is missing or the response is empty. | Central place for all AI calls, so the settings and safety rules are consistent. A low temperature keeps answers steady and factual. The output limit keeps responses short. The system instruction prevents requests for OTPs, passwords, or Aadhaar numbers. |
| `gemini_service.py` | `explain_rejection(name, reason)` | Builds a structured prompt that asks for the cause of the failure, what the mismatch means, what to check, how to resubmit, and when to contact the bank. | A structured prompt produces consistent, complete explanations rather than free-form text. |
| `gemini_service.py` | `generate_pension_guidance(question)` | Wraps a general user question in a prompt that asks for plain language and tells the user to confirm account-specific matters with their bank or pension authority. | Keeps the chatbot helpful while preventing it from inventing official rules or claiming to check personal records. |
| `notification_service.py` | `generate_whatsapp_message(name, certificate_id, reason)` | Creates a formatted rejection message for copying to WhatsApp. | The project does not use the WhatsApp API. The message is generated as plain text so that it can be copied and sent manually. |
| `notification_service.py` | `generate_success_message(name, certificate_id)` | Creates a message for approved demonstration submissions. | Clearly states that the result is a demo check and not official approval. |
| `email_service.py` | `send_pension_email(receiver, name, certificate_id, reason)` | Builds an email with `EmailMessage`, connects to Gmail's SMTP server on port 587, starts TLS, logs in with an app password, and sends the message. Returns a success flag and a message. | Uses Python's standard library, so no extra dependency is needed. STARTTLS encrypts the connection, and the app password is read from `.env` rather than written in code. |

### Helper Functions in `app.py`

| Function | Purpose |
|---|---|
| `section(title, subtitle)` | Renders a consistent heading and subtitle on every page. |
| `profile_card(person)` | Displays the pensioner's name, registered PPO, bank, and IFSC in a reusable card. |
| `with_status_icons(df)` | Adds a visible label to the status column of a table so that approved and rejected rows are easy to distinguish. |

### Streamlit Methods

Streamlit runs the script from top to bottom each time the user interacts with the page. The following methods handle that model.

| Method | Why It Is Used |
|---|---|
| `st.set_page_config()` | Sets the browser title and uses the full width of the screen. |
| `st.markdown(..., unsafe_allow_html=True)` | Injects the custom CSS that gives the application its visual style and renders the styled cards. |
| `st.sidebar` and `st.radio()` | Provides the left-hand navigation menu, so each page is selected with one click. |
| `st.columns()` | Places metric cards side by side and arranges the lookup field and button on one line. |
| `st.metric()` | Shows the summary figures on the dashboard. |
| `st.dataframe()` | Displays submissions and pensioner records as sortable tables. |
| `st.bar_chart()` | Shows the approved and rejected counts as a simple chart. |
| `st.form()` and `st.form_submit_button()` | Groups the three input fields so they are submitted together in one action. |
| `st.session_state` | Remembers the selected pensioner and the latest result between clicks. Without it, the result would disappear as soon as the user clicked the email button. |
| `st.tabs()` | Separates the WhatsApp preview from the email option in the rejection panel. |
| `st.code()` | Shows the WhatsApp message in a box that is easy to copy. |
| `st.spinner()` | Displays a waiting indicator while Gemini generates a response. |
| `st.container(border=True)` | Groups related content into a bordered panel for a cleaner layout. |
| `st.button(on_click=...)` | Lets the suggestion buttons fill the question box in the chatbot. |

### Libraries and Standard Modules

| Library | Why It Is Used |
|---|---|
| `sqlite3` (standard library) | Built into Python and needs no server, which suits a self-contained demonstration. |
| `datetime` (standard library) | Records the exact time of each submission in a readable format. |
| `os` (standard library) | Builds file paths for the database and reads environment variables. |
| `smtplib` and `email.message` (standard library) | Send email without any third-party mail package. |
| `pandas` | Converts query results to tables and computes the dashboard counts. |
| `python-dotenv` | Keeps secrets such as the Gemini key and the Gmail app password out of the source code. |
| `google-genai` | Official Google SDK for the Gemini API. |

---

## Project Structure

```
Life_Certificate_GenAI/
├── app.py                    # Streamlit user interface and page routing
├── database.py               # Database connection and table creation
├── seed_data.py              # Inserts demonstration pensioner records
├── pensioner_service.py      # Pensioner lookups
├── verification_service.py   # Certificate verification and storage
├── certificate_service.py    # Submission history queries
├── gemini_service.py         # Google Gemini integration
├── notification_service.py   # Rejection and approval message templates
├── email_service.py          # Gmail SMTP email sending
├── requirements.txt          # Python dependencies
├── docs/
│   └── screenshots/          # Images used in this README
├── LICENSE
└── README.md
```

The `database/pension.db` file is created automatically the first time the application runs.

---

## Getting Started

### Prerequisites

- Python 3.10 or later
- A Google Gemini API key, available from Google AI Studio
- A Gmail account with an App Password, if email notifications are required

### Installation

1. Clone the repository.

   ```bash
   git clone https://github.com/<your-username>/Life_Certificate_GenAI.git
   cd Life_Certificate_GenAI
   ```

2. Create and activate a virtual environment.

   ```bash
   python -m venv venv
   # Windows
   venv\Scripts\activate
   # macOS / Linux
   source venv/bin/activate
   ```

3. Install the dependencies.

   ```bash
   pip install -r requirements.txt
   ```

### Configuration

Create a file named `.env` in the project root:

```env
GEMINI_API_KEY=your_gemini_api_key
GEMINI_MODEL=gemini-3.6-flash
SENDER_EMAIL=your_gmail_address@gmail.com
SENDER_APP_PASSWORD=your_16_character_app_password
```

| Variable | Required | Purpose |
|---|---|---|
| `GEMINI_API_KEY` | Yes, for AI features | Authenticates requests to the Gemini API. |
| `GEMINI_MODEL` | No | Selects the Gemini model. If omitted, the default in `gemini_service.py` is used. |
| `SENDER_EMAIL` | Yes, for email | The Gmail address that sends notifications. |
| `SENDER_APP_PASSWORD` | Yes, for email | A Gmail App Password. A regular account password will not work. |

Do not commit the `.env` file to version control. Add it to `.gitignore`.

### Initialize the Database and Demo Data

```bash
python seed_data.py
```

This creates the database and its tables, then inserts the demonstration pensioners.

### Run the Application

```bash
streamlit run app.py
```

The application opens in the browser at `http://localhost:8501`.

---

## Usage Guide

**Testing a successful submission**

1. Open **Submit / Resubmit Certificate**.
2. Enter a registered PPO number from the demonstration records and click **Find pensioner**.
3. Leave the pre-filled details unchanged and click **Submit life certificate**.
4. The result is marked as a local demo check that passed.

**Testing a rejected submission**

1. Find a pensioner as above.
2. Change the bank account number or the IFSC code to a different value and submit.
3. The submission is rejected and the exact mismatch is listed.
4. Use the **WhatsApp preview** tab to view the notification message, or the **Email notification** tab to send it.
5. Open **AI Rejection Explanation** and click **Explain this rejection** to receive a plain-language explanation.

**Using the chatbot**

Open **AI Pension Chatbot**, select a suggested question or type your own, and click **Get answer**.

**Reviewing history**

Open **Certificate History**, enter a PPO number, and click **View history** to see all past submissions for that pensioner.

---

## Database Schema

The application uses two related tables.

| Table | Purpose | Key Columns |
|---|---|---|
| `pensioners` | Registered pensioner records used as the reference for verification. | `pensioner_id` (primary key), `ppo_number` (unique), `account_number`, `ifsc` |
| `life_certificates` | One row for every submission attempt, with its outcome. | `certificate_id` (primary key), `pensioner_id` (foreign key), `status`, `rejection_reason`, `submission_date` |

Foreign-key enforcement is turned on for every connection, so a certificate cannot be recorded for a pensioner who does not exist.

---

## Security and Privacy Considerations

- **Secrets are kept out of the code.** API keys and email credentials are read from the `.env` file.
- **SQL injection is prevented.** All database queries use parameter placeholders (`?`) rather than string formatting.
- **Account numbers are masked in the interface.** The Pensioner Records page displays only the last four digits.
- **The AI assistant is restricted.** Its system instruction forbids requests for OTPs, passwords, Aadhaar numbers, and full bank credentials, and tells it not to invent official rules.
- **Email uses an encrypted connection.** STARTTLS is required before the login is sent.

The following points should be addressed before any real-world use:

- The database stores account numbers in plain text. Production systems should encrypt sensitive fields and restrict access to them.
- The application has no user login or role-based access control.
- The demonstration data includes personal contact details. Replace it with synthetic data before sharing the project publicly.

---

## Limitations

- This is a demonstration. Verification uses simple field matching and does not represent the rules of any pension authority.
- Outcomes are stored locally in SQLite and are not synchronized with any bank or government system.
- WhatsApp messages are generated as text for manual sending; no WhatsApp integration is included.
- The chatbot and rejection explanations depend on the availability of the Gemini API.
- The `requirements.txt` file does not pin package versions. Pinning them is recommended for reproducible installations.

---

## Future Enhancements

- User authentication with separate roles for pensioners and bank officers
- Encryption of stored account numbers and personal data
- Automated reminders before the annual certificate due date
- Document upload with optical character recognition for supporting evidence
- Automated testing for the verification rules
- Docker support for simpler deployment

---

## License

This project is licensed under the **MIT License**. See the [LICENSE](LICENSE) file for details.

---

## Author

**Sumonta Kolley**
Copyright (c) 2026 Sumonta Kolley
