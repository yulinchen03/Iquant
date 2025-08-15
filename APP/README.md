# Portfolio Dashboard - Flask Version

A dark-themed portfolio tracking dashboard built with Flask and vanilla JavaScript.

## Features

- **Portfolio Overview**: Track current value, status, and historical performance
- **Interactive Charts**: Line chart showing portfolio value over time
- **Trading Plans**: View and download trading plans by date
- **Dark Theme**: Black background with light green accents
- **Responsive Design**: Works on desktop and mobile devices

## Setup

1. Install dependencies:
\`\`\`bash
pip install -r requirements.txt
\`\`\`

2. Run the Flask application:
\`\`\`bash
python app.py
\`\`\`

3. Open your browser and navigate to `http://localhost:5000`

## API Endpoints

- `GET /api/portfolio` - Get portfolio status and historical data
- `GET /api/analysis` - Run portfolio analysis
- `GET /api/plans?date=YYYY-MM-DD` - Get trading plans for a specific date
- `GET /api/download/<ticker>/<filename>` - Download trading plan PDF

## Project Structure

\`\`\`
portfolio-dashboard/
├── app.py                 # Flask application
├── templates/
│   ├── base.html         # Base template
│   └── dashboard.html    # Main dashboard template
├── static/               # Static files (CSS, JS, images)
├── requirements.txt      # Python dependencies
└── README.md            # This file
\`\`\`

## Customization

- Update the mock data in `app.py` to connect to your actual data sources
- Modify the styling in the templates to match your brand
- Add authentication and user management as needed
- Implement actual PDF file serving for trading plans
