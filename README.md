#  Healtho – An Integrated Multi Model Neural Suite for Clinical Diagnostics 

##  Overview

Healtho is a full-stack healthcare web application developed using Django. It integrates multiple intelligent modules including lung sound analysis, X-ray image diagnosis, and a patient record management system (Medimate).

This project is designed to demonstrate the application of machine learning and web development in solving real-world healthcare problems.

## Key Modules

###  Lung Sound Analysis

* Processes respiratory audio signals
* Detects abnormalities using machine learning techniques

###  X-ray Analysis

* Analyzes medical images for disease detection
* Uses AI/ML models for prediction

###  Medimate (Patient Record Management)

* Stores and manages patient records
* Maintains medical history and reports
* Provides structured healthcare data management

##  Tech Stack

* Backend: Django
* Frontend: HTML, CSS, javascript
* Machine Learning: Python (Scikit-learn / TensorFlow)
* Image Processing: PIL
* Database: SQLite 


##  Project Structure

healtho-project/
│── lung_analysis/
│── xray_analysis/
│── medimate/
│── templates/
│── static/
│── manage.py
│── requirements.txt


## Machine Learning Models & Performance

Healtho integrates multiple AI models for different medical diagnostic tasks:

| SN | Model | Classes / Detection | Accuracy |
|----|------|-------------------|----------|
| 1 |  Lung Sound Analysis | Aasthma, Pneumonia, Bronchitis, COPD, Normal | 90% |
| 2 |  Brain Tumor Detection | Glioma, Meningioma, Pituitary, Normal | 86.12% |
| 3 |  Stomach Tumor Detection | Tumor / No Tumor | 92% |
| 4 |  Malaria Detection | Infected / Not Infected | 94% |
| 5 |  Pneumonia Detection | Normal / Pneumonia | 89% |

>  Note: These accuracies are based on trained models using available datasets and may vary in real-world scenarios.

##  Screenshots
###  Home Page
<img width="1600" height="820" alt="image" src="https://github.com/user-attachments/assets/cd4e9a87-1a0e-443f-8678-44b7516a9ba4" />

### AI Diagnostic Modules
<img width="1600" height="797" alt="image" src="https://github.com/user-attachments/assets/80856401-3cfd-45a4-b06b-b6a35001321f" />

### Medimate Dashboard
<img width="1600" height="796" alt="image" src="https://github.com/user-attachments/assets/ff79d1b2-712f-4edb-8dc8-5967092b7664" />

### X-Ray Analysis Module
<img width="1600" height="773" alt="image" src="https://github.com/user-attachments/assets/c890a594-27e7-4ad9-9264-85f91f22b658" />

### Lung Sound Analysis Module
<img width="1600" height="812" alt="image" src="https://github.com/user-attachments/assets/5220fff7-fdd1-4bf3-b74a-fc0906a14bc4" />


##  Future Scope

* Real-time lung sound analysis
* Advanced deep learning integration
* Doctor dashboard and analytics

## ⚠️ Disclaimer

This project is developed for **learning and academic purposes only**.
It is not intended for real-world medical use or clinical decision-making.

All datasets, models, and resources used in this project belong to their respective owners.
Proper credit has been given wherever applicable.

##  Contributing

Contributions are welcome for learning and improvement purposes.

GitHub: https://github.com/samikshapatil1016 
.
