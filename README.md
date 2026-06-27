# 🚗 Vehicle Number Plate Scanner

An AI-powered Vehicle Number Plate Scanner built with **React.js**, **Flask**, **YOLOv8**, and **EasyOCR**. The application detects and recognizes vehicle license plates in real time using a live webcam or uploaded images.

---

## 📸 Demo

> Add screenshots or a demo GIF here.

![Home Page](./assets/home.png)

---

## ✨ Features

- 🚘 Real-time vehicle number plate detection
- 🔤 OCR-based text extraction using EasyOCR
- 📷 Live webcam support
- 🖼️ Image upload for scanning
- 🔄 Automatic & manual scanning modes
- 📊 Confidence score for detected plates
- 🕒 Scan history with timestamps
- 🗑️ Delete scanned records
- 📱 Responsive UI with Tailwind CSS

---

## 🛠️ Tech Stack

### Frontend
- React.js
- Vite
- Tailwind CSS
- React Webcam

### Backend
- Flask
- Python

### AI / Machine Learning
- YOLOv8
- EasyOCR
- OpenCV
- NumPy

---

## 📂 Project Structure

```
vechile-numberScan/
│
├── client/                 # React Frontend
│   ├── src/
│   ├── public/
│   └── package.json
│
├── server/                 # Flask Backend
│   ├── app.py
│   ├── requirements.txt
│   ├── yolov8n.pt
│   ├── yolov8s.pt
│   └── venv/
│
└── README.md
```

---

# 🚀 Getting Started

## 1️⃣ Clone the Repository

```bash
git clone https://github.com/Raopriyanshuu/vechile-numberScan.git
cd vechile-numberScan
```

---

## 2️⃣ Backend Setup

Navigate to the server folder.

```bash
cd server
```

### Create a Virtual Environment

> **Use Python 3.11**

```bash
py -3.11 -m venv venv
```

### Activate the Virtual Environment

**Windows (Git Bash)**

```bash
source venv/Scripts/activate
```

**Windows (CMD)**

```cmd
venv\Scripts\activate
```

### Install Dependencies

```bash
pip install -r requirements.txt
```

### Run Backend

```bash
python app.py
```

The backend will run at:

```
http://127.0.0.1:5000
```

---

## 3️⃣ Frontend Setup

Open another terminal.

```bash
cd client
```

Install dependencies

```bash
npm install
```

Run the frontend

```bash
npm run dev
```

The frontend will run at

```
http://localhost:5173
```

---

# 📖 How It Works

1. Open the application.
2. Allow camera access.
3. Click **Scan Plate** or **Start Auto Scan**.
4. The image is sent to the Flask backend.
5. YOLOv8 detects the license plate.
6. EasyOCR extracts the plate number.
7. Results are displayed with confidence and timestamp.

---

# 📷 Screenshots

| Home Page | Detection |
|-----------|-----------|
| Add Screenshot | Add Screenshot |

---

# 🔮 Future Improvements

- Vehicle detection before plate detection
- Multiple plate detection
- Export scan history
- Database integration
- User authentication
- Cloud deployment
- Dark mode
- Mobile optimization

---

# 🤝 Contributing

Contributions are welcome!

1. Fork the repository.
2. Create a new branch.

```bash
git checkout -b feature-name
```

3. Commit your changes.

```bash
git commit -m "Add new feature"
```

4. Push to your branch.

```bash
git push origin feature-name
```

5. Open a Pull Request.

---

# 👨‍💻 Author

**Raosaheb Priyanshu**

- GitHub: https://github.com/Raopriyanshuu
- LinkedIn: https://www.linkedin.com/in/htmlpriyanshu/

---

# ⭐ Show Your Support

If you found this project useful, consider giving it a ⭐ on GitHub!