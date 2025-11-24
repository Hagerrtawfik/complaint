# app1/models.py
from django.db import models
from django.contrib.auth.models import User

class Notification(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='notifications')
    message = models.CharField(max_length=255)
    is_read = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.message


class Notification(models.Model):
    message = models.TextField(verbose_name="نص الإشعار")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="تاريخ الإشعار")
    is_read = models.BooleanField(default=False, verbose_name="تمت القراءة")

    def __str__(self):
        return self.message[:50]  # يظهر أول 50 حرف في لوحة الإدارة


class Complaint(models.Model):
    name = models.CharField(max_length=100)
    nid = models.CharField(max_length=14)
    email = models.EmailField(null=True)
    job = models.CharField(max_length=100)
    age = models.PositiveIntegerField(null=True, blank=True)
    message = models.TextField()
    date = models.DateTimeField(auto_now_add=True)
    form_type = models.CharField(
    max_length=20,
    choices=[("طلب", "طلب"), ("شكوى", "شكوى")],
    default="طلب" )
    STATUS_CHOICES = [
        ("under_review", "تحت الدراسة"),
        ("finished", "انتهاء الفحص"),
    ]

    COMMITTEE_CHOICES = [
        ("accepted", "قبول"),
        ("rejected", "رفض"),
        ("decision", "اتخاذ قرار"),
    ]
    

    status = models.CharField(
        max_length=20, choices=STATUS_CHOICES, default="under_review"
    )
    committee_opinion = models.CharField(
        max_length=20, choices=COMMITTEE_CHOICES, blank=True, null=True
    )
    rejection_reason = models.TextField(blank=True, null=True)

    def __str__(self):
        return f"{self.name} - {self.nid}"

