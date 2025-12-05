from flask import redirect, url_for, request, session, render_template
from flask_admin import Admin, AdminIndexView, expose
from flask_admin.contrib.sqla import ModelView
from werkzeug.security import generate_password_hash, check_password_hash
from functools import wraps

# Simple admin authentication
ADMIN_USERNAME = 'admin'
ADMIN_PASSWORD_HASH = generate_password_hash('admin')  # Change this in production!

def admin_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not session.get('admin_logged_in'):
            return redirect(url_for('admin.login'))
        return f(*args, **kwargs)
    return decorated_function

class SecureModelView(ModelView):
    def is_accessible(self):
        return session.get('admin_logged_in', False)
    
    def inaccessible_callback(self, name, **kwargs):
        return redirect(url_for('admin.login'))

class AdminLoginView(AdminIndexView):
    @expose('/')
    def index(self):
        if not session.get('admin_logged_in'):
            return redirect(url_for('admin.login'))
        return super().index()
    
    @expose('/login', methods=['GET', 'POST'])
    def login(self):
        if request.method == 'POST':
            username = request.form.get('username')
            password = request.form.get('password')
            
            if username == ADMIN_USERNAME and check_password_hash(ADMIN_PASSWORD_HASH, password):
                session['admin_logged_in'] = True
                return redirect(url_for('admin.index'))
            else:
                return render_template('admin/login.html', error='Invalid credentials')
        
        return render_template('admin/login.html')
    
    @expose('/logout')
    def logout(self):
        session.pop('admin_logged_in', None)
        return redirect(url_for('admin.login'))

def init_admin(app, db):
    from app.models import Donation, VolunteerHours, Issue, TrailInfo
    
    admin = Admin(app, name='Trail Coalition Admin', template_mode='bootstrap3', index_view=AdminLoginView())
    
    admin.add_view(SecureModelView(Donation, db.session, name='Donations'))
    admin.add_view(SecureModelView(VolunteerHours, db.session, name='Volunteer Hours'))
    admin.add_view(SecureModelView(Issue, db.session, name='Issues'))
    admin.add_view(SecureModelView(TrailInfo, db.session, name='Trail Information'))

