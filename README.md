# Trail Maintenance Coalition Website

A Flask-based web application for managing a non-profit trail maintenance organization. This website allows users to make donations, log volunteer hours, report trail issues, and view trail information.

## Features

- **Donation System**: Integrated Stripe payment processing for accepting donations
- **Volunteer Hour Tracking**: Form for volunteers to log their hours worked
- **Issue Reporting**: System for reporting and tracking trail maintenance issues
- **Trail Information**: Admin-editable pages for displaying trail details
- **Admin Panel**: Flask-Admin interface for managing all data
- **Public Dashboard**: Display of donations, volunteers, and statistics

## Technology Stack

- **Backend**: Flask (Python web framework)
- **Database**: SQLite with SQLAlchemy ORM
- **Admin Panel**: Flask-Admin
- **Payment Processing**: Stripe
- **Frontend**: Bootstrap 5, HTML/CSS/JavaScript
- **Forms**: Flask-WTF with WTForms

## Installation

### Prerequisites

- Python 3.8 or higher
- pip (Python package manager)

### Setup Steps

1. **Clone or download this repository**

2. **Create a virtual environment** (recommended):
   ```bash
   python -m venv venv
   ```

3. **Activate the virtual environment**:
   - On Windows:
     ```bash
     venv\Scripts\activate
     ```
   - On macOS/Linux:
     ```bash
     source venv/bin/activate
     ```

4. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

