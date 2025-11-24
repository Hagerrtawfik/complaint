from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.contrib.auth import authenticate, login as auth_login, logout


def login(request):
    return render(request, "pages/login.html")


def home(request):
    return render(request, "pages/index.html")


def track(request):
    return render(request, "pages/track.html")

def dashboard_data(request):
    return render(request, "pages/dashboard.html")
    
@login_required(login_url="login_page")
def committee(request):
    return render(request, "admin")  # صفحة اللجنة
