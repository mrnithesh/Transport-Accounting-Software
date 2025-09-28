# Transport Accounting & Management System

A lightweight, offline-first accounting and management system specifically designed for small to medium transport companies.

## Features

- **Vehicle Management**: Track vehicle details, FC/Insurance due dates
- **Trip Management**: Record trips with real-time profit/loss calculation
- **Financial Tracking**: Monitor bookings, expenses, and collections
- **Maintenance Management**: Track service history and schedules
- **Reporting**: Generate various reports and analytics
- **Windows 11 Style UI**: Modern, intuitive interface

## Quick Start

### Prerequisites
- Python 3.8 or higher
- Windows 10/11 (recommended)

### Installation

1. **Activate the virtual environment:**
   ```bash
   .venv\Scripts\activate
   ```

2. **Install dependencies:**
   ```bash
   uv pip install -r requirements.txt
   ```

3. **Run the application:**
   ```bash
   python run.py
   ```

4. **Access the application:**
   - Open your browser and go to: `http://localhost:5000`
   - Default login: `admin` / `admin`

## Usage

### First Time Setup

1. **Login** with the default credentials (admin/admin)
2. **Add Vehicles** - Go to Vehicles section and add your fleet
3. **Record Trips** - Start adding trip data with financial details
4. **Set up Maintenance** - Track service schedules and costs

### Key Features

#### Dashboard
- Overview of key metrics
- Recent trips summary
- Due document alerts
- Quick action buttons

#### Trip Management
- Add new trips with route details
- Track booking amounts and expenses
- Real-time profit/loss calculation
- Multiple stops support

#### Vehicle Management
- Register vehicles with details
- Track FC and Insurance due dates
- Monitor vehicle status
- Service history tracking

#### Reports
- Trip-wise reports
- Monthly profit analysis
- Vehicle performance metrics
- Maintenance summaries

## Database

The application uses SQLite for local storage. The database file (`transport.db`) is created automatically on first run.

### Database Schema
- **Users**: Authentication and roles
- **Vehicles**: Vehicle registration and compliance
- **Trips**: Trip data and financial transactions
- **Expenses**: Categorized cost tracking
- **Maintenance**: Service history and schedules
- **Collections**: Payment tracking

## File Structure

```
transport_accounting/
├── app.py                 # Main Flask application
├── run.py                # Startup script
├── config.py             # Configuration settings
├── requirements.txt      # Dependencies
├── database/
│   ├── models.py        # Database models and operations
│   └── schema.sql       # Database schema
├── static/
│   ├── css/
│   │   └── style.css    # Windows 11 styling
│   └── js/
│       └── main.js      # Core functionality
├── templates/
│   ├── base.html        # Base template
│   ├── login.html       # Login page
│   ├── dashboard.html   # Main dashboard
│   ├── vehicles.html    # Vehicle management
│   ├── trips.html       # Trip management
│   ├── maintenance.html # Maintenance tracking
│   └── reports.html     # Reports and analytics
└── utils/
    └── __init__.py      # Utility functions
```

## Configuration

Edit `config.py` to customize:
- Secret key for sessions
- Database path
- Debug mode
- Default admin credentials

## Development

### Adding New Features
1. Update database schema in `database/schema.sql`
2. Add models in `database/models.py`
3. Create routes in `app.py`
4. Add templates in `templates/`
5. Update JavaScript in `static/js/main.js`

### Testing
- The application runs in debug mode by default
- Check console for error messages
- Use browser developer tools for frontend debugging

## Deployment

### Standalone Executable
Use PyInstaller to create a standalone executable:

```bash
pip install pyinstaller
pyinstaller --onefile --windowed run.py
```

### Local Network Deployment
- Change host from `0.0.0.0` to your local IP
- Access from other devices on the same network

## Troubleshooting

### Common Issues

1. **Port already in use**
   - Change port in `run.py` (e.g., port=5001)

2. **Database errors**
   - Delete `transport.db` to reset database
   - Check file permissions

3. **Login issues**
   - Default credentials: admin/admin
   - Check database connection

4. **Static files not loading**
   - Ensure `static/` folder exists
   - Check file paths in templates

### Support

For issues and questions:
- Check the console output for error messages
- Verify all dependencies are installed
- Ensure Python 3.8+ is being used
