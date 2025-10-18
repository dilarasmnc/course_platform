from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.contrib.auth import get_user_model, login, logout, authenticate
from django.views.decorators.http import require_POST
from django.contrib.auth.forms import PasswordChangeForm
from django.contrib.auth import update_session_auth_hash
from django.contrib import messages
from catalog.models import Subject
from profiles.models import TutorProfile
from lessons.models import LessonRequest
from .forms import CustomUserCreationForm, CustomLoginForm
from lessons.forms import LessonRequestForm

User = get_user_model()


# === ANA SAYFA ===
def home(request):
    subjects = Subject.objects.all().order_by("name")[:3]
    tutors = (
        TutorProfile.objects
        .select_related("user")
        .prefetch_related("subjects")
        .order_by("-rating")[:3]
    )
    return render(request, "web/home.html", {"subjects": subjects, "tutors": tutors})


# === EĞİTMENLER ===
def tutor_list(request):
    tutors = (
        TutorProfile.objects
        .select_related("user")
        .prefetch_related("subjects")
        .order_by("-rating")
    )
    return render(request, "web/tutor_list.html", {"tutors": tutors})


# === DERS TALEPLERİ ===
@login_required
def lesson_request_list(request):
    requests = LessonRequest.objects.filter(student=request.user)
    return render(request, "web/lesson_request_list.html", {"requests": requests})


@login_required
def lesson_request_create(request):
    if request.method == "POST":
        tutor_id = request.POST.get("tutor_id")
        subject_id = request.POST.get("subject_id")
        message = request.POST.get("message")
        proposed_time = request.POST.get("proposed_time")

        tutor = User.objects.get(id=tutor_id)
        subject = Subject.objects.get(id=subject_id)

        LessonRequest.objects.create(
            student=request.user,
            tutor=tutor,
            subject=subject,
            message=message,
            proposed_time=proposed_time
        )
        return redirect("lesson-request-list")

    tutors = TutorProfile.objects.all()
    subjects = Subject.objects.all()
    return render(request, "web/lesson_request_form.html", {"tutors": tutors, "subjects": subjects})


# === KONULAR ===
def subject_detail(request, pk):
    subject = get_object_or_404(Subject, pk=pk)
    tutors = TutorProfile.objects.filter(subjects=subject).select_related("user")
    return render(request, "web/subject_detail.html", {"subject": subject, "tutors": tutors})


def subject_list(request):
    subjects = Subject.objects.all().order_by("name")
    return render(request, "web/subjects_list.html", {"subjects": subjects})


# === KAYIT OL ===
def register(request):
    if request.method == "POST":
        form = CustomUserCreationForm(request.POST)
        if form.is_valid():
            user = form.save(commit=False)
            user.role = form.cleaned_data["role"]
            user.save()
            login(request, user)
            messages.success(request, "Kayıt başarılı! Hoş geldiniz 🎉")
            return redirect("home")
        else:
            messages.error(request, "Kayıt başarısız. Lütfen formu kontrol edin.")
    else:
        form = CustomUserCreationForm()
    return render(request, "web/register.html", {"form": form})


# === GİRİŞ YAP ===
def user_login(request):
    if request.user.is_authenticated:
        return redirect("home")

    form = CustomLoginForm(request.POST or None)

    if request.method == "POST" and form.is_valid():
        email = form.cleaned_data["email"].strip().lower()
        password = form.cleaned_data["password"]

        try:
            user_obj = User.objects.get(email=email)
        except User.DoesNotExist:
            messages.error(request, "Bu e-posta adresi ile kayıtlı bir kullanıcı bulunamadı.")
            return render(request, "web/login.html", {"form": form})

        user = authenticate(request, username=user_obj.username, password=password)
        if user is not None:
            login(request, user)
            messages.success(request, f"Hoş geldiniz, {user.first_name}!")
            return redirect("home")
        else:
            messages.error(request, "E-posta veya şifre hatalı.")

    return render(request, "web/login.html", {"form": form})


# === ÇIKIŞ YAP ===
@login_required
def user_logout(request):
    logout(request)
    messages.info(request, "Başarıyla çıkış yaptınız.")
    return redirect("login")

