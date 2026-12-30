"""Scores contact messages for likely scam or phishing content."""
import re

DISPOSABLE = {'mailinator.com', 'guerrillamail.com', '10minutemail.com', 'tempmail.com',
              'temp-mail.org', 'yopmail.com', 'trashmail.com', 'sharklasers.com'}
RULES = (
    (2, r'(bit\.ly|tinyurl\.com|t\.co/|cutt\.ly|is\.gd)', 'shortened link'),
    (3, r'https?://\d{1,3}(\.\d{1,3}){3}', 'link to a raw IP address'),
    (2, r'(verify your (account|password)|confirm your password|click (here|this link)|thibitisha akaunti)', 'phishing wording'),
    (2, r'(lottery|you have won|inheritance|bitcoin|crypto|forex|wire transfer|umeshinda|bahati nasibu)', 'money bait'),
    (2, r'(\bOTP\b|\bPIN\b|password|namba ya siri)', 'asks about secret codes'),
    (1, r'(urgent|immediately|act now|haraka sana|tuma pesa)', 'pressure'),
)


def scan(email, text):
    score, reasons = 0, []
    if email.rsplit('@', 1)[-1].lower() in DISPOSABLE:
        score, reasons = 3, ['disposable email']
    for points, pattern, reason in RULES:
        if re.search(pattern, text, re.I):
            score += points
            reasons.append(reason)
    if len(re.findall(r'https?://', text)) > 2:
        score += 2
        reasons.append('many links')
    return score >= 3, reasons
