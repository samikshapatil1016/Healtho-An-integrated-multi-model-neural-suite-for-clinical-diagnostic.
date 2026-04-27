import os
import tensorflow as tf
import tensorflow_hub as hub
import joblib
from django.apps import AppConfig
from django.conf import settings

class CoreConfig(AppConfig):
    name = 'core'

    # Registry for all AI components
    models_registry = {}

    def ready(self):
        # 1. Paths
        models_dir = os.path.join(settings.BASE_DIR, 'core', 'ai_models')
        
        # 2. Standard H5 Models (Your existing ones)
        model_files = {
            'brain': 'brainac12c.h5',
            'xray': 'x-ray_best.h5',
            'stomach': 'final_sto.h5',
            'malaria': 'malaria_best.h5',
            # Add the lung model here
            'lung': 'yamnet_transfer_final.keras' 
        }

        print("--- Initializing AI Models & Audio Components ---")
        
        # Load Keras Models
        for key, filename in model_files.items():
            path = os.path.join(models_dir, filename)
            if os.path.exists(path):
                try:
                    self.models_registry[key] = tf.keras.models.load_model(path)
                    print(f"{key.upper()} model loaded.")
                except Exception as e:
                    print(f"Error loading {key}: {e}")

        # 3. Load Stethoscope Specific Components
        # Load Label Encoder
        encoder_path = os.path.join(models_dir, 'label_encoder.pkl')
        if os.path.exists(encoder_path):
            self.models_registry['lung_encoder'] = joblib.load(encoder_path)
            print("Lung Label Encoder loaded.")

        # Load YAMNet (This stays in RAM)
        try:
            print("Loading YAMNet from TF Hub...")
            self.models_registry['yamnet'] = hub.load("https://tfhub.dev/google/yamnet/1")
            print("YAMNet Feature Extractor loaded.")
        except Exception as e:
            print(f"Error loading YAMNet: {e}")

        print("------------------------------------------------")