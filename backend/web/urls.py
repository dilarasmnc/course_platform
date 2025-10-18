from django.urls import path
from django.contrib.auth import views as auth_views
from . import views

urlpatterns = [
    path("", views.home, name="home"),
    path('tutors/', views.tutor_list, name='tutor-list'),
    path("lesson-requests/", views.lesson_request_list, name="lesson-request-list"),
    path("lesson-requests/create/", views.lesson_request_create, name="lesson-request-create"),
    path('subjects/', views.subject_list, name='subject-list'),
    path('subjects/<int:pk>/', views.subject_detail, name='subject-detail'),
    # Auth
    path('login/', views.user_login, name='login'),
    path("logout/", views.user_logout, name="logout"),
    path('register/', views.register, name='register'),
    #Student
    path('ders-taleplerim/', views.ders_taleplerim, name='ders-taleplerim'),
    path("ders-talebi-olustur/", views.ders_talebi_olustur, name="lesson-request-create"),
     # Tutor
    path('tutor-ders-talepleri/', views.tutor_ders_talepleri, name='tutor-ders-talepleri'),
    path('ders-talebi-guncelle/<int:pk>/', views.ders_talebi_guncelle, name='ders-talebi-guncelle'),
    path("profilim/", views.profilim, name="profilim"),


]