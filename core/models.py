from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone
import os
from django.db import models


class Doctor(models.Model):
    id = models.BigAutoField(primary_key=True)
    user = models.OneToOneField(User, on_delete=models.CASCADE, null=True, blank=True)
    doctor_id = models.CharField(max_length=20, unique=True)
    full_name = models.CharField(max_length=100)
    specialization = models.CharField(max_length=100)
    # Added default to prevent migration prompts
    department = models.CharField(max_length=100, default="General", blank=True)

    def __str__(self):
        return f"Dr. {self.full_name}"

class Patient(models.Model):
    id = models.BigAutoField(primary_key=True)
    
    SEVERITY_CHOICES = [
        ('CRITICAL', 'Critical'),
        ('SEVERE', 'Severe'),
        ('MODERATE', 'Moderate'),
        ('MILD', 'Mild'),
    ]

    # Added default='TEMP' just to satisfy the unique requirement for existing rows
    patient_id = models.CharField(max_length=20, unique=True, default="PENDING")
    name = models.CharField(max_length=100)
    age = models.IntegerField(default=0) # Default number
    gender = models.CharField(max_length=10, default="Unknown")
    severity_level = models.CharField(max_length=10, choices=SEVERITY_CHOICES, default='MILD')
    blood_group = models.CharField(max_length=5, blank=True, null=True)
    allergies = models.TextField(blank=True, null=True)
    current_medicines = models.TextField(blank=True, null=True)
    next_appointment = models.DateField(blank=True, null=True)
    
    # Advanced Medical Info (Added blank=True so these aren't mandatory in forms)
    emergency_contact_name = models.CharField(max_length=100, default="N/A", blank=True)
    emergency_contact_number = models.CharField(max_length=20, default="000", blank=True)
    diseases = models.TextField(default="None", blank=True)
    medications = models.TextField(default="None", blank=True)
    
    # Use default=timezone.now for date fields
    next_checkup = models.DateTimeField(default=timezone.now, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name



def get_stethoscope_upload_path(instance, filename):
    """
    Determines the upload path dynamically.
    Path: media/recordings/lung/<label>/<filename>
    """
    # Use the predicted label as the folder name. 
    # If for some reason label is empty, default to 'unclassified'
    folder_name = instance.label if instance.label else "unclassified"
    
    # Return the full path
    return os.path.join('recordings', 'lung', folder_name, filename)

class StethoscopeRecording(models.Model):
    id = models.BigAutoField(primary_key=True)
    patient = models.ForeignKey(Patient, on_delete=models.CASCADE, related_name='recordings')
    
    # Updated to use the dynamic function
    audio_file = models.FileField(upload_to=get_stethoscope_upload_path)
    
    label = models.CharField(max_length=100)
    confidence = models.FloatField()
    recorded_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.patient.name} - {self.label} ({self.recorded_at.strftime('%Y-%m-%d')})"

class XRayReport(models.Model):
    id = models.BigAutoField(primary_key=True)
    patient = models.ForeignKey(Patient, on_delete=models.CASCADE, related_name='xrays')
    image = models.ImageField(upload_to='xrays/')
    analysis_result = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)