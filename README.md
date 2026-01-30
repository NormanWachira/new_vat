# VAT Mate - VAT Management System

A comprehensive web-based Value Added Tax (VAT) tracking and reporting application designed for Kenyan businesses to streamline VAT compliance with Kenya Revenue Authority (KRA) requirements.

## Overview

VAT Mate is a Flask-based web application that helps businesses track VAT on sales and purchases, calculate net VAT liability, and generate KRA-compliant tax reports. The system is specifically designed for Kenya's tax environment with support for KRA PIN validation and official tax forms.

## Features

### 🔐 Authentication & User Management
- **User Registration**: Create secure accounts with password hashing using bcrypt
- **User Login**: Secure login with Flask-Login session management
- **Profile Management**: Store business name and KRA PIN for tax compliance
- **Session Security**: Automatic redirects for unauthorized access

### 📊 VAT Tracking
- **Sales Recording**: Track output VAT on customer sales with:
  - Item/service description
  - Taxable amount (pre-VAT)
  - Automatic 16% VAT calculation
  - Customer PIN reference
- **Purchase Recording**: Track input VAT on supplier purchases with:
  - Item/service description
  - Taxable amount (pre-VAT)
  - Automatic 16% VAT calculation
  - Supplier PIN reference
  - Invoice number tracking

### 📈 Dashboard & Reporting
- **Monthly Dashboard**: View VAT summary by month and year including:
  - Total output VAT (sales)
  - Total input VAT (purchases)
  - Net VAT payable or refundable
- **Flexible Filtering**: Filter records by month and year
- **Detailed Reports Page**: Browse all sales and purchase transactions with delete functionality

### 📄 Export & Compliance
- **PDF Export**: Generate KRA VAT3 Monthly Tax Return Summary with:
  - Taxpayer information
  - Business name and KRA PIN
  - VAT calculation summary
  - Professional formatting for tax authority submission
- **Excel Export**: Export transaction data in Excel format with separate sheets for:
  - Sales (Output VAT) data
  - Purchases (Input VAT) data
  - KRA-formatted columns for compliance

### ⚙️ Settings
- **Business Profile**: Update business name and KRA PIN
- **Persistent Storage**: All changes automatically saved to database

## Project Structure

```
vat/
├── app.py                 # Flask application initialization
├── models.py              # SQLAlchemy database models (User, Purchase, Sale)
├── routes.py              # All application routes and logic
├── seed.py                # Demo data generator
├── requirements.txt       # Python dependencies
├── instance/              # Database and instance files
├── static/
│   ├── css/
│   │   └── style.css      # Styling for the application
│   └── js/
│       └── script.js      # Client-side JavaScript
└── templates/             # HTML templates
    ├── base.html          # Base template with navigation
    ├── login.html         # User login page
    ├── register.html      # User registration page
    ├── dashboard.html     # VAT summary dashboard
    ├── add_record.html    # Form to add sales/purchases
    ├── reports.html       # Transaction history page
    └── settings.html      # User profile settings
```

## Database Schema

### User Model
- `id` - Primary key
- `username` - Unique username (required)
- `password` - Hashed password (required)
- `business_name` - Business name for KRA compliance
- `kra_pin` - Kenya Revenue Authority PIN
- **Relationships**: One-to-many with Purchase and Sale records

### Purchase Model
- `id` - Primary key
- `item_name` - Description of purchased item/service
- `amount_before_vat` - Taxable amount (KES)
- `vat_amount` - Calculated VAT (16% of amount)
- `supplier_pin` - Supplier's KRA PIN
- `invoice_number` - Supplier invoice reference
- `date` - Transaction date
- `user_id` - Foreign key to User (owner)

### Sale Model
- `id` - Primary key
- `item_name` - Description of sold item/service
- `amount_before_vat` - Taxable amount (KES)
- `vat_amount` - Calculated VAT (16% of amount)
- `customer_pin` - Customer's KRA PIN
- `date` - Transaction date
- `user_id` - Foreign key to User (owner)

## Technology Stack

### Backend
- **Framework**: Flask 3.1.2
- **Database**: SQLite (vatmate.db)
- **ORM**: SQLAlchemy 2.0.46
- **Authentication**: Flask-Login 0.6.3, bcrypt 5.0.0

### Frontend
- **Templating**: Jinja2 3.1.6
- **Styling**: CSS3
- **JavaScript**: Vanilla JavaScript

### Export & Reporting
- **PDF Generation**: ReportLab 4.4.9
- **Excel Generation**: Pandas 3.0.0, openpyxl
- **Data Processing**: NumPy 2.4.1

### Dependencies
See [requirements.txt](requirements.txt) for complete list including:
- Flask-Bcrypt 1.0.1 (password hashing)
- Flask-SQLAlchemy 3.1.1 (database ORM)
- Flask-Migrate 4.1.0 (database migrations)
- Werkzeug 3.1.5 (WSGI utility library)

## Installation & Setup

### Prerequisites
- Python 3.8+
- pip (Python package manager)
- Virtual environment (recommended)

### Steps

1. **Clone the repository** (if applicable)
   ```bash
   cd /home/norman/projects/norman_projects/vat
   ```

