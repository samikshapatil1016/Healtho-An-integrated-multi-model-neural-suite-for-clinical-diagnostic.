from django.contrib import admin
from .models import Doctor, Patient, StethoscopeRecording, XRayReport

admin.site.register(Doctor)
admin.site.register(Patient)
admin.site.register(StethoscopeRecording)
admin.site.register(XRayReport)