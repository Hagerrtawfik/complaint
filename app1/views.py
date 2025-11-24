# app1/views.py
from django.contrib.auth import authenticate, login as auth_login, logout
from django.shortcuts import render, redirect
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from .models import Complaint
import json
from django.contrib.auth.decorators import login_required
from django.utils import timezone
from datetime import datetime
from django.http import HttpResponse
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
import arabic_reshaper
from bidi.algorithm import get_display
from reportlab.lib import colors
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import landscape, A4
from reportlab.pdfbase.cidfonts import UnicodeCIDFont
from reportlab.pdfbase import pdfmetrics

from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle

def export_complaints_pdf(request):
    # إعداد ملف PDF
    response = HttpResponse(content_type='application/pdf')
    response['Content-Disposition'] = 'attachment; filename="complaints_report.pdf"'

    # إنشاء ملف PDF بالعرض
    doc = SimpleDocTemplate(response, pagesize=landscape(A4), rightMargin=20, leftMargin=20, topMargin=20, bottomMargin=20)

    # تسجيل الخط العربي
    pdfmetrics.registerFont(UnicodeCIDFont('HeiseiKakuGo-W5'))

    # تنسيق العناوين والنصوص
    styles = getSampleStyleSheet()
    arabic_style = ParagraphStyle(
        'Arabic',
        parent=styles['Normal'],
        fontName='HeiseiKakuGo-W5',
        fontSize=9,
        alignment=2,  # Right to Left
    )

    # العناوين
    data = [[
        Paragraph("لتاريخ", arabic_style),
        Paragraph("الاسم", arabic_style),
        Paragraph("نوع الإرسال", arabic_style),
        Paragraph("الوظيفة", arabic_style),
        Paragraph("الرقم القومي", arabic_style),
        Paragraph("العمر", arabic_style),
        Paragraph("الموضوع", arabic_style),
        Paragraph("الحالة", arabic_style),
        Paragraph("رأي اللجنة", arabic_style),
        Paragraph("سبب الرفض", arabic_style),
    ]]

    # البيانات من قاعدة البيانات
    complaints = Complaint.objects.all().order_by('-id')

    for c in complaints:
        data.append([
            Paragraph(str(c.created_at.strftime("%Y-%m-%d")) if c.created_at else "", arabic_style),
            Paragraph(c.name or "", arabic_style),
            Paragraph(c.send_type or "", arabic_style),
            Paragraph(c.job or "", arabic_style),
            Paragraph(c.national_id or "", arabic_style),
            Paragraph(str(c.age) or "", arabic_style),
            Paragraph(c.subject or "", arabic_style),
            Paragraph(c.status or "", arabic_style),
            Paragraph(c.committee_opinion or "", arabic_style),
            Paragraph(c.rejection_reason or "", arabic_style),
        ])

    # إنشاء الجدول
    table = Table(data, repeatRows=1, colWidths=[60, 70, 70, 70, 80, 40, 100, 60, 90, 90])

    # تنسيق الجدول
    table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.black),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
        ('ALIGN', (0, 0), (-1, -1), 'RIGHT'),
        ('FONT', (0, 0), (-1, -1), 'HeiseiKakuGo-W5'),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.gray),
        ('FONTSIZE', (0, 0), (-1, -1), 9),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
    ]))

    # بناء المستند
    elements = [table]
    doc.build(elements)

    return response




def dashboard_data(request):
    return render(request, "pages/dashboard.html")
def get_complaints(request):
    complaints = Complaint.objects.all().order_by("-date")
    data = []
    for c in complaints:
        # تحويل للتوقيت المحلي ثم تنسيق بدقة يوم/شهر/سنة وساعة:دقيقة
        dt = timezone.localtime(c.date) if c.date else None
        date_str = dt.strftime("%d/%m/%Y %H:%M") if dt else ""

        data.append(
            {
                "id": c.id,
                "date": date_str,  # مثال: "07/10/2025 08:12"
                "name": c.name,
                "form_type": c.form_type,
                "nid": getattr(c, "nid", "") or getattr(c, "national_id", ""),
                "job": getattr(c, "job", ""),
                "age": c.age if hasattr(c, "age") else "",
                "subject": c.message,
                
                # استخدمي display لو عندك choices لكي ترجعلنا النص الظاهر (عربي)
                "status": (
                    c.get_status_display()
                    if hasattr(c, "get_status_display")
                    else c.status
                ),
                "committeeDecision": (
                    c.get_committee_opinion_display()
                    if hasattr(c, "get_committee_opinion_display")
                    else (c.committee_opinion or "")
                ),
                "rejectReason": c.rejection_reason or "",
            }
        )
    return JsonResponse(data, safe=False)


