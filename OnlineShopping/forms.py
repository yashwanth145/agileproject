"""WTForms used by registration, login, and checkout."""

import re

from flask_wtf import FlaskForm
from wtforms import BooleanField, PasswordField, RadioField, StringField, TextAreaField
from wtforms.validators import DataRequired, EqualTo, ValidationError

from config import PAYMENT_METHOD

EMAIL_PATTERN = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
NAME_PATTERN = re.compile(r"^[A-Za-z][A-Za-z .'\-]{1,79}$")


def _strip(value):
    if isinstance(value, str):
        return value.strip()
    return value


def _lower(value):
    value = _strip(value)
    if isinstance(value, str):
        return value.lower()
    return value


def _email_check(_form, field):
    value = field.data or ""
    if not EMAIL_PATTERN.match(value) or len(value) > 120:
        raise ValidationError("Enter a valid email address.")


def _password_strength(_form, field):
    value = field.data or ""
    if len(value) < 8 or len(value) > 128:
        raise ValidationError("Use 8 to 128 characters.")
    if not re.search(r"[A-Za-z]", value) or not re.search(r"\d", value):
        raise ValidationError("Include at least one letter and one number.")


def _person_name(_form, field):
    if not NAME_PATTERN.match(field.data or ""):
        raise ValidationError("Use letters, spaces, apostrophes, or hyphens.")


def _phone(_form, field):
    digits = re.sub(r"\D", "", field.data or "")
    if len(digits) < 10 or len(digits) > 15:
        raise ValidationError("Enter a 10 to 15 digit contact number.")


def _address(_form, field):
    value = field.data or ""
    if len(value) < 8 or len(value) > 240:
        raise ValidationError("Enter a delivery address between 8 and 240 characters.")
    if not re.search(r"[A-Za-z]", value) or not re.search(r"\d", value):
        raise ValidationError("Include the street number and street name.")
    if re.search(r"[\x00-\x1f]", value):
        raise ValidationError("Enter a valid delivery address.")


def _postal(_form, field):
    value = field.data or ""
    if not re.fullmatch(r"[A-Za-z0-9 \-]{4,10}", value):
        raise ValidationError("Enter a valid postal code.")


class RegisterForm(FlaskForm):
    name = StringField(
        "Full name",
        filters=[_strip],
        validators=[DataRequired(message="Enter your full name."), _person_name],
    )
    email = StringField(
        "Email",
        filters=[_lower],
        validators=[DataRequired(message="Enter your email address."), _email_check],
    )
    password = PasswordField(
        "Password",
        validators=[DataRequired(message="Create a password."), _password_strength],
    )
    confirm_password = PasswordField(
        "Confirm password",
        validators=[
            DataRequired(message="Confirm your password."),
            EqualTo("password", message="Passwords do not match."),
        ],
    )


class LoginForm(FlaskForm):
    email = StringField(
        "Email",
        filters=[_lower],
        validators=[DataRequired(message="Enter your email address."), _email_check],
    )
    password = PasswordField(
        "Password",
        validators=[DataRequired(message="Enter your password.")],
    )
    remember = BooleanField("Keep me logged in on this device")


class CheckoutForm(FlaskForm):
    name = StringField(
        "Customer name",
        filters=[_strip],
        validators=[DataRequired(message="This field is required."), _person_name],
    )
    phone = StringField(
        "Contact number",
        filters=[_strip],
        validators=[DataRequired(message="This field is required."), _phone],
    )
    address = TextAreaField(
        "Delivery address",
        filters=[_strip],
        validators=[DataRequired(message="This field is required."), _address],
    )
    city = StringField(
        "City",
        filters=[_strip],
        validators=[DataRequired(message="This field is required."), _person_name],
    )
    state = StringField(
        "State",
        filters=[_strip],
        validators=[DataRequired(message="This field is required."), _person_name],
    )
    postal_code = StringField(
        "Postal code",
        filters=[_strip],
        validators=[DataRequired(message="This field is required."), _postal],
    )
    payment_method = RadioField(
        "Payment",
        choices=[(PAYMENT_METHOD, PAYMENT_METHOD)],
        default=PAYMENT_METHOD,
        validators=[DataRequired(message="Choose a payment option.")],
    )
