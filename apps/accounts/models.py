from django.contrib.auth.models import AbstractUser
from django.db import models

from .managers import UserManager


class User(AbstractUser):
    """Custom user model — logs in with email, not username."""

    ROLE_ADMIN = 'admin'
    ROLE_MEMBER = 'member'
    ROLE_CHOICES = [
        (ROLE_ADMIN, 'Admin'),
        (ROLE_MEMBER, 'Member'),
    ]

    username = None
    email = models.EmailField(unique=True)
    phone = models.CharField(max_length=30, blank=True, null=True)
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default=ROLE_MEMBER)
    avatar = models.ImageField(upload_to='accounts/avatars/', blank=True, null=True)
    is_active_member = models.BooleanField(default=True)

    # church profile, filled in after registration
    gender = models.CharField(max_length=10, blank=True, default='', choices=[('male', 'Male'), ('female', 'Female')])
    date_of_birth = models.DateField(blank=True, null=True)
    residence = models.CharField(max_length=150, blank=True, default='')
    membership_status = models.CharField(max_length=20, blank=True, default='', choices=[
        ('member', 'Baptised member'), ('attending', 'Attending, not yet baptised'),
        ('visitor', 'Visitor'), ('transferring', 'Transferring membership'),
    ])
    home_church = models.CharField(max_length=150, blank=True, default='')
    baptism_year = models.PositiveSmallIntegerField(blank=True, null=True)
    ministry = models.CharField(max_length=100, blank=True, default='')
    occupation = models.CharField(max_length=100, blank=True, default='')
    emergency_contact = models.CharField(max_length=150, blank=True, default='')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = []

    objects = UserManager()

    class Meta:
        ordering = ['-created_at']

    @property
    def profile_completed(self):
        return all([self.phone, self.gender, self.residence, self.membership_status])

    def __str__(self):
        return self.email

    @property
    def is_admin(self):
        return self.is_staff or self.is_superuser or self.role == self.ROLE_ADMIN
