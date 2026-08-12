# FinSight - Personal Finance & Investment Intelligence Platform

![Python](https://img.shields.io/badge/Python-3.8%2B-blue)
![SQLite](https://img.shields.io/badge/SQLite-Database-green)
![Tkinter](https://img.shields.io/badge/Tkinter-GUI-red)

FinSight is a comprehensive personal finance and investment management platform built with Python. It helps users track income, expenses, investments, and financial goals with AI-powered insights and smart notifications.

## ✨ Features

### Core Features
- 💰 **Income Management** - Track multiple income sources with recurring income support
- 💸 **Expense Tracking** - Categorize and monitor expenses with detailed analytics
- 📋 **Budget Management** - Set category-wise budgets with real-time alerts
- 📈 **Investment Portfolio** - Monitor investments with profit/loss calculations
- 🎯 **Financial Goals** - Set and track progress towards financial goals
- 📊 **AI-Powered Analytics** - Get intelligent insights and recommendations
- 🔔 **Smart Notifications** - Budget alerts, investment alerts, and goal reminders
- 📄 **Report Generation** - Export comprehensive reports in PDF and Excel formats
- 🏥 **Financial Health Score** - Get a comprehensive score (0-100) with detailed analysis

### Additional Features
- 👤 **User Profile Management** - Customize your financial profile
- 🔐 **Secure Authentication** - Password hashing with bcrypt
- 🔑 **Password Reset** - OTP-based password recovery
- 👨‍💼 **Admin Panel** - User management for administrators
- 🌙 **Dark/Light Mode** - Theme switching support
- 📱 **Responsive Design** - Modern, intuitive GUI with CustomTkinter

## 🛠️ Technology Stack

- **Language**: Python 3.8+
- **Web Framework**: Flask (with Gunicorn for production)
- **Frontend**: HTML5, CSS3, Bootstrap 5, Font Awesome
- **Database**: SQLite3
- **Security**: bcrypt for password hashing
- **Email**: SMTP with Gmail integration
- **Reports**: ReportLab (PDF), OpenPyXL (Excel)
- **Analytics**: Pandas, NumPy, scikit-learn
- **Charts**: Matplotlib
- **Deployment**: Render (via render.yaml + Procfile)

## 📦 Installation

### Prerequisites

- Python 3.8 or higher
- pip package manager

### Setup Instructions

1. **Clone the repository**
   ```bash
   git clone https://github.com/yourusername/FinSight.git
   cd FinSight
   ```

2. **Create virtual environment** (recommended)
   ```bash
   python -m venv venv
   
   # Windows
   venv\Scripts\activate
   
   # Linux/Mac
   source venv/bin/activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Configure environment variables**
   
   Create a `.env` file in the root directory:
   ```env
   EMAIL=your-email@gmail.com
   APP_PASSWORD=your-app-password
   ```
   
   **Note**: For Gmail, use an [App Password](https://support.google.com/accounts/answer/185833) instead of your regular password.

5. **Run the application**
   ```bash
   python app.py
   ```

## 🚀 Deployment on Render

### Quick Deploy

1. **Create a Render account** at [render.com](https://render.com)

2. **Create a new Web Service**
   - Connect your GitHub/GitLab repository
   - Select the `REGISTRATION_FORM/` directory as the root
   - Set **Build Command**: `pip install -r requirements.txt`
   - Set **Start Command**: `gunicorn app:app`
   - Set **Environment**: Python 3

3. **Configure Environment Variables** in the Render dashboard:
   - `SECRET_KEY` - A strong random secret key (Render can auto-generate this)
   - `EMAIL` - Your Gmail address (for password reset emails)
   - `APP_PASSWORD` - Your Gmail App Password

4. **Deploy** - Click "Create Web Service" and Render will automatically build and deploy your app!

### Deployment Files

The following files are included for Render deployment:

- **`render.yaml`** - Render deployment configuration
- **`Procfile`** - Specifies the start command (`web: gunicorn app:app`)
- **`requirements.txt`** - Python dependencies (Flask, gunicorn, bcrypt, etc.)

### Local Testing

To test locally before deploying:

```bash
# Install dependencies
pip install -r requirements.txt

# Set environment variables
set SECRET_KEY=your-secret-key
set EMAIL=your-email@gmail.com
set APP_PASSWORD=your-app-password

# Run the app
python app.py
# Or with gunicorn (production-like)
gunicorn app:app
```

Visit `http://localhost:5000` to access the app.

## 🔒 Security & Privacy


### Protected Files (Not Uploaded to GitHub)

The following files are excluded from version control via `.gitignore`:

- `.env` - Environment variables with sensitive credentials
- `users.db` - Local database with user data
- `email_config.py` - Email configuration (imports from .env)
- `__pycache__/` - Python cache files
- `*.pyc` - Compiled Python files
- `.vscode/` - IDE configuration
- `venv/` - Virtual environment
- `*.log` - Log files
- `tempCodeRunnerFile.py` - Temporary files

### Security Features

- **Password Hashing**: All passwords are hashed using bcrypt
- **Parameterized Queries**: Protection against SQL injection
- **Environment Variables**: Sensitive data stored in .env file
- **OTP Verification**: Secure password reset with time-limited OTP
- **Session Management**: Secure login/logout handling

## 📁 Project Structure

```
FinSight/
├── app.py                      # Main launcher application
├── login.py                    # Login window
├── register.py                 # User registration
├── dashboard.py                # Main dashboard
├── database.py                 # Database schema and initialization
├── email_config.py             # Email configuration (uses .env)
├── analytics_engine.py         # Financial analytics and insights
├── notification_system.py      # Alerts and notifications
├── reports.py                  # PDF and Excel report generation
├── income.py                   # Income management module
├── expense.py                  # Expense tracking module
├── budget.py                   # Budget management module
├── investment.py               # Investment tracking module
├── financial_goal.py           # Financial goals module
├── profile.py                  # User profile management
├── manage_users.py             # Admin user management
├── alert_settings.py           # Alert configuration
├── analytics_dashboard.py      # Analytics visualization
├── charts.py                   # Chart generation
├── forget_password.py          # Password reset initiation
├── verify_otp.py               # OTP verification
├── reset_password.py           # Password reset completion
├── users.db                    # SQLite database (not in git)
├── .env                        # Environment variables (not in git)
├── .gitignore                  # Git ignore rules
└── requirements.txt            # Python dependencies
```

## 🚀 Usage

### First Time Setup

1. Run `python app.py` to launch the application
2. Click "Register" to create a new account
3. Login with your credentials
4. Complete your profile setup
5. Start tracking your finances!

### Admin Access

To create an admin user, manually update the database:
```sql
UPDATE users SET role='admin' WHERE email='your-email@example.com';
```

## 📊 Database Schema

The application uses SQLite with the following main tables:

- **users** - User account information
- **income** - Income records
- **expenses** - Expense records
- **budgets** - Budget allocations
- **investments** - Investment portfolio
- **financial_goals** - Financial goals
- **notifications** - User notifications
- **alert_settings** - Alert preferences
- **health_scores** - Financial health history
- **login_history** - Login tracking
- **recommendations** - AI-generated recommendations

## 🤝 Contributing

Contributions are welcome! Please follow these steps:

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit your changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

## 📝 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 👨‍💻 Developer

**FinSight Team**

## 📞 Support

For support, email support@finsight.com or create an issue in the GitHub repository.

## 🙏 Acknowledgments

- Built with Python, Flask, and Bootstrap
- Icons and emojis for better UX
- ReportLab and OpenPyXL for report generation
- bcrypt for secure password hashing

---

**Version**: 2.0  
**Last Updated**: 2026

⭐ Star this repository if you find it helpful!#   m y - p r o j e c t _ 9 1 
 
 #   m y - p r o j e c t _ 9 1 
#   p r o j e c t 0 2 5  
 