from django.contrib import admin
from django.urls import path, include
from . import views
from app1 import views
from app1.views import get_complaints, update_complaints  # لو عندك API

urlpatterns = [
   
    path("login/", views.login_view, name="login_page"),
    path("logout/", views.logout_page, name="logout_page"),
    path("", views.home, name="index"),  # الصفحة الرئيسية
    path("track/", views.track, name="track"),  # متابعة الطلب
    path("ad/", views.committee, name="admin"),  # صفحة اللجنة
    path("admin/", admin.site.urls),  # لوحة الإدارة
    path("api/complaints/", get_complaints, name="get_complaints"),
    path("api/update_complaints/", update_complaints, name="update_complaints"),
    path("api/submit_complaint/", views.submit_complaint, name="submit_complaint"),
    path("api/track_complaint/", views.track_complaint, name="track_complaint"),
    path('dashboard/', views.dashboard_data, name='dashboard'),
]
