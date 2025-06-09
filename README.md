# Vehicle Number Plate Scanner

This application uses YOLOv8 for vehicle detection and EasyOCR for number plate recognition. It consists of a React frontend and a Python Flask backend.

## Features

- Real-time number plate scanning using YOLOv8 and EasyOCR
- Automatic and manual scanning modes
- Display of scanned plates with timestamps and confidence scores
- Ability to delete scanned plates
- Responsive design with Tailwind CSS

## Setup Instructions

### Backend Setup

1. Navigate to the server directory:
   ```
   cd server
   ```

2. Create a virtual environment (optional but recommended):
   ```
   python -m venv venv
   ```

3. Activate the virtual environment:
   - Windows:
     ```
     venv\Scripts\activate
     ```
   - macOS/Linux:
     ```
     source venv/bin/activate
     ```

4. Install the required packages:
   ```
   pip install -r requirements.txt
   ```

5. Run the Flask server:
   ```
   python app.py
   ```

### Frontend Setup

1. Navigate to the client directory:
   ```
   cd client
   ```

2. Install the required packages:
   ```
   npm install
   ```

3. Run the development server:
   ```
   npm run dev
   ```

## Usage

1. Open the application in your browser (typically at http://localhost:5173)
2. Allow camera access when prompted
3. Use the "Scan Plate" button to manually scan a number plate
4. Or use the "Start Auto-Scan" button to automatically scan every 3 seconds
5. Scanned plates will appear in the list below with timestamps and confidence scores
6. Use the delete button to remove plates from the list

## Troubleshooting

- If the camera doesn't work, make sure you've granted camera permissions in your browser
- If scanning doesn't work, check that both the frontend and backend servers are running
- For best results, ensure good lighting and hold the camera steady
- The YOLOv8 model may take a few seconds to load on first run

## Technologies Used

- Frontend: React, Tailwind CSS
- Backend: Flask, YOLOv8, EasyOCR
- Camera: react-webcam 