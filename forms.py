from flask_wtf import FlaskForm
from flask_wtf.file import FileField, FileAllowed, FileRequired
from wtforms import StringField, PasswordField, SubmitField, SelectField
from wtforms.validators import DataRequired, Email, Length, EqualTo


class RegisterForm(FlaskForm):
    username = StringField("Username", validators=[DataRequired(), Length(min=3, max=80)])
    email = StringField("Email", validators=[DataRequired(), Email()])
    password = PasswordField("Password", validators=[DataRequired(), Length(min=6)])
    confirm_password = PasswordField(
        "Confirm Password", validators=[DataRequired(), EqualTo("password")]
    )
    submit = SubmitField("Create Account")


class LoginForm(FlaskForm):
    email = StringField("Email", validators=[DataRequired(), Email()])
    password = PasswordField("Password", validators=[DataRequired()])
    submit = SubmitField("Log In")


class SocialAccountForm(FlaskForm):
    platform = SelectField(
        "Platform",
        choices=[
            ("Instagram", "Instagram"),
            ("Twitter/X", "Twitter / X"),
            ("Facebook", "Facebook"),
            ("YouTube", "YouTube"),
            ("TikTok", "TikTok"),
            ("LinkedIn", "LinkedIn"),
            ("Other", "Other"),
        ],
        validators=[DataRequired()],
    )
    account_name = StringField("Account Name / Handle", validators=[DataRequired(), Length(max=120)])
    submit = SubmitField("Add Account")


class UploadCSVForm(FlaskForm):
    csv_file = FileField(
        "CSV File", validators=[FileRequired(), FileAllowed(["csv"], "CSV files only!")]
    )
    submit = SubmitField("Upload")