# === DERS TALEPLERİM ===

@login_required
def ders_taleplerim(request):
    user = request.user

    # Sadece student rolüne sahip kullanıcılar görebilsin
    if getattr(user, "role", None) != "student":
        return render(request, "web/403.html", status=403)

    talepler = (
        LessonRequest.objects
        .filter(student=user)
        .select_related("tutor", "subject")
        .order_by("-created_at")
    )

    return render(request, "web/ders_taleplerim.html", {"talepler": talepler})

@login_required
def ders_talebi_olustur(request):
    subject_id = request.GET.get("subject_id")  # URL’den subject bilgisi
    tutor_id = request.GET.get("tutor_id")

    if request.method == "POST":
        form = LessonRequestForm(request.POST, subject_id=subject_id)
        if form.is_valid():
            lesson_request = form.save(commit=False)
            lesson_request.student = request.user
            lesson_request.status = "pending"
            lesson_request.save()
            return redirect("ders-taleplerim")
    else:
        form = LessonRequestForm(subject_id=subject_id)

    return render(request, "web/lesson_request_form.html", {"form": form, "subject_id": subject_id, "tutor_id": tutor_id})

@login_required
def tutor_ders_talepleri(request):
    # Sadece tutor profiline ait talepler
    tutor_profile = request.user.tutor_profile
    requests = LessonRequest.objects.filter(tutor=tutor_profile).select_related("student__user", "subject")
    return render(request, "web/tutor_ders_talepleri.html", {"requests": requests})

@require_POST
@login_required
def ders_talebi_guncelle(request, pk):
    tutor_profile = request.user.tutor_profile
    lesson_request = LessonRequest.objects.filter(id=pk, tutor=tutor_profile).first()

    if not lesson_request:
        messages.error(request, "Bu talep size ait değil.")
        return redirect("tutor-ders-talepleri")

    action = request.POST.get("action")
    if action == "accept":
        lesson_request.status = "accepted"
        messages.success(request, "Ders talebi kabul edildi.")
    elif action == "reject":
        lesson_request.status = "rejected"
        messages.warning(request, "Ders talebi reddedildi.")

    lesson_request.save()
    return redirect("tutor-ders-talepleri")


@login_required
def profilim(request):
    user = request.user
    context = {"user": user}

    # Şifre değişiklik formu
    password_form = PasswordChangeForm(user=request.user)
    email_changed = False

    # POST isteği — formlardan biri gönderilmiş olabilir
    if request.method == "POST":
        if "change_password" in request.POST:
            password_form = PasswordChangeForm(user=request.user, data=request.POST)
            if password_form.is_valid():
                password_form.save()
                update_session_auth_hash(request, password_form.user)
                messages.success(request, "Şifre başarıyla güncellendi.")
            else:
                messages.error(request, "Şifre güncellenemedi. Lütfen hataları kontrol edin.")
        
        elif "change_email" in request.POST:
            new_email = request.POST.get("new_email")
            if new_email and new_email != user.email:
                user.email = new_email
                user.save()
                email_changed = True
                messages.success(request, "E-posta adresiniz başarıyla değiştirildi.")
            else:
                messages.error(request, "Yeni e-posta adresi geçerli değil veya mevcut e-posta ile aynı.")

    context["password_form"] = password_form
    context["email_changed"] = email_changed

    # ROL BAZLI VERİLER
    if getattr(user, "role", None) == "tutor":
        tutor_profile = getattr(user, "tutor_profile", None)
        kurslar = tutor_profile.subjects.all() if tutor_profile else []
        context.update({
            "is_tutor": True,
            "kurslar": kurslar,
        })

    elif getattr(user, "role", None) == "student":
        student_profile = getattr(user, "student_profile", None)
        talepler = (
            LessonRequest.objects
            .filter(student=student_profile)
            .select_related("subject", "tutor", "student")
            .order_by("-created_at")
        )
        context.update({
            "is_student": True,
            "talepler": talepler,
        })

    return render(request, "web/profilim.html", context)