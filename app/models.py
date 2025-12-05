from datetime import datetime
from app import db

class Donation(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    amount = db.Column(db.Float, nullable=False)
    donor_name = db.Column(db.String(100), nullable=True)
    email = db.Column(db.String(120), nullable=True)
    timestamp = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    stripe_payment_id = db.Column(db.String(100), nullable=True, unique=True)
    
    def __repr__(self):
        return f'<Donation {self.id}: ${self.amount}>'

class VolunteerHours(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    volunteer_name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(120), nullable=True)
    hours = db.Column(db.Float, nullable=False)
    date_worked = db.Column(db.Date, nullable=False)
    description = db.Column(db.Text, nullable=True)
    timestamp = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    
    def __repr__(self):
        return f'<VolunteerHours {self.id}: {self.volunteer_name} - {self.hours} hours>'

class Issue(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text, nullable=False)
    location = db.Column(db.String(200), nullable=False)
    reporter_name = db.Column(db.String(100), nullable=False)
    reporter_email = db.Column(db.String(120), nullable=True)
    status = db.Column(db.String(20), default='open', nullable=False)  # 'open' or 'resolved'
    timestamp = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    
    def __repr__(self):
        return f'<Issue {self.id}: {self.title} - {self.status}>'

class TrailInfo(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    trail_name = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text, nullable=True)
    difficulty = db.Column(db.String(50), nullable=True)  # e.g., 'Easy', 'Moderate', 'Hard'
    length = db.Column(db.String(50), nullable=True)  # e.g., '2.5 miles'
    status = db.Column(db.String(50), nullable=True)  # e.g., 'Open', 'Closed', 'Maintenance'
    last_updated = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)
    
    def __repr__(self):
        return f'<TrailInfo {self.id}: {self.trail_name}>'