@csrf_exempt
def track_complaint(request):
    if request.method == "POST":
        try:
            data = json.loads(request.body.decode("utf-8"))
            nid = data.get("nid")
            
            if not nid:
                return JsonResponse(
                    {"success": False, "error": "الرقم القومي مطلوب"}, status=400
                )

            complaints = Complaint.objects.filter(nid=nid).order_by("-date")
            if not complaints.exists():
                return JsonResponse({"success": False, "data": []})

            result = []

            for c in complaints:
                result.append(
                    {
                       # "date": c.date.strftime("%d/%m/%Y %I:%M %p"),
                        "date": c.date.isoformat(),
                        "name": c.name,
                        "form_type": c.form_type,
                        "subject": c.message,
                        "status": c.get_status_display(),
                        "committeeDecision": (
                            c.get_committee_opinion_display()
                            if c.committee_opinion
                            else ""
                        ),
                        "rejectReason": c.rejection_reason or "",
                    }
                )

            return JsonResponse({"success": True, "data": result})
        except Exception as e:
            return JsonResponse({"success": False, "error": str(e)}, status=500)

    return JsonResponse({"success": False, "error": "طلب غير صالح"}, status=400)


def submit_complaint(request):
    if request.method == "POST":
        try:
            # قراءة البيانات بصيغة JSON
            data = json.loads(request.body.decode("utf-8"))

            name = data.get("name")
            job = data.get("job")
            nid = data.get("nid")
            age = data.get("age")
            subject = data.get("subject")
            form_type = data.get("form_type")  # ← النوع الجديد (طلب / شكوى)
            # التحقق إن الاسم موجود
            if not name:
                return JsonResponse(
                    {"success": False, "error": "اسم مقدم الطلب مطلوب"}, status=400
                )

            # حفظ البيانات في قاعدة البيانات
            complaint = Complaint.objects.create(
                name=name,
                job=job,
                nid=nid,
                age=age,
                message=subject,
                form_type=form_type,
                status="under_review",  # زي ما محدداه في choices
        
            )

            return JsonResponse({"success": True, "message": "تم إرسال الطلب بنجاح ✅"})
        except Exception as e:
            return JsonResponse({"success": False, "error": str(e)}, status=500)

    return JsonResponse({"success": False, "error": "الطلب غير صالح"}, status=400)


def update_complaints(request):
    if request.method == "POST":
        body = json.loads(request.body.decode("utf-8"))
        for item in body:
            complaint = Complaint.objects.get(id=item["id"])
            complaint.status = item["status"]
            complaint.committee_opinion = item["committeeDecision"]
            complaint.rejection_reason = item["rejectReason"]
            
            complaint.save()
        return JsonResponse({"message": "✅ تم حفظ التعديلات بنجاح"})
    return JsonResponse({"error": "❌ طلب غير صالح"}, status=400)


def login_view(request):
    if request.method == "POST":
        username = request.POST.get("username")
        password = request.POST.get("password")
        user = authenticate(request, username=username, password=password)
        if user is not None:
            auth_login(request, user)
            return redirect("admin")  # بعد تسجيل الدخول يروح للوحة اللجنة
        else:
            return render(
                request,
                "pages/login.html",
                {"error": "اسم المستخدم أو كلمة المرور غلط"},
            )
    return render(request, "pages/login.html")


@login_required
def logout_page(request):
    logout(request)
    return redirect("login_page")


def login(request):
    return render(request, "pages/login.html")


def home(request):
    return render(request, "pages/index.html")


def track(request):
    return render(request, "pages/track.html")


@login_required(login_url="login_page")
def committee(request):
    return render(request, "pages/admin.html")  # صفحة اللجنة
