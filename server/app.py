from flask import Flask, request, jsonify
from flask_cors import CORS
import numpy as np
import cv2
import base64
import io
from PIL import Image
import os
from ultralytics import YOLO
import easyocr
import time

app = Flask(__name__)
CORS(app)

# Initialize YOLOv8 model for license plate detection
# Using a model specifically trained for license plates
vehicle_model = YOLO('yolov8n.pt')  # Fallback to nano model for speed

# Initialize EasyOCR reader with English language
reader = easyocr.Reader(['en'])

# Store scanned plates to avoid duplicates
scanned_plates = []

def preprocess_image(image):
    try:
        # Convert to grayscale
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        
        # Apply bilateral filter to remove noise while keeping edges sharp
        blur = cv2.bilateralFilter(gray, 11, 17, 17)
        
        # Apply Sobel edge detection
        sobelx = cv2.Sobel(blur, cv2.CV_64F, 1, 0, ksize=3)
        sobely = cv2.Sobel(blur, cv2.CV_64F, 0, 1, ksize=3)
        sobel = np.sqrt(sobelx**2 + sobely**2).astype(np.uint8)
        
        # Apply threshold
        _, thresh = cv2.threshold(sobel, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
        
        # Apply morphological operations
        kernel = cv2.getStructuringElement(cv2.MORPH_RECT, (17, 3))
        morph = cv2.morphologyEx(thresh, cv2.MORPH_CLOSE, kernel)
        
        # Find contours
        contours, _ = cv2.findContours(morph, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        
        # Sort contours by area and keep the largest ones
        contours = sorted(contours, key=cv2.contourArea, reverse=True)[:10]
        
        for contour in contours:
            # Get the minimum area rectangle
            rect = cv2.minAreaRect(contour)
            box = cv2.boxPoints(rect)
            box = np.intp(box)  # Using intp instead of int0
            
            # Get width and height of the rectangle
            width = rect[1][0]
            height = rect[1][1]
            
            # Skip if width or height is zero
            if width == 0 or height == 0:
                continue
                
            # Check if the rectangle has a reasonable aspect ratio for a license plate
            aspect_ratio = max(width, height) / min(width, height)
            if 2.0 <= aspect_ratio <= 5.0:  # License plates typically have aspect ratios between 2 and 5
                # Get the corners of the rectangle
                pts = np.float32(box)
                rect = np.zeros((4, 2), dtype="float32")
                
                # Order points in top-left, top-right, bottom-right, bottom-left order
                s = pts.sum(axis=1)
                rect[0] = pts[np.argmin(s)]  # Top-left
                rect[2] = pts[np.argmax(s)]  # Bottom-right
                
                diff = np.diff(pts, axis=1)
                rect[1] = pts[np.argmin(diff)]  # Top-right
                rect[3] = pts[np.argmax(diff)]  # Bottom-left
                
                # Get width and height of the plate
                widthA = np.sqrt(((rect[2][0] - rect[3][0]) ** 2) + ((rect[2][1] - rect[3][1]) ** 2))
                widthB = np.sqrt(((rect[1][0] - rect[0][0]) ** 2) + ((rect[1][1] - rect[0][1]) ** 2))
                maxWidth = max(int(widthA), int(widthB))
                
                heightA = np.sqrt(((rect[1][0] - rect[2][0]) ** 2) + ((rect[1][1] - rect[2][1]) ** 2))
                heightB = np.sqrt(((rect[0][0] - rect[3][0]) ** 2) + ((rect[0][1] - rect[3][1]) ** 2))
                maxHeight = max(int(heightA), int(heightB))
                
                # Skip if dimensions are too small
                if maxWidth < 50 or maxHeight < 10:
                    continue
                
                # Construct destination points
                dst = np.array([
                    [0, 0],
                    [maxWidth - 1, 0],
                    [maxWidth - 1, maxHeight - 1],
                    [0, maxHeight - 1]
                ], dtype="float32")
                
                # Calculate perspective transform matrix and apply it
                M = cv2.getPerspectiveTransform(rect, dst)
                warped = cv2.warpPerspective(image, M, (maxWidth, maxHeight))
                
                # Apply additional preprocessing for better OCR
                warped_gray = cv2.cvtColor(warped, cv2.COLOR_BGR2GRAY)
                warped_blur = cv2.GaussianBlur(warped_gray, (5, 5), 0)
                warped_thresh = cv2.threshold(warped_blur, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)[1]
                
                # Save debug image
                debug_dir = "debug_images"
                if not os.path.exists(debug_dir):
                    os.makedirs(debug_dir)
                cv2.imwrite(f"{debug_dir}/plate_{time.time()}.jpg", warped_thresh)
                
                return warped_thresh
        
        return None
    except Exception as e:
        print(f"Error in preprocessing: {str(e)}")
        return None

@app.route('/api/scan', methods=['POST'])
def scan_plate():
    try:
        # Get the image data from the request
        data = request.json
        image_data = data.get('image')
        
        if not image_data:
            return jsonify({'error': 'No image data provided'}), 400
        
        # Decode base64 image
        image_bytes = base64.b64decode(image_data.split(',')[1])
        image = Image.open(io.BytesIO(image_bytes))
        image_np = np.array(image)
        
        # Convert to BGR for OpenCV
        if len(image_np.shape) == 3 and image_np.shape[2] == 3:
            image_cv = cv2.cvtColor(image_np, cv2.COLOR_RGB2BGR)
        else:
            image_cv = image_np
        
        # Save debug image
        debug_dir = "debug_images"
        if not os.path.exists(debug_dir):
            os.makedirs(debug_dir)
        cv2.imwrite(f"{debug_dir}/original_{time.time()}.jpg", image_cv)
        
        # Initialize detected_plates list
        detected_plates = []
        
        # Try direct OCR on the entire image first
        ocr_results = reader.readtext(image_cv, 
                                    paragraph=False,
                                    batch_size=1,
                                    detail=1,
                                    contrast_ths=0.2,
                                    adjust_contrast=0.5,
                                    width_ths=0.5,
                                    height_ths=0.5,
                                    slope_ths=0.1,
                                    ycenter_ths=0.5)
        
        if ocr_results:
            print("Direct OCR results:", ocr_results)
            for result in ocr_results:
                text = result[1]
                ocr_conf = result[2]
                
                # Basic validation for license plate format
                if len(text) >= 5 and any(c.isalpha() for c in text) and any(c.isdigit() for c in text):
                    # Check if this plate is already scanned
                    if text not in [p['number'] for p in scanned_plates]:
                        plate_data = {
                            'number': text,
                            'confidence': ocr_conf,
                            'timestamp': time.strftime('%Y-%m-%d %H:%M:%S')
                        }
                        scanned_plates.append(plate_data)
                        detected_plates.append(plate_data)  # Add to detected_plates
                        print(f"Detected plate from direct OCR: {text} with confidence: {ocr_conf}")
        
        # Run YOLOv8 detection for vehicles with lower confidence threshold
        results = vehicle_model(image_cv, conf=0.25)  # Lower confidence threshold
        
        for result in results:
            boxes = result.boxes
            for box in boxes:
                # Get box coordinates
                x1, y1, x2, y2 = map(int, box.xyxy[0])
                
                # Get class and confidence
                cls = int(box.cls[0])
                conf = float(box.conf[0])
                
                print(f"Detected object: class={cls}, confidence={conf}")
                
                # Check if it's a vehicle (class 2 is 'car', 5 is 'bus', 7 is 'truck' in COCO dataset)
                if cls in [2, 5, 7] and conf > 0.25:  # Lower confidence threshold
                    # Crop the vehicle region with some padding
                    padding = 50  # Increased padding
                    y1 = max(0, y1 - padding)
                    y2 = min(image_cv.shape[0], y2 + padding)
                    x1 = max(0, x1 - padding)
                    x2 = min(image_cv.shape[1], x2 + padding)
                    vehicle_img = image_cv[y1:y2, x1:x2]
                    
                    # Save debug image
                    cv2.imwrite(f"{debug_dir}/vehicle_{time.time()}.jpg", vehicle_img)
                    
                    # Preprocess the image to find license plate
                    plate_img = preprocess_image(vehicle_img)
                    
                    if plate_img is not None:
                        # Use EasyOCR to read the text with more lenient parameters
                        ocr_results = reader.readtext(plate_img, 
                                                    paragraph=False,
                                                    batch_size=1,
                                                    detail=1,
                                                    contrast_ths=0.2,  # More lenient contrast threshold
                                                    adjust_contrast=0.5,
                                                    width_ths=0.5,    # More lenient width threshold
                                                    height_ths=0.5,   # More lenient height threshold
                                                    slope_ths=0.1,    # Allow more slope
                                                    ycenter_ths=0.5)  # More lenient y-center threshold
                        
                        if ocr_results:
                            # Extract text and confidence
                            text = ocr_results[0][1]
                            ocr_conf = ocr_results[0][2]
                            
                            print(f"OCR Result: {text} (confidence: {ocr_conf})")
                            
                            # Basic validation for license plate format
                            if len(text) >= 5 and any(c.isalpha() for c in text) and any(c.isdigit() for c in text):
                                # Check if this plate is already scanned
                                if text not in [p['number'] for p in scanned_plates]:
                                    plate_data = {
                                        'number': text,
                                        'confidence': ocr_conf,
                                        'timestamp': time.strftime('%Y-%m-%d %H:%M:%S')
                                    }
                                    scanned_plates.append(plate_data)
                                    detected_plates.append(plate_data)  # Add to detected_plates
                                    print(f"Detected plate: {text} with confidence: {ocr_conf}")
        
        print(f"Sending response with {len(detected_plates)} detected plates")
        return jsonify({
            'success': True,
            'plates': detected_plates,
            'all_plates': scanned_plates
        })
    
    except Exception as e:
        print(f"Error: {str(e)}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/plates', methods=['GET'])
def get_plates():
    return jsonify(scanned_plates)

@app.route('/api/plates/<plate_number>', methods=['DELETE'])
def delete_plate(plate_number):
    global scanned_plates
    scanned_plates = [p for p in scanned_plates if p['number'] != plate_number]
    return jsonify({'success': True})

if __name__ == '__main__':
    app.run(debug=True, port=5000) 