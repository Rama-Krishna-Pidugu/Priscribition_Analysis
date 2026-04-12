import easyocr
import pandas as pd
import re
import numpy as np

class PrescriptionAnalyzer:
    def __init__(self, db_path='database/drug_usage.csv', gpu=True):
        print("Initializing EasyOCR...")
        # 'en' for English language. You can add more like 'hi' for Hindi if needed.
        self.reader = easyocr.Reader(['en'], gpu=gpu)
        print("Loading Drug Database...")
        try:
            # We treat the first column 'drug_name' as lowercase for fast lookup.
            self.db = pd.read_csv(db_path)
            self.db['drug_name_lower'] = self.db['drug_name'].astype(str).str.lower()
        except FileNotFoundError:
            print(f"Error: {db_path} not found. Please ensure extract_drug_usage.py was run.")
            self.db = pd.DataFrame(columns=['drug_name', 'description', 'indication', 'pharmacodynamics', 'mechanism_of_action', 'drug_name_lower'])

    def extract_text(self, image_file):
        """
        Uses EasyOCR to get text from the image bytes or path.
        Returns a list of extracted strings.
        """
        # EasyOCR accepts bytes natively if we use image.read() directly.
        # Streamlit uploaders give us file-like objects with a .read() method.
        try:
            img_bytes = image_file.read()
            # Perform OCR on the bytes
            results = self.reader.readtext(img_bytes, detail=0) # detail=0 means it only returns text strings, no bounding boxes
            return results
        except Exception as e:
            print(f"Error extracting text with OCR: {e}")
            return []

    def identify_drugs(self, ocr_text_list):
        """
        Matches extracted OCR words to the known drug database.
        Returns a list of drug dictionaries found.
        """
        found_drugs = []
        
        # Split messy OCR strings into single words or short phrases for better matching
        all_words = []
        for phrase in ocr_text_list:
            if isinstance(phrase, str):
                # Split by space or common punctuation
                words = re.split(r'[ \-,.]', phrase)
                all_words.extend([w.lower().strip() for w in words if len(w.strip()) > 3]) # Only words > 3 chars
            
        # We check each word against our database drug names
        # In a real-world scenario, you might want to use fuzzywuzzy/RapidFuzz here
        # to handle slight spelling mistakes from the OCR. For now, exact sub-matching suffices.
        
        for word in all_words:
            # Look for exact word matching in the database
            match = self.db[self.db['drug_name_lower'] == word]
            
            if not match.empty:
                # Add to found drugs if we haven't already
                drug_row = match.iloc[0]
                has_added = any(d['drug_name'] == drug_row['drug_name'] for d in found_drugs)
                
                if not has_added:
                    found_drugs.append({
                        'drug_name': drug_row['drug_name'],
                        'indication': str(drug_row['indication']),
                        'description': str(drug_row['description'])
                    })
                    
        return found_drugs

    def analyze_prescription(self, image_files, diagnosed_condition):
        """
        Main pipeline function for prescriptions:
        1. OCR all images to get text
        2. Identify drugs
        3. Match drugs' indications to the X-Ray diagnosis
        """
        all_ocr_results = []
        for file in image_files:
            file.seek(0) # Reset pointer just in case
            extracted_text = self.extract_text(file)
            all_ocr_results.extend(extracted_text)
            
        print(f"OCR Full Text: {all_ocr_results}")
        
        found_drugs = self.identify_drugs(all_ocr_results)
        
        results = []
        # Normalise diagnosed condition for matching (e.g. 'Pneumonia' -> 'pneumonia')
        condition_lower = diagnosed_condition.lower()
        
        for drug in found_drugs:
            indication = drug['indication'].lower()
            description = drug['description'].lower()
            
            is_recommended = False
            # Check if condition is in indication
            # Examples of conditions 'pneumonia', 'infection', 'respiratory'
            if condition_lower == 'pneumonia':
                keywords = ['pneumonia', 'antibacterial', 'infection', 'bacterial', 'antibiotic', 'respiratory']
                if any(kw in indication or kw in description for kw in keywords):
                    is_recommended = True
            elif condition_lower == 'normal':
                # If Normal, no severe disease-specific drugs are usually recommended explicitly for "normal"
                # This depends on logic. We simply flag true if it's a general supplement, etc.
                is_recommended = False
                
            results.append({
                'drug_name': drug['drug_name'],
                'ocr_confidence': 'High', # Placeholder for detail=1 mode from EasyOCR if implemented
                'is_recommended': is_recommended,
                'indication_snippet': drug['indication'][:150] + "..." if len(drug['indication']) > 150 else drug['indication']
            })
            
        return results, all_ocr_results
