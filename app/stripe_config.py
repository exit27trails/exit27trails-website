import stripe
from flask import current_app

def create_checkout_session(amount, success_url, cancel_url, metadata=None):
    """Create a Stripe checkout session for donations"""
    stripe.api_key = current_app.config['STRIPE_SECRET_KEY']
    
    try:
        checkout_session = stripe.checkout.Session.create(
            payment_method_types=['card'],
            line_items=[{
                'price_data': {
                    'currency': 'usd',
                    'product_data': {
                        'name': 'Trail Maintenance Donation',
                    },
                    'unit_amount': int(amount * 100),  # Convert to cents
                },
                'quantity': 1,
            }],
            mode='payment',
            success_url=success_url,
            cancel_url=cancel_url,
            metadata=metadata or {},
        )
        return checkout_session
    except Exception as e:
        print(f"Error creating checkout session: {e}")
        return None

