import torch
import torch.nn as nn
from torchvision import transforms
from PIL import Image
import timm

class XRayAnalyzer:
    def __init__(self, model_path, device='cpu'):
        self.device = torch.device('cuda' if torch.cuda.is_available() and device == 'cuda' else 'cpu')
        self.classes = ['Normal', 'Pneumonia']
        self.model = self._load_model(model_path)
        
        # Standard transformations for EfficientNet
        self.transform = transforms.Compose([
            transforms.Resize((300, 300)), # efficientnet_b3 typical input size
            transforms.ToTensor(),
            transforms.Normalize(mean=[0.485, 0.456, 0.406], std=[0.229, 0.224, 0.225])
        ])

    def _load_model(self, model_path):
        try:
            # Recreate architecture
            model = timm.create_model('efficientnet_b3', pretrained=False, num_classes=2)
            
            # Since the user used 'optimizer = optim.Adam(model.parameters())' in their training script,
            # they likely saved a state_dict rather than the whole model object.
            # Handle both `model.state_dict()` and `torch.save(model)` cases
            checkpoint = torch.load(model_path, map_location=self.device)
            if isinstance(checkpoint, dict):
                model.load_state_dict(checkpoint)
            else:
                model = checkpoint # if they saved the entire model
                
            model = model.to(self.device)
            model.eval()
            return model
        except Exception as e:
            print(f"Error loading model from {model_path}: {e}")
            return None

    def analyze_image(self, image_file):
        """
        Runs inference on an uploaded X-Ray image file.
        Returns the predicted diagnosis ('Normal' or 'Pneumonia') and confidence score.
        """
        if self.model is None:
            return "Model Not Loaded", 0.0

        try:
            # Open image (image_file can be a file-like object from Streamlit)
            image = Image.open(image_file).convert('RGB')
            img_tensor = self.transform(image).unsqueeze(0).to(self.device)
            
            with torch.no_grad():
                outputs = self.model(img_tensor)
                probabilities = torch.nn.functional.softmax(outputs, dim=1)
                confidence, predicted = torch.max(probabilities, 1)
                
                prediction_idx = predicted.item()
                diagnosis = self.classes[prediction_idx]
                score = confidence.item()
                
            return diagnosis, score

        except Exception as e:
            print(f"Error analyzing image: {e}")
            return "Error", 0.0

if __name__ == "__main__":
    # Quick standalone test if run directly
    analyzer = XRayAnalyzer(model_path='best_model_v2.pth')
    print("X-Ray module initialized!")
