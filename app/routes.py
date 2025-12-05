from flask import Blueprint, render_template, request, redirect, url_for, flash, jsonify, session, current_app
from app import db
from app.models import Donation, VolunteerHours, Issue, TrailInfo
from app.forms import IssueForm, VolunteerForm
from app.stripe_config import create_checkout_session
from datetime import datetime
from sqlalchemy import func
import stripe

bp = Blueprint('main', __name__)

@bp.route('/')
def index():
    """Landing page with mission statement and overview"""
    # Get some stats for the landing page
    total_donations = db.session.query(func.sum(Donation.amount)).scalar() or 0
    total_hours = db.session.query(func.sum(VolunteerHours.hours)).scalar() or 0
    total_volunteers = db.session.query(func.count(VolunteerHours.id.distinct())).scalar() or 0
    open_issues = db.session.query(func.count(Issue.id)).filter(Issue.status == 'open').scalar() or 0
    
    stats = {
        'total_donations': total_donations,
        'total_hours': total_hours,
        'total_volunteers': total_volunteers,
        'open_issues': open_issues
    }
    
    return render_template('index.html', stats=stats)

@bp.route('/donations')
def donations():
    """Display all donations and volunteer hours"""
    all_donations = Donation.query.order_by(Donation.timestamp.desc()).all()
    all_volunteers = VolunteerHours.query.order_by(VolunteerHours.date_worked.desc()).all()
    
    total_donations = db.session.query(func.sum(Donation.amount)).scalar() or 0
    total_hours = db.session.query(func.sum(VolunteerHours.hours)).scalar() or 0
    
    # Group volunteers by name to show total hours per volunteer
    volunteer_summary = {}
    for volunteer in all_volunteers:
        if volunteer.volunteer_name not in volunteer_summary:
            volunteer_summary[volunteer.volunteer_name] = {
                'total_hours': 0,
                'entries': []
            }
        volunteer_summary[volunteer.volunteer_name]['total_hours'] += volunteer.hours
        volunteer_summary[volunteer.volunteer_name]['entries'].append(volunteer)
    
    return render_template('donations.html', 
                         donations=all_donations,
                         volunteers=all_volunteers,
                         volunteer_summary=volunteer_summary,
                         total_donations=total_donations,
                         total_hours=total_hours)

@bp.route('/donate', methods=['GET', 'POST'])
def donate():
    """Handle donation payment via Stripe"""
    if request.method == 'POST':
        try:
            amount = float(request.form.get('amount', 0))
            donor_name = request.form.get('donor_name', '').strip()
            email = request.form.get('email', '').strip()
            
            if amount <= 0:
                flash('Please enter a valid donation amount.', 'error')
                return redirect(url_for('main.donate'))
            
            # Create success and cancel URLs
            success_url = url_for('main.donation_success', _external=True)
            cancel_url = url_for('main.donate', _external=True)
            
            metadata = {}
            if donor_name:
                metadata['donor_name'] = donor_name
            if email:
                metadata['email'] = email
            
            checkout_session = create_checkout_session(
                amount=amount,
                success_url=success_url,
                cancel_url=cancel_url,
                metadata=metadata
            )
            
            if checkout_session:
                return redirect(checkout_session.url)
            else:
                flash('Error creating payment session. Please try again.', 'error')
                return redirect(url_for('main.donate'))
                
        except ValueError:
            flash('Invalid amount. Please enter a valid number.', 'error')
            return redirect(url_for('main.donate'))
    
    return render_template('donate.html')

@bp.route('/donation/success')
def donation_success():
    """Handle successful donation (Stripe redirects here)"""
    session_id = request.args.get('session_id')
    if session_id:
        try:
            stripe.api_key = current_app.config['STRIPE_SECRET_KEY']
            checkout_session = stripe.checkout.Session.retrieve(session_id)
            
            # Check if donation already exists
            existing = Donation.query.filter_by(stripe_payment_id=checkout_session.payment_intent).first()
            if not existing and checkout_session.payment_status == 'paid':
                donation = Donation(
                    amount=checkout_session.amount_total / 100.0,
                    donor_name=checkout_session.metadata.get('donor_name'),
                    email=checkout_session.metadata.get('email'),
                    stripe_payment_id=checkout_session.payment_intent
                )
                db.session.add(donation)
                db.session.commit()
                flash('Thank you for your donation!', 'success')
        except Exception as e:
            print(f"Error processing donation: {e}")
            flash('Donation received! Thank you for your support.', 'success')
    
    return render_template('donation_success.html')

@bp.route('/issues', methods=['GET', 'POST'])
def issues():
    """Display and handle issue reporting"""
    form = IssueForm()
    
    if form.validate_on_submit():
        issue = Issue(
            title=form.title.data,
            description=form.description.data,
            location=form.location.data,
            reporter_name=form.reporter_name.data,
            reporter_email=form.reporter_email.data,
            status='open'
        )
        db.session.add(issue)
        db.session.commit()
        flash('Issue reported successfully! Thank you for helping maintain our trails.', 'success')
        return redirect(url_for('main.issues'))
    
    # Get filter parameter
    status_filter = request.args.get('status', 'all')
    
    if status_filter == 'open':
        all_issues = Issue.query.filter_by(status='open').order_by(Issue.timestamp.desc()).all()
    elif status_filter == 'resolved':
        all_issues = Issue.query.filter_by(status='resolved').order_by(Issue.timestamp.desc()).all()
    else:
        all_issues = Issue.query.order_by(Issue.timestamp.desc()).all()
    
    return render_template('issues.html', form=form, issues=all_issues, status_filter=status_filter)

@bp.route('/volunteer', methods=['GET', 'POST'])
def volunteer():
    """Handle volunteer signup and hour logging"""
    form = VolunteerForm()
    
    if form.validate_on_submit():
        volunteer_hours = VolunteerHours(
            volunteer_name=form.volunteer_name.data,
            email=form.email.data,
            hours=form.hours.data,
            date_worked=form.date_worked.data,
            description=form.description.data
        )
        db.session.add(volunteer_hours)
        db.session.commit()
        flash('Thank you for volunteering! Your hours have been logged.', 'success')
        return redirect(url_for('main.volunteer'))
    
    return render_template('volunteer.html', form=form)

@bp.route('/trails')
def trails():
    """Display trail information"""
    all_trails = TrailInfo.query.order_by(TrailInfo.trail_name).all()
    return render_template('trails.html', trails=all_trails)

@bp.route('/webhook', methods=['POST'])
def stripe_webhook():
    """Handle Stripe webhook events for payment confirmation"""
    payload = request.get_data()
    sig_header = request.headers.get('Stripe-Signature')
    
    try:
        event = stripe.Webhook.construct_event(
            payload, sig_header, current_app.config['STRIPE_WEBHOOK_SECRET']
        )
    except ValueError:
        return jsonify({'error': 'Invalid payload'}), 400
    except stripe.error.SignatureVerificationError:
        return jsonify({'error': 'Invalid signature'}), 400
    
    # Handle the checkout.session.completed event
    if event['type'] == 'checkout.session.completed':
        session = event['data']['object']
        
        # Check if donation already exists
        existing = Donation.query.filter_by(stripe_payment_id=session.payment_intent).first()
        if not existing:
            donation = Donation(
                amount=session.amount_total / 100.0,
                donor_name=session.metadata.get('donor_name'),
                email=session.metadata.get('email'),
                stripe_payment_id=session.payment_intent
            )
            db.session.add(donation)
            db.session.commit()
    
    return jsonify({'status': 'success'}), 200

