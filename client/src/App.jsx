import { useState, useRef, useEffect } from "react";
import Webcam from "react-webcam";
import "./App.css";

function App() {
  const [scannedPlates, setScannedPlates] = useState([]);
  const [isProcessing, setIsProcessing] = useState(false);
  const [error, setError] = useState(null);
  const [autoScan, setAutoScan] = useState(false);
  const [scanInterval, setScanInterval] = useState(null);
  const webcamRef = useRef(null);

  // Fetch all plates on component mount
  useEffect(() => {
    fetchPlates();
  }, []);

  // Clean up interval on unmount
  useEffect(() => {
    return () => {
      if (scanInterval) {
        clearInterval(scanInterval);
      }
    };
  }, [scanInterval]);

  // Function to fetch all plates from the backend
  const fetchPlates = async () => {
    try {
      const response = await fetch('http://localhost:5000/api/plates');
      if (response.ok) {
        const data = await response.json();
        setScannedPlates(data);
      } else {
        setError('Failed to fetch plates');
      }
    } catch (err) {
      setError('Error connecting to server');
      console.error(err);
    }
  };

  // Function to scan a plate
  const scanPlate = async () => {
    if (!webcamRef.current || isProcessing) return;

    setIsProcessing(true);
    setError(null);

    try {
      // Capture image from webcam
      const imageSrc = webcamRef.current.getScreenshot();
      
      // Send to backend for processing
      const response = await fetch('http://localhost:5000/api/scan', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({ image: imageSrc }),
      });

      if (response.ok) {
        const data = await response.json();
        
        // Update plates list with new detections
        if (data.plates && data.plates.length > 0) {
          setScannedPlates(data.all_plates);
        }
      } else {
        const errorData = await response.json();
        setError(errorData.error || 'Failed to scan plate');
      }
    } catch (err) {
      setError('Error connecting to server');
      console.error(err);
    } finally {
      setIsProcessing(false);
    }
  };

  // Function to toggle auto-scan mode
  const toggleAutoScan = () => {
    if (autoScan) {
      // Turn off auto-scan
      if (scanInterval) {
        clearInterval(scanInterval);
        setScanInterval(null);
      }
      setAutoScan(false);
    } else {
      // Turn on auto-scan
      const interval = setInterval(scanPlate, 3000); // Scan every 3 seconds
      setScanInterval(interval);
      setAutoScan(true);
    }
  };

  // Function to delete a plate
  const deletePlate = async (plateNumber) => {
    try {
      const response = await fetch(`http://localhost:5000/api/plates/${plateNumber}`, {
        method: 'DELETE',
      });

      if (response.ok) {
        // Update local state
        setScannedPlates(prev => prev.filter(plate => plate.number !== plateNumber));
      } else {
        setError('Failed to delete plate');
      }
    } catch (err) {
      setError('Error connecting to server');
      console.error(err);
    }
  };

  return (
    <div className="min-h-screen bg-gray-100 py-8">
      <div className="max-w-4xl mx-auto px-4">
        <h1 className="text-4xl font-bold text-center text-gray-800 mb-8">
          Vehicle Number Plate Scanner
        </h1>
        
        {error && (
          <div className="bg-red-100 border border-red-400 text-red-700 px-4 py-3 rounded mb-4">
            {error}
          </div>
        )}
        
        <div className="bg-white rounded-lg shadow-lg p-6 mb-6">
          <div className="relative">
            <Webcam
              ref={webcamRef}
              screenshotFormat="image/jpeg"
              className="w-full max-w-2xl mx-auto rounded-lg shadow-md"
              videoConstraints={{
                width: 1280,
                height: 720,
                facingMode: "environment"
              }}
            />
            <div className="mt-4 flex flex-col items-center space-y-4">
              <div className="flex items-center space-x-4">
                <span className={`px-4 py-2 rounded-full text-sm font-semibold ${
                  isProcessing 
                    ? "bg-blue-100 text-blue-800" 
                    : "bg-green-100 text-green-800"
                }`}>
                  {isProcessing ? "Processing..." : "Ready"}
                </span>
                
                <span className={`px-4 py-2 rounded-full text-sm font-semibold ${
                  autoScan 
                    ? "bg-purple-100 text-purple-800" 
                    : "bg-gray-100 text-gray-800"
                }`}>
                  {autoScan ? "Auto-Scanning" : "Manual Mode"}
                </span>
              </div>
              
              <div className="flex items-center space-x-4">
                <button
                  onClick={scanPlate}
                  disabled={isProcessing}
                  className="px-4 py-2 bg-blue-500 text-white rounded-md text-sm font-semibold hover:bg-blue-600 disabled:opacity-50"
                >
                  Scan Plate
                </button>
                
                <button
                  onClick={toggleAutoScan}
                  className={`px-4 py-2 rounded-md text-sm font-semibold ${
                    autoScan 
                      ? "bg-red-500 text-white hover:bg-red-600" 
                      : "bg-green-500 text-white hover:bg-green-600"
                  }`}
                >
                  {autoScan ? "Stop Auto-Scan" : "Start Auto-Scan"}
                </button>
              </div>
            </div>
          </div>
        </div>

        <div className="bg-white rounded-lg shadow-lg p-6">
          <h2 className="text-2xl font-semibold text-gray-800 mb-4">
            Scanned Number Plates
          </h2>
          <div className="space-y-2 max-h-96 overflow-y-auto">
            {scannedPlates.length === 0 ? (
              <p className="text-gray-500 text-center py-4">No plates scanned yet</p>
            ) : (
              scannedPlates.map((plate, index) => (
                <div 
                  key={index}
                  className="flex items-center justify-between p-4 bg-gray-50 rounded-lg hover:bg-gray-100 transition-colors"
                >
                  <div>
                    <p className="text-lg font-medium text-gray-800">{plate.number}</p>
                    <p className="text-sm text-gray-500">{plate.timestamp}</p>
                    <p className="text-xs text-gray-400">Confidence: {(plate.confidence * 100).toFixed(1)}%</p>
                  </div>
                  <button
                    onClick={() => deletePlate(plate.number)}
                    className="p-2 text-red-600 hover:text-red-800 hover:bg-red-100 rounded-full transition-colors"
                  >
                    <svg 
                      xmlns="http://www.w3.org/2000/svg" 
                      className="h-5 w-5" 
                      viewBox="0 0 20 20" 
                      fill="currentColor"
                    >
                      <path 
                        fillRule="evenodd" 
                        d="M9 2a1 1 0 00-.894.553L7.382 4H4a1 1 0 000 2v10a2 2 0 002 2h8a2 2 0 002-2V6a1 1 0 100-2h-3.382l-.724-1.447A1 1 0 0011 2H9zM7 8a1 1 0 012 0v6a1 1 0 11-2 0V8zm5-1a1 1 0 00-1 1v6a1 1 0 102 0V8a1 1 0 00-1-1z" 
                        clipRule="evenodd" 
                      />
                    </svg>
                  </button>
                </div>
              ))
            )}
          </div>
        </div>
      </div>
    </div>
  );
}

export default App;

