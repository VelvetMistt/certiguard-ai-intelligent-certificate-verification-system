# CertiGuard AI – Intelligent Certificate Verification

A full-stack Flask project for AI-assisted certificate verification featuring:

- User registration and login
- Role-based access (Admin, Organization, User)
- Certificate upload and analysis
- QR code detection
- OCR text extraction
- Metadata inspection
- AI-style consistency scoring
- Certificate generation for organizations
- Verification dashboard and history views

## Getting Started

1. Copy `.env.example` to `.env`.
2. Update `.env` with your `MONGO_URI` and a secure `SECRET_KEY`.
3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
4. Run the app:
   ```bash
   python app.py
   ```
5. Open the browser at `http://127.0.0.1:5000`.

## Project Structure

- `app.py` — Flask application routes and authentication
- `helpers.py` — OCR, QR, metadata analysis, and certificate generation
- `templates/` — Bootstrap-based HTML templates
- `static/css/style.css` — custom UI styling
- `static/js/main.js` — dashboard chart rendering
- `.env.example` — environment variable template
- `requirements.txt` — Python package list

## Notes

- This implementation uses simulated AI review logic and local OCR.
- Real Gemini / AI API integration can be added in `helpers.py`.
- Ensure MongoDB is available locally or update `MONGO_URI` accordingly.