5. **Set up environment variables**:
   
   Create a `.env` file in the root directory with the following variables:
   ```
   SECRET_KEY=your-secret-key-here
   STRIPE_PUBLISHABLE_KEY=pk_test_your_publishable_key
   STRIPE_SECRET_KEY=sk_test_your_secret_key
   STRIPE_WEBHOOK_SECRET=whsec_your_webhook_secret
   ```
   
   **Note**: For development, you can use Stripe test keys. Get them from your [Stripe Dashboard](https://dashboard.stripe.com/test/apikeys).
   
   **Important**: Change the `SECRET_KEY` to a random string for production. You can generate one using:
   ```python
   import secrets
   print(secrets.token_hex(32))
   ```

6. **Initialize the database**:
   
   The database will be created automatically when you first run the application. The database file will be created in the `instance/` directory.

7. **Run the application**:
   ```bash
   python run.py
   ```

8. **Access the website**:
   - Main site: http://localhost:5000
   - Admin panel: http://localhost:5000/admin
     - Default username: `admin`
     - Default password: `admin`
     - **IMPORTANT**: Change the admin password in production! Edit `app/admin.py` and update the `ADMIN_PASSWORD_HASH`.

## Stripe Setup

### Getting Stripe API Keys

1. Sign up for a [Stripe account](https://stripe.com) (free for testing)
2. Go to the [Stripe Dashboard](https://dashboard.stripe.com)
3. Switch to "Test mode" (toggle in the top right)
4. Navigate to Developers > API keys
5. Copy your Publishable key and Secret key
6. Add them to your `.env` file

### Setting up Webhooks (Optional but Recommended)

For production, you should set up Stripe webhooks to ensure donations are properly recorded:

1. In Stripe Dashboard, go to Developers > Webhooks
2. Click "Add endpoint"
3. Set the endpoint URL to: `https://yourdomain.com/webhook`
4. Select events: `checkout.session.completed`
5. Copy the webhook signing secret to your `.env` file as `STRIPE_WEBHOOK_SECRET`

For local development, you can use [Stripe CLI](https://stripe.com/docs/stripe-cli) to forward webhooks:
```bash
stripe listen --forward-to localhost:5000/webhook
```

## Admin Panel

The admin panel provides a user-friendly interface to manage:

- **Donations**: View and edit donation records
- **Volunteer Hours**: Manage volunteer hour entries
- **Issues**: Update issue status (open/resolved)
- **Trail Information**: Add and edit trail details

### Accessing the Admin Panel

1. Navigate to http://localhost:5000/admin
2. Login with:
   - Username: `admin`
   - Password: `admin`

**Security Note**: The default admin credentials are for development only. Before deploying to production:

1. Change the admin password in `app/admin.py`:
   ```python
   ADMIN_USERNAME = 'your_username'
   ADMIN_PASSWORD_HASH = generate_password_hash('your_secure_password')
   ```

2. Consider implementing more robust authentication (e.g., Flask-Login with a User model)

## Project Structure

```
trail-non-profit-website/
├── app/
│   ├── __init__.py          # Flask app factory
│   ├── models.py            # Database models
│   ├── routes.py            # Application routes
│   ├── admin.py             # Flask-Admin configuration
│   ├── forms.py             # WTForms for forms
│   ├── stripe_config.py     # Stripe integration
│   ├── templates/           # HTML templates
│   │   ├── base.html
│   │   ├── index.html
│   │   ├── donations.html
│   │   ├── donate.html
│   │   ├── issues.html
│   │   ├── volunteer.html
│   │   ├── trails.html
│   │   └── admin/
│   │       └── login.html
│   └── static/              # Static files
│       ├── css/
│       │   └── style.css
│       └── js/
│           └── main.js
├── instance/                # Database and instance files
│   └── database.db          # SQLite database (created automatically)
├── config.py                # Configuration settings
├── requirements.txt         # Python dependencies
├── run.py                   # Application entry point
└── README.md                # This file
```

## Usage

### Making a Donation

1. Navigate to the "Donations & Volunteers" page
2. Click "Make a Donation"
3. Enter the donation amount and optional information
4. Complete the payment through Stripe's secure checkout

### Logging Volunteer Hours

1. Go to the "Volunteer" page
2. Fill out the form with your name, hours worked, date, and description
3. Submit the form to log your hours

### Reporting an Issue

1. Visit the "Report Issue" page
2. Fill out the issue form with details about the problem
3. Submit to report the issue (it will appear in the issues list)

### Viewing Trail Information

1. Go to the "Trails" page
2. View all available trail information
3. Admins can add/edit trails through the admin panel

## Deployment

### Production Considerations

1. **Environment Variables**: Never commit your `.env` file. Use environment variables or a secure secrets manager.

2. **Database**: For production, consider using PostgreSQL instead of SQLite:
   - Update `config.py` to use PostgreSQL connection string
   - Install `psycopg2` or `psycopg2-binary` package

3. **Secret Key**: Generate a strong secret key:
   ```python
   import secrets
   secrets.token_hex(32)
   ```

4. **Admin Password**: Change the default admin password before deployment.

5. **HTTPS**: Always use HTTPS in production. Stripe requires HTTPS for live payments.

6. **Debug Mode**: Set `debug=False` in `run.py` for production.

### Deployment Options

- **Heroku**: Easy deployment with PostgreSQL addon
- **PythonAnywhere**: Simple hosting for Python apps
- **DigitalOcean**: VPS with more control
- **AWS/GCP/Azure**: Cloud platforms with various options

## Troubleshooting

### Database Issues

If you encounter database errors:
```bash
# Delete the database and recreate it
rm instance/database.db
python run.py
```

### Stripe Payment Issues

- Ensure your Stripe keys are correct in `.env`
- Check that you're using test keys in test mode
- Verify the webhook secret if using webhooks

### Import Errors

Make sure you're running from the project root directory and your virtual environment is activated.

## Contributing

This is a project for a non-profit organization. If you'd like to contribute improvements, please ensure:

1. Code follows Python PEP 8 style guidelines
2. All features are tested
3. Documentation is updated

## License

This project is for non-profit use. Please respect the organization's mission and goals.

## Support

For issues or questions, please contact the organization administrators.

---

**Note**: This application is designed for a non-profit trail maintenance coalition. All features are focused on supporting trail maintenance, volunteer coordination, and community engagement.

