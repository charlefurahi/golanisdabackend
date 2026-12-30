import re

from django.core.exceptions import ValidationError


class StrongPasswordValidator:
    message = 'Use upper and lower case letters, a number and a symbol.'

    def validate(self, password, user=None):
        if not all(re.search(p, password) for p in (r'[a-z]', r'[A-Z]', r'\d', r'[^A-Za-z0-9]')):
            raise ValidationError(self.message, code='password_too_weak')

    def get_help_text(self):
        return self.message
