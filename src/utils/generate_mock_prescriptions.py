import os
from PIL import Image, ImageDraw, ImageFont
import random

def create_prescription(filename, drugs, title="MEDICAL PRESCRIPTION"):
    # Create a blank white A4-ish page
    img = Image.new('RGB', (800, 1000), color=(255, 255, 255))
    d = ImageDraw.Draw(img)
    
    # Try to load a built-in readable font, fallback to default
    try:
        # Use a generic large readable font for testing EasyOCR
        font_num = 40
        font_title = ImageFont.truetype("arial.ttf", 60)
        font = ImageFont.truetype("arialbd.ttf", 45) # bold so it's clear
        font2 = ImageFont.truetype("arial.ttf", 35)
    except:
        font_title = ImageFont.load_default()
        font = ImageFont.load_default()
        font2 = ImageFont.load_default()
        
    # Draw header
    d.text((50, 50), title, font=font_title, fill=(0, 0, 100))
    d.line([(50, 120), (750, 120)], fill=(0,0,0), width=3)
    
    # Draw Date and Patient info
    d.text((50, 150), f"Patient: Jane Doe", font=font2, fill=(0, 0, 0))
    d.text((600, 150), f"Age: 45", font=font2, fill=(0, 0, 0))
    
    d.text((50, 220), "Rx:", font=font_title, fill=(200, 0, 0))
    
    # Draw drugs
    y_text = 300
    for idx, drug in enumerate(drugs, 1):
        d.text((80, y_text), f"{idx}. {drug}", font=font, fill=(0, 0, 0))
        d.text((120, y_text + 50), "- Take 1 pill orally every 12 hours", font=font2, fill=(100, 100, 100))
        y_text += 120
        
    # Doctor signature
    d.text((550, 850), "Dr. Smith, MD", font=font2, fill=(0, 0, 150))
    
    img.save(filename)
    print(f"✅ Generated: {filename} with drugs: {drugs}")

if __name__ == "__main__":
    out_dir = "sample_prescriptions"
    os.makedirs(out_dir, exist_ok=True)
    
    # Larger lists from our database/online knowledge
    pneumonia_drugs = ["Amoxicillin", "Azithromycin", "Levofloxacin", "Ceftriaxone", "Doxycycline", "Clarithromycin", "Moxifloxacin", "Cefuroxime", "Cefpodoxime", "Linezolid"]
    non_pneumonia_drugs = ["Ibuprofen", "Homeopathic", "Metformin", "Atorvastatin", "Amlodipine", "Lisinopril", "Losartan", "Albuterol", "Pantoprazole", "Gabapentin", "Sertraline"]
    
    print("Generating 10 random prescriptions...")
    
    for i in range(1, 11):
        # Decide the type of prescription randomly
        rx_type = random.choice(["mixed", "pneumonia_only", "non_pneumonia_only"])
        num_drugs = random.randint(3, 6) # always between 3 and 6 drugs
        
        selected_drugs = []
        if rx_type == "pneumonia_only":
            selected_drugs = random.sample(pneumonia_drugs, num_drugs)
            title = "Rx: PNEUMONIA ONLY"
        elif rx_type == "non_pneumonia_only":
            selected_drugs = random.sample(non_pneumonia_drugs, num_drugs)
            title = "Rx: NON-PNEUMONIA (Unrelated)"
        else:
            # Mixed: pick half from each
            p_count = random.randint(1, num_drugs - 1)
            np_count = num_drugs - p_count
            selected_drugs = random.sample(pneumonia_drugs, p_count) + random.sample(non_pneumonia_drugs, np_count)
            random.shuffle(selected_drugs)
            title = "Rx: MIXED DRUGS"
            
        filename = os.path.join(out_dir, f"prescription_{i:02d}_{rx_type}.png")
        create_prescription(filename, selected_drugs, title)
    
    print("\nAll 10 randomized sample prescriptions generated successfully in the 'sample_prescriptions' folder!")
