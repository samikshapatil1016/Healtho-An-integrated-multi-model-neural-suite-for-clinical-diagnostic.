from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.apps import apps
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.db.models import Q
import numpy as np
import io
import os
import json
import librosa
import tensorflow as tf
from PIL import Image
from openai import OpenAI
from dotenv import load_dotenv
from .models import Patient

# Import your SQLite Models
from .models import Doctor, Patient, StethoscopeRecording, XRayReport

# --- 1. Basic Navigation ---
def index(request): return render(request, 'core/index.html')
def about(request): return render(request, 'core/about.html')
def contact(request): return render(request, 'core/contact.html')
def services(request): return render(request, 'core/services.html')
def features(request): return render(request, 'core/features.html')

# --- 2. Doctor Authentication & Access ---
def medimate(request):
    """ Main login logic for Medimate """
    if request.method == 'POST':
        doc_id = request.POST.get('doctor_id')
        doctor = Doctor.objects.filter(doctor_id=doc_id).first()
        
        if doctor:
            request.session['doctor_id'] = doctor.doctor_id
            request.session['doctor_name'] = doctor.full_name
            return redirect('medimate_dashboard')
        else:
            messages.error(request, "Invalid Doctor ID. Please register first.")
            
    return render(request, 'core/medimate.html')

def doctor_login(request):
    """ Explicit view for the doctor-login/ path """
    return render(request, 'core/doctor_login.html')

def medimate_register(request):
    if request.method == 'POST':
        doc_id = request.POST.get('doc_id')
        name = request.POST.get('full_name')
        spec = request.POST.get('specialization')
        dept = request.POST.get('department')

        if Doctor.objects.filter(doctor_id=doc_id).exists():
            messages.error(request, "Doctor ID already registered.")
        else:
            Doctor.objects.create(
                doctor_id=doc_id, full_name=name, 
                specialization=spec, department=dept
            )
            messages.success(request, "Registration successful! Please login.")
            return redirect('medimate')
            
    return render(request, 'core/register.html')

# --- 3. Dashboards ---
from .models import Patient, StethoscopeRecording

def medimate_dashboard(request):
    if request.method == 'POST':
        # 1. Capture data from the form
        name = request.POST.get('name')
        
        # 2. Only create if name is present to prevent IntegrityError
        if name:
            Patient.objects.create(
                name=name,
                patient_id=request.POST.get('patient_id'),
                age=request.POST.get('age'),
                gender=request.POST.get('gender'),
                severity_level=request.POST.get('severity_level'),
                diseases=request.POST.get('diseases'),
                blood_group=request.POST.get('blood_group'),
                allergies=request.POST.get('allergies'),
                current_medicines=request.POST.get('current_medicines'),
                # Ensure empty date string is converted to None for the database
                next_appointment=request.POST.get('next_appointment') or None 
            )
        
        # 3. Redirect to dashboard to prevent duplicate submissions on refresh
        return redirect('medimate_dashboard') 

    # This part runs for GET requests
    patients = Patient.objects.all().order_by('-id')
    recordings = StethoscopeRecording.objects.all().order_by('-recorded_at')
    
    context = {
        'patients': patients,
        'recordings': recordings,
        'critical_count': patients.filter(severity_level='CRITICAL').count(),
    }
    return render(request, 'core/medimate_dashboard.html', context)


def doctor_dashboard(request):
    """ View for the dashboard/ path using doctor.html """
    return render(request, 'core/doctor.html')

# --- 4. Patient Management ---
def patient_management(request):
    if request.method == 'POST':
        Patient.objects.create(
            patient_id=request.POST.get('pid'),
            name=request.POST.get('pname'),
            age=request.POST.get('page'),
            gender=request.POST.get('pgender'),
            severity_level=request.POST.get('pseverity', 'MILD'),
            emergency_contact_name=request.POST.get('e_name'),
            emergency_contact_number=request.POST.get('e_phone'),
            diseases=request.POST.get('pdisease'),
            medications=request.POST.get('pmeds'),
            next_checkup=request.POST.get('pnext_date')
        )
        messages.success(request, "Patient record created successfully.")
        return redirect('patient_management')

    query = request.GET.get('search', '')
    if query:
        patients = Patient.objects.filter(Q(name__icontains=query) | Q(patient_id__icontains=query))
    else:
        patients = Patient.objects.all()
    
    return render(request, 'core/patients.html', {'patients': patients, 'query': query})

def delete_patient(request, pk):
    patient = get_object_or_404(Patient, pk=pk)
    patient.delete()
    messages.success(request, "Patient record deleted successfully.")
    return redirect('patient_management')

# --- 5. AI Tool: X-Ray Analysis ---
def xray_analysis(request):
    """ Serves the UI for the X-Ray Analysis tool """
    return render(request, 'core/xray_analysis.html')

