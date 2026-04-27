from django.urls import path
from . import views
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    path('', views.index, name='home'),
    path('about/', views.about, name='about'),
    path('services/', views.services, name='services'),  # This fixes the current error
    path('features/', views.features, name='features'),
    path('contact/', views.contact, name='contact'),
    path('doctor-login/', views.doctor_login, name='doctor_login'),
    path('dashboard/', views.doctor_dashboard, name='doctor_dashboard'),
    path('stethoscope/', views.smart_stethoscope, name='smart_stethoscope'),
    path('stethoscope/api/', views.stethoscope_api, name='stethoscope_api'),
    path('xray/', views.xray_analysis, name='xray_analysis'),
    path('nurse/', views.assistant_nurse, name='assistant_nurse'),
    path('analyze-scan/', views.process_diagnosis, name='analyze_scan'),
    path('chatbot-api/', views.chatbot_api, name='chatbot_api'),
    path('connect/', views.connect_view, name='smart_stethoscope_connect'),
    path('login/', views.medimate, name='medimate'),
    path('register/', views.medimate_register, name='medimate_register'),
    path('patients/', views.patient_management, name='patient_management'),
    path('patients/delete/<int:pk>/', views.delete_patient, name='delete_patient'),
    path('medimate/dashboard/', views.medimate_dashboard, name='medimate_dashboard'),
]+ static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)