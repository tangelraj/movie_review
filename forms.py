from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField, SubmitField, SelectField, TextAreaField
from wtforms.validators import DataRequired, Email, EqualTo, Length

class RegistrationForm(FlaskForm):
    username = StringField("Username", validators=[DataRequired(), Length(min=2, max=64)])
    email = StringField("Email", validators=[DataRequired(), Email()])
    password = PasswordField("Password", validators=[DataRequired(), Length(min=6)])
    confirm = PasswordField("Confirm Password", validators=[DataRequired(), EqualTo("password")])
    submit = SubmitField("Register")

class LoginForm(FlaskForm):
    email = StringField("Email", validators=[DataRequired(), Email()])
    password = PasswordField("Password", validators=[DataRequired()])
    submit = SubmitField("Login")

class ReviewForm(FlaskForm):
    rating = SelectField("Rating", choices=[("5", "5 - Excellent"), ("4", "4 - Very Good"),
                                            ("3", "3 - Good"), ("2", "2 - Fair"), ("1", "1 - Poor")],
                         validators=[DataRequired()])
    comment = TextAreaField("Comment (optional)", validators=[Length(max=1000)])
    submit = SubmitField("Submit Review")
