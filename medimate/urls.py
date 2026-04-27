# medimate/urls.py

from django.contrib import admin
from django.urls import path, include  # <-- Make sure 'include' is imported

urlpatterns = [
    # Path for the Django Admin interface
    path('admin/', admin.site.urls),
    
    # Connect the root path (/) to your core app's URLs
    # This means when a user visits http://127.0.0.1:8000/, Django will look 
    # inside medimate/core/urls.py for a matching path.
    path('', include('core.urls')), 
]
