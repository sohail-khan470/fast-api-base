# app/utils/helpers.py
import re
import secrets
import string
from datetime import datetime
from uuid import UUID
from typing import Any, Dict, List, Optional


def validate_email(email: str) -> bool:
    """
    Validate an email address format.

    Args:
        email: The email address to validate

    Returns:
        True if the email is valid, False otherwise
    """
    pattern = r"^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$"
    return bool(re.match(pattern, email))


def generate_uuid() -> str:
    """
    Generate a new UUID string.

    Returns:
        A new UUID as a string
    """
    return str(UUID(bytes=secrets.token_bytes(16)))


def format_date(date: datetime, format: str = "%Y-%m-%d %H:%M:%S") -> str:
    """
    Format a datetime object to a string.

    Args:
        date: The datetime object to format
        format: The format string to use

    Returns:
        The formatted date string
    """
    return date.strftime(format)


def truncate_text(text: str, max_length: int, suffix: str = "...") -> str:
    """
    Truncate text to a maximum length.

    Args:
        text: The text to truncate
        max_length: The maximum length of the result
        suffix: The suffix to add when truncating

    Returns:
        The truncated text
    """
    if len(text) <= max_length:
        return text
    return text[: max_length - len(suffix)] + suffix


def slugify(text: str) -> str:
    """
    Convert text to a URL-friendly slug.

    Args:
        text: The text to convert

    Returns:
        The slugified text
    """
    # Convert to lowercase
    slug = text.lower()
    # Replace spaces with hyphens
    slug = re.sub(r"\s+", "-", slug)
    # Remove non-alphanumeric characters (except hyphens)
    slug = re.sub(r"[^a-z0-9\-]", "", slug)
    # Replace multiple hyphens with single hyphen
    slug = re.sub(r"-+", "-", slug)
    # Remove leading/trailing hyphens
    slug = slug.strip("-")
    return slug


def random_string(
    length: int = 10, alphabet: str = string.ascii_letters + string.digits
) -> str:
    """
    Generate a random string.

    Args:
        length: The length of the string to generate
        alphabet: The characters to choose from

    Returns:
        A random string
    """
    return "".join(secrets.choice(alphabet) for _ in range(length))


def generate_secure_token(length: int = 32) -> str:
    """
    Generate a secure random token for authentication.

    Args:
        length: The length of the token in bytes (will be hex encoded to length*2)

    Returns:
        A secure random token
    """
    return secrets.token_hex(length)


def mask_sensitive_data(
    data: Dict[str, Any], sensitive_fields: Optional[List[str]] = None
) -> Dict[str, Any]:
    """
    Mask sensitive fields in a dictionary.

    Args:
        data: The dictionary containing data
        sensitive_fields: List of field names to mask (default: password, secret, token, key)

    Returns:
        The dictionary with sensitive fields masked
    """
    if sensitive_fields is None:
        sensitive_fields = ["password", "secret", "token", "key", "credit_card"]

    masked = data.copy()
    for field in sensitive_fields:
        if field in masked:
            masked[field] = "******"

    return masked


def check_password_strength(password: str) -> Dict[str, Any]:
    """
    Check the strength of a password.

    Args:
        password: The password to check

    Returns:
        A dictionary containing strength assessment
    """
    score = 0
    feedback = []

    # Length checks
    if len(password) >= 8:
        score += 1
    else:
        feedback.append("Password should be at least 8 characters long")

    if len(password) >= 12:
        score += 1

    # Character type checks
    if re.search(r"[A-Z]", password):
        score += 1
    else:
        feedback.append("Add uppercase letters")

    if re.search(r"[a-z]", password):
        score += 1
    else:
        feedback.append("Add lowercase letters")

    if re.search(r"[0-9]", password):
        score += 1
    else:
        feedback.append("Add numbers")

    if re.search(r'[!@#$%^&*(),.?":{}|<>]', password):
        score += 1
    else:
        feedback.append("Add special characters")

    # Determine strength level
    if score >= 6:
        strength = "strong"
    elif score >= 4:
        strength = "medium"
    else:
        strength = "weak"

    return {"strength": strength, "score": score, "feedback": feedback}


def is_valid_uuid(value: str) -> bool:
    """
    Check if a string is a valid UUID.

    Args:
        value: The string to check

    Returns:
        True if the string is a valid UUID, False otherwise
    """
    try:
        UUID(value)
        return True
    except (ValueError, TypeError):
        return False


def ordinal(number: int) -> str:
    """
    Convert a number to its ordinal representation.

    Args:
        number: The number to convert

    Returns:
        The ordinal string (e.g., 1 -> "1st", 2 -> "2nd")
    """
    if number % 100 in [11, 12, 13]:
        suffix = "th"
    else:
        suffix = {1: "st", 2: "nd", 3: "rd"}.get(number % 10, "th")
    return f"{number}{suffix}"


def pluralize(count: int, singular: str, plural: Optional[str] = None) -> str:
    """
    Return the singular or plural form based on count.

    Args:
        count: The count to check
        singular: The singular form
        plural: The plural form (default: singular + "s")

    Returns:
        The appropriate form
    """
    if plural is None:
        plural = singular + "s"
    return singular if count == 1 else plural
