Master Prompt – AI-Assisted Certificate Verification Portal

Project Title:
AI-Assisted Certificate Verification Portal

Objective

Build a modern, full-stack web application that verifies digital certificates using QR code validation, document metadata analysis, OCR, and AI-assisted consistency checks. The system should help organizations identify potentially suspicious certificates and maintain a verification history.

Do not use any CSV datasets. All data must come from user uploads and database records.

Tech Stack

Frontend

HTML5
CSS3
JavaScript
Bootstrap 5

Backend

Python
Flask

Database

MongoDB (PyMongo)

Libraries

PyMongo
OpenCV
Pillow
pytesseract
qrcode
pyzbar
reportlab
python-dotenv

AI

Google Gemini API (for document consistency analysis)
Authentication

Create three roles:

Admin
Login
Manage organizations
View uploaded certificates
View verification reports
View suspicious certificates
Dashboard
Organization
Login
Generate certificates
Generate secure QR codes
Upload certificate records
Manage issued certificates
User
Register/Login
Upload certificate
Verify certificate
Download verification report
View verification history
Modules
1. Authentication
Register
Login
Forgot Password
Logout
2. Certificate Upload

Allow upload of

PDF
JPG
PNG

Store

Candidate Name
Certificate ID
Course Name
Organization
Date
QR Data
File
3. OCR Extraction

Automatically extract

Name
Date
Organization
Certificate ID

using Tesseract OCR.

4. QR Verification

Read QR code.

If QR exists

Verify

Certificate ID
Organization
Date

against MongoDB.

Show

Verified

or

QR Not Found

5. AI Consistency Check

Send extracted text to Gemini.

Ask AI to

Compare extracted information
Find inconsistencies
Detect suspicious formatting
Detect mismatched names
Detect altered dates
Detect unusual fonts/layout
Explain why it appears suspicious

Return

Risk Score

0–100

Status

Verified

Suspicious

Needs Manual Review

6. Metadata Analysis

Check

Creation date

Modification date

Author

Software used

PDF metadata

Flag suspicious metadata.

7. Verification Dashboard

Show

Total Certificates

Verified

Suspicious

Pending

Recent Uploads

Charts

Pie Chart

Bar Chart

Line Chart

8. Verification History

Store

User

Date

Certificate

Result

Risk Score

Download Report

9. PDF Report

Generate

Verification Report

Include

Certificate Preview

Extracted Text

QR Status

Metadata

AI Findings

Risk Score

Final Result

Download PDF

10. Admin Dashboard

Manage

Users

Organizations

Certificates

Verification Logs

Statistics

MongoDB Collections

users

organizations

certificates

verification_history

reports

Pages

Home

About

Login

Register

Dashboard

Upload Certificate

Verify Certificate

Verification Result

History

Admin Dashboard

Reports

Contact

UI Requirements

Modern Glassmorphism UI

Responsive

Dark Mode

Animations

Bootstrap Cards

Sidebar Dashboard

Progress Indicators

Icons

Professional Color Palette

Folder Structure
project/

app.py

config.py

database.py

models/

routes/

templates/

static/

uploads/

utils/

ai_verification.py

ocr.py

qr_reader.py

metadata.py

report_generator.py

requirements.txt

README.md
Extra Features
QR Code Generator
Email Verification
Download Verification Certificate
Search by Certificate ID
Search by Name
Certificate Preview
Export Reports
Activity Logs
Notification System
Expected Output

Develop a complete professional website with clean, modular Python code, comments for every function, responsive frontend, MongoDB integration, AI-assisted verification, OCR extraction, QR validation, PDF report generation, and dashboards for Admin, Organization, and User.