2. **Create and activate virtual environment**
   ```bash
   python3 -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Initialize the database**
   ```bash
   python app.py
   ```
   This will create the SQLite database at `instance/vatmate.db`

5. **Load demo data (optional)**
   ```bash
   python seed.py
   ```
   Creates a demo user with:
   - Username: `Norman_Business_Ltd`
   - Password: `admin123`
   - 16 months of sample transaction data (Jan 2025 - Apr 2026)

6. **Run the application**
   ```bash
   python app.py
   ```
   The application will be available at `http://localhost:5000`

## Usage Guide

### User Registration & Login
1. Visit the homepage and click "Register"
2. Create a new account with username and password
3. Login with your credentials
4. You will be redirected to the dashboard

### Recording Transactions
1. Click "Add Record" in the navigation menu
2. Select transaction type (Sale or Purchase)
3. Enter item description and taxable amount (pre-VAT)
4. Enter PIN reference (customer for sales, supplier for purchases)
5. For purchases, optionally add invoice number
6. VAT is automatically calculated at 16%
7. Click "Save Record"

### Viewing Dashboard
1. Go to "Dashboard" to see VAT summary
2. Use month and year filters to view specific periods
3. View totals for:
   - Output VAT (sales tax collected)
   - Input VAT (tax paid on purchases)
   - Net VAT (payable if positive, refundable if negative)

### Managing Records
1. Go to "Reports" to view all transactions
2. View detailed transaction history with dates and amounts
3. Delete individual records using the delete button

### Updating Profile
1. Click "Settings" in navigation
2. Enter business name (required for KRA compliance)
3. Enter KRA PIN (required for tax returns)
4. Click "Update Profile"

### Exporting Reports
1. From dashboard or reports page, use export buttons:
   - **Export as PDF**: Generates KRA VAT3 summary form
   - **Export as Excel**: Generates detailed transaction list for records

## Key Routes

| Route | Method | Purpose |
|-------|--------|---------|
| `/` | GET/POST | Login page |
| `/register` | GET/POST | User registration |
| `/logout` | GET | Logout user |
| `/dashboard` | GET | VAT summary dashboard with monthly filter |
| `/add_record` | GET/POST | Record sales or purchase transaction |
| `/reports` | GET | View all transactions |
| `/delete_sale/<id>` | GET | Delete a sale record |
| `/delete_purchase/<id>` | GET | Delete a purchase record |
| `/export_pdf` | GET | Download PDF tax return summary |
| `/export_excel` | GET | Download Excel transaction report |
| `/settings` | GET/POST | Update user profile |

## Security Features

- **Password Hashing**: Bcrypt with salt for secure password storage
- **Session Management**: Flask-Login for secure user sessions
- **CSRF Protection**: Integrated through Werkzeug
- **SQL Injection Protection**: SQLAlchemy parameterized queries
- **Authentication Checks**: `@login_required` decorators on protected routes
- **User Data Isolation**: Each user can only access their own records

## Configuration

Key settings in `app.py`:
```python
app.config['SECRET_KEY'] = 'your-secret-key-here'  # Change in production!
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///vatmate.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
```

### For Production:
1. **Change SECRET_KEY** to a strong, random value
2. **Use environment variables** for sensitive config
3. **Switch to PostgreSQL** instead of SQLite
4. **Set `debug=False`** in app.run()
5. **Use a production WSGI server** like Gunicorn

## VAT Calculation

The application uses Kenya's standard VAT rate:
- **VAT Rate**: 16% (standard)
- **Formula**: `VAT Amount = Taxable Amount × 0.16`
- **Net VAT**: `Output VAT - Input VAT`

## Demo Data

The `seed.py` script generates:
- 1 demo user: `Norman_Business_Ltd` (password: `admin123`)
- 16 months of transaction history (Jan 2025 - Apr 2026)
- 16 sales records with varying amounts
- 16 purchase records with invoice numbers
- Realistic KRA PIN formats for customers and suppliers

## Troubleshooting

### Database Error on First Run
- Ensure the `instance/` directory exists
- Delete `instance/vatmate.db` and restart the app if corruption occurs

### Import Errors
- Verify all packages in `requirements.txt` are installed
- Try: `pip install --upgrade -r requirements.txt`

### Login Issues
- Ensure you've registered an account first
- Check that the database file exists in `instance/`

### Export Fails
- Verify all export dependencies are installed: `pandas`, `reportlab`, `openpyxl`
- Check that the user profile (business name & KRA PIN) is set in settings

## Future Enhancements

Potential features for future versions:
- KRA API integration for direct compliance submission
- Multi-period VAT reconciliation
- Quarterly and annual reporting
- Email report delivery
- Advanced analytics and trends
- Mobile app version
- Multi-user team collaboration
- Audit trail and transaction history
- Custom tax rate support

## License

Not specified. Please add appropriate license information if applicable.

## Support & Contact

For issues or questions regarding this VAT tracking system, please refer to the code comments or reach out to the development team.

---

**Note**: This application is designed specifically for Kenyan tax compliance. Ensure you have the latest KRA requirements and consult with a tax professional for compliance matters.

**Last Updated**: January 2026
