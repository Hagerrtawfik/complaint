from django.contrib import admin
from .models import Complaint


class ComplaintAdmin(admin.ModelAdmin):
    list_display = (
        "name",
        "nid",
        "form_type",
        "email",
        "job",
        "age",
        "message",
        "date",
    )  # شيل subject من هنا


admin.site.register(Complaint, ComplaintAdmin)
