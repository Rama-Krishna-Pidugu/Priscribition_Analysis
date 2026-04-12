# Medical Prescription & X-Ray AI Validator

This project is an AI-powered medical tool designed to validate prescriptions against a patient's diagnosis derived from a Chest X-Ray.

## 🚀 Features
- **X-Ray Diagnosis**: Uses a deep learning model (EfficientNet-B3) to classify Chest X-Rays as 'Normal' or 'Pneumonia'.
- **Prescription OCR**: Extracts text from prescription images using EasyOCR.
- **Drug Validation**: Matches extracted drugs against a medical database and verifies if they are recommended for the diagnosed condition.
- **Interactive UI**: Built with Streamlit for an easy-to-use interface.

## 🛠️ Setup and Installation

### Prerequisites
- Python 3.x
- CUDA-enabled GPU (recommended for EasyOCR performance)

### Installation
1. Clone the repository:
   ```bash
   git clone <repository-url>
   cd Priscribition
   ```

2. Create and activate a virtual environment:
   ```bash
   python -m venv venv
   # Windows:
   .\venv\Scripts\activate
   # Linux/Mac:
   source venv/bin/activate
   ```

3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

## 💻 Usage
Run the Streamlit application:
```bash
streamlit run app.py
```

1. Upload a **Chest X-Ray** image.
2. Upload one or more **Prescription** images.
3. Click **Run AI Pipeline Analysis** to see the diagnosis and validation results.

## 📂 Project Structure
- `app.py`: Streamlit frontend application.
- `xray_model.py`: X-Ray classification logic.
- `prescription_ocr.py`: OCR and drug mapping logic.
- `database/`: Contains the drug knowledge base.
- `sample_prescriptions/`: Sample images for testing.
- `best_model_v2.pth`: Pre-trained X-Ray model weights.