@csrf_exempt
# AI Analysis Engine
def process_diagnosis(request):
    if request.method == 'POST' and request.FILES.get('image'):
        try:
            # 1. Get data from the Aesthetic UI
            uploaded_file = request.FILES['image']
            scan_type = request.POST.get('type') # 'xray', 'brain', 'stomach', 'malaria'

            # 2. Grab the pre-loaded models from RAM (Fastest way)
            registry = apps.get_app_config('core').models_registry 
            model = registry.get(scan_type)
            
            if not model:
                return JsonResponse({'success': False, 'error': f'Model {scan_type} not found in system.'})

            # 3. Model-Specific Configurations
            # The labels MUST match the alphabetical order of your training folders
            CONFIG = {
                'brain': {
                    'labels': ["Glioma", "Meningioma", "No Tumor", "Pituitary"],
                    'size': (150, 150),
                    'is_binary': False
                },
                'xray': {
                    'labels': ["Normal", "Pneumonia"],
                    'size': (224, 224),
                    'is_binary': True
                },
                'stomach': {
                    'labels': ["Tumor","No Tumor"],
                    'size': (224, 224),
                    'is_binary': True
                },
                'malaria': {
                    'labels': ["Parasitized","Uninfected"],
                    'size': (224, 224),
                    'is_binary': True
                }
            }

            active_c = CONFIG.get(scan_type)

            # 4. Neural Pre-processing
            # We convert to RGB to ensure 3-channel input even if user uploads grayscale
            img = Image.open(uploaded_file).convert('RGB').resize(active_c['size'])
            img_array = np.array(img).astype('float32') / 255.0
            img_array = np.expand_dims(img_array, axis=0)

            # 5. Execute Prediction
            prediction = model.predict(img_array)
            
            # 6. Result Extraction Logic
            if not active_c['is_binary']:
                # Brain model uses Softmax (Multiclass)
                idx = np.argmax(prediction[0])
                result_text = active_c['labels'][idx]
                conf = float(prediction[0][idx])
            else:
                # Other models use Sigmoid (Binary)
                # prob > 0.5 is class at index 1
                prob = float(prediction[0][0])
                idx = 1 if prob > 0.5 else 0
                result_text = active_c['labels'][idx]
                conf = prob if idx == 1 else (1 - prob)

            return JsonResponse({
                'success': True,
                'label': result_text,
                'confidence': f"{conf * 100:.1f}%",
                'raw_conf': conf * 100
            })

        except Exception as e:
            return JsonResponse({'success': False, 'error': str(e)})

    return JsonResponse({'success': False, 'error': 'Invalid Request Method'})

# --- 6. AI Tool: Smart Stethoscope ---
def smart_stethoscope(request):
    patients = Patient.objects.all().order_by('name')
    return render(request, 'core/smart_stethoscope.html', {'patients': patients})

def connect_view(request):
    """ View for the connect/ path """
    return render(request, 'core/smart_stethoscope_connect.html')


@csrf_exempt
def stethoscope_api(request):
    """ Handles both Quick Add and Audio Processing logic """
    if request.method == 'POST':
        # 1. HANDLE QUICK ADD
        if request.POST.get('quick_add_only') == 'true':
            name = request.POST.get('name')
            p_id_str = request.POST.get('patient_id_str')
            if name and p_id_str:
                Patient.objects.get_or_create(name=name, patient_id=p_id_str)
                return JsonResponse({'status': 'success'})
            return JsonResponse({'error': 'Missing fields'}, status=400)

        # 2. HANDLE AUDIO PROCESSING
        audio_file = request.FILES.get('audio_file')
        patient_db_id = request.POST.get('patient_id')

        if not audio_file:
            return JsonResponse({'error': 'No audio file provided'}, status=400)

        try:
            core_config = apps.get_app_config('core')
            model = core_config.models_registry.get('lung')
            encoder = core_config.models_registry.get('lung_encoder')
            yamnet = core_config.models_registry.get('yamnet')

            # --- AI Inference ---
            # We process the file in memory first
            wav, _ = librosa.load(audio_file, sr=16000, mono=True)
            waveform = tf.convert_to_tensor(wav, dtype=tf.float32)
            _, embeddings, _ = yamnet(waveform)
            emb = np.mean(embeddings.numpy(), axis=0).reshape(1, -1)
            
            preds = model.predict(emb, verbose=0)[0]
            label = encoder.classes_[np.argmax(preds)]
            confidence = float(np.max(preds)) * 100

            # --- DATABASE SAVING ---
            if patient_db_id:
                patient = Patient.objects.filter(id=patient_db_id).first()
                if patient:
                    # IMPORTANT: We pass the label here. 
                    # Django will then use this label to create the folder path.
                    StethoscopeRecording.objects.create(
                        patient=patient, 
                        audio_file=audio_file, # Django moves the file to the folder now
                        label=label, 
                        confidence=confidence
                    )

            return JsonResponse({
                'label': str(label), 
                'confidence': f"{confidence:.1f}%",
                'advice': "Consult a specialist for further evaluation."
            })
            
        except Exception as e:
            return JsonResponse({'error': str(e)}, status=500)

    return JsonResponse({'error': 'Method not allowed'}, status=405)
# --- 7. Additional Tools ---
def assistant_nurse(request):
    """ View for the nurse/ path """
    return render(request, 'core/assistant_nurse.html')

def medimate_tool(request):
    """ View for medimate-tool/ path """
    return redirect('medimate')

# --- 8. Chatbot Healtho ---
load_dotenv(dotenv_path=os.path.join(os.path.dirname(__file__), 'hf_token.env'))
client = OpenAI(base_url="https://router.huggingface.co/v1", api_key=os.environ.get("HF_TOKEN"))

@csrf_exempt
def chatbot_api(request):
    if request.method == "POST":
        try:
            data = json.loads(request.body)
            user_message = data.get("message")
            
            if not os.environ.get("HF_TOKEN"):
                return JsonResponse({"error": "API Key missing in backend environment"}, status=500)

            completion = client.chat.completions.create(
                model="meta-llama/Llama-3.1-8B-Instruct",
                messages=[
                    {"role": "system", "content": "You are Healtho, a helpful medical assistant."},
                    {"role": "user", "content": user_message}
                ],
                temperature=0.7,
                max_tokens=500
            )
            
            return JsonResponse({"response": completion.choices[0].message.content})
        except Exception as e:
            # This helps you see the actual error in the browser/terminal
            return JsonResponse({"error": str(e)}, status=500)
    return JsonResponse({"error": "Invalid request"}, status=400)