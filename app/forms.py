from flask_wtf import FlaskForm
from wtforms import StringField, TextAreaField, FloatField, DateField, SelectField, SubmitField
from wtforms.validators import DataRequired, Email, Optional, NumberRange

class IssueForm(FlaskForm):
    title = StringField('Issue Title', validators=[DataRequired()])
    description = TextAreaField('Description', validators=[DataRequired()])
    location = StringField('Location', validators=[DataRequired()])
    reporter_name = StringField('Your Name', validators=[DataRequired()])
    reporter_email = StringField('Your Email', validators=[Optional(), Email()])
    submit = SubmitField('Report Issue')

class VolunteerForm(FlaskForm):
    volunteer_name = StringField('Your Name', validators=[DataRequired()])
    email = StringField('Email', validators=[Optional(), Email()])
    hours = FloatField('Hours Worked', validators=[DataRequired(), NumberRange(min=0.1, message='Hours must be greater than 0')])
    date_worked = DateField('Date Worked', validators=[DataRequired()])
    description = TextAreaField('Description of Work', validators=[Optional()])
    submit = SubmitField('Submit Hours')

