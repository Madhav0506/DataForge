import React, { useState } from "react";
import "./App.css";
import { motion, AnimatePresence } from "framer-motion";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "./components/ui/card";
import { Button } from "./components/ui/button";
import { Progress } from "./components/ui/progress";
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from "./components/ui/table";
import { Badge } from "./components/ui/badge";
import { Upload, FileText, Download, CheckCircle, X, Loader2 } from "lucide-react";
import axios from "axios";
import { toast } from "sonner";
import { Toaster } from "./components/ui/sonner";

const BACKEND_URL = process.env.REACT_APP_BACKEND_URL;
const API = `${BACKEND_URL}/api`;

const StepIndicator = ({ currentStep, totalSteps }) => {
  return (
    <div className="flex items-center justify-center space-x-4 mb-8">
      {[1, 2, 3].map((step) => (
        <div key={step} className="flex items-center">
          <div className={`w-10 h-10 rounded-full flex items-center justify-center font-semibold transition-all duration-300 ${
            step === currentStep 
              ? 'bg-emerald-500 text-white shadow-lg scale-110' 
              : step < currentStep 
                ? 'bg-emerald-500 text-white' 
                : 'bg-gray-200 text-gray-500'
          }`}>
            {step < currentStep ? <CheckCircle className="w-5 h-5" /> : step}
          </div>
          {step < totalSteps && (
            <div className={`w-16 h-0.5 mx-4 transition-all duration-300 ${
              step < currentStep ? 'bg-emerald-500' : 'bg-gray-200'
            }`} />
          )}
        </div>
      ))}
    </div>
  );
};

const FileUploadStep = ({ onFileSelect, selectedFile, onSubmit, isUploading }) => {
  const [dragActive, setDragActive] = useState(false);

  const handleDrop = (e) => {
    e.preventDefault();
    setDragActive(false);
    const files = e.dataTransfer.files;
    if (files && files[0]) {
      handleFileSelect(files[0]);
    }
  };

  const handleFileSelect = (file) => {
    const validTypes = ['text/csv', 'application/vnd.ms-excel', 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet', 'application/json'];
    if (validTypes.includes(file.type) || file.name.endsWith('.csv') || file.name.endsWith('.xlsx') || file.name.endsWith('.xls') || file.name.endsWith('.json')) {
      onFileSelect(file);
      toast.success(`File "${file.name}" selected successfully!`, {
        icon: <FileText className="w-4 h-4" />
      });
    } else {
      toast.error("Please select a CSV, Excel, or JSON file.", {
        icon: <X className="w-4 h-4" />
      });
    }
  };

  const handleDrag = (e) => {
    e.preventDefault();
    e.stopPropagation();
  };

  const handleDragIn = (e) => {
    e.preventDefault();
    e.stopPropagation();
    setDragActive(true);
  };

  const handleDragOut = (e) => {
    e.preventDefault();
    e.stopPropagation();
    setDragActive(false);
  };

  return (
    <motion.div
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      exit={{ opacity: 0, y: -20 }}
      transition={{ duration: 0.5 }}
    >
      <Card className="w-full max-w-2xl mx-auto shadow-lg">
        <CardHeader className="text-center">
          <CardTitle className="text-3xl font-bold text-gray-800 mb-2">Import Your Data</CardTitle>
          <CardDescription className="text-lg text-gray-600">
            Upload your CSV, Excel, or JSON file to get started with data cleaning
          </CardDescription>
        </CardHeader>
        <CardContent className="p-8">
          <div
            className={`border-2 border-dashed rounded-xl p-12 text-center transition-all duration-300 cursor-pointer ${
              dragActive 
                ? 'border-emerald-500 bg-emerald-50 scale-105' 
                : selectedFile 
                  ? 'border-emerald-400 bg-green-50' 
                  : 'border-gray-300 hover:border-emerald-400 hover:bg-gray-50'
            }`}
            onDragEnter={handleDragIn}
            onDragLeave={handleDragOut}
            onDragOver={handleDrag}
            onDrop={handleDrop}
            onClick={() => document.getElementById('file-upload').click()}
          >
            <Upload className={`w-16 h-16 mx-auto mb-4 transition-colors duration-300 ${
              selectedFile ? 'text-emerald-500' : 'text-gray-400'
            }`} />
            {selectedFile ? (
              <div>
                <p className="text-xl font-semibold text-emerald-700 mb-2">File Selected!</p>
                <p className="text-lg text-gray-600 mb-1">{selectedFile.name}</p>
                <p className="text-sm text-gray-500">
                  {(selectedFile.size / 1024 / 1024).toFixed(2)} MB
                </p>
              </div>
            ) : (
              <div>
                <p className="text-xl font-semibold text-gray-700 mb-2">
                  Drag and drop your file here
                </p>
                <p className="text-gray-500 mb-4">or click to browse</p>
                <Badge variant="outline" className="text-sm">
                  Supports CSV, Excel & JSON files
                </Badge>
              </div>
            )}
            <input
              id="file-upload"
              type="file"
              className="hidden"
              accept=".csv,.xlsx,.xls,.json"
              onChange={(e) => e.target.files[0] && handleFileSelect(e.target.files[0])}
            />
          </div>
          
          {selectedFile && (
            <motion.div
              initial={{ opacity: 0, scale: 0.9 }}
              animate={{ opacity: 1, scale: 1 }}
              transition={{ delay: 0.2 }}
              className="mt-8 text-center"
            >
              <Button 
                onClick={onSubmit}
                disabled={isUploading}
                className="px-8 py-3 text-lg bg-emerald-600 hover:bg-emerald-700 text-white rounded-lg shadow-lg hover:shadow-xl transition-all duration-300"
              >
                {isUploading ? (
                  <>
                    <Loader2 className="w-5 h-5 mr-2 animate-spin" />
                    Processing...
                  </>
                ) : (
                  <>
                    <FileText className="w-5 h-5 mr-2" />
                    Start Data Cleaning
                  </>
                )}
              </Button>
            </motion.div>
          )}
        </CardContent>
      </Card>
    </motion.div>
  );
};

const ProcessingStep = ({ progress }) => {
  return (
    <motion.div
      initial={{ opacity: 0, scale: 0.9 }}
      animate={{ opacity: 1, scale: 1 }}
      exit={{ opacity: 0, scale: 0.9 }}
      transition={{ duration: 0.5 }}
    >
      <Card className="w-full max-w-2xl mx-auto shadow-lg">
        <CardContent className="p-12 text-center">
          <motion.div
            animate={{ rotate: 360 }}
            transition={{ duration: 2, repeat: Infinity, ease: "linear" }}
            className="w-20 h-20 mx-auto mb-8"
          >
            <div className="w-20 h-20 border-4 border-emerald-200 border-t-emerald-600 rounded-full"></div>
          </motion.div>
          
          <h2 className="text-3xl font-bold text-gray-800 mb-4">Processing Your Data</h2>
          <p className="text-lg text-gray-600 mb-8">
            We're cleaning your data by removing duplicates, handling missing values, and standardizing formats...
          </p>
          
          <div className="space-y-4">
            <Progress value={progress} className="w-full h-3" />
            <p className="text-sm text-gray-500">{progress}% Complete</p>
          </div>
          
          <div className="mt-8 space-y-2 text-left bg-gray-50 p-4 rounded-lg">
            <div className="flex items-center text-sm">
              <div className="w-2 h-2 bg-emerald-500 rounded-full mr-3"></div>
              <span className={progress >= 25 ? "text-emerald-600 font-medium" : "text-gray-500"}>
                Analyzing data structure...
              </span>
              {progress >= 25 && <CheckCircle className="w-4 h-4 ml-auto text-emerald-500" />}
            </div>
            <div className="flex items-center text-sm">
              <div className="w-2 h-2 bg-emerald-500 rounded-full mr-3"></div>
              <span className={progress >= 50 ? "text-emerald-600 font-medium" : "text-gray-500"}>
                Removing duplicates...
              </span>
              {progress >= 50 && <CheckCircle className="w-4 h-4 ml-auto text-emerald-500" />}
            </div>
            <div className="flex items-center text-sm">
              <div className="w-2 h-2 bg-emerald-500 rounded-full mr-3"></div>
              <span className={progress >= 75 ? "text-emerald-600 font-medium" : "text-gray-500"}>
                Handling missing values...
              </span>
              {progress >= 75 && <CheckCircle className="w-4 h-4 ml-auto text-emerald-500" />}
            </div>
            <div className="flex items-center text-sm">
              <div className="w-2 h-2 bg-emerald-500 rounded-full mr-3"></div>
              <span className={progress >= 100 ? "text-emerald-600 font-medium" : "text-gray-500"}>
                Finalizing clean dataset...
              </span>
              {progress >= 100 && <CheckCircle className="w-4 h-4 ml-auto text-emerald-500" />}
            </div>
          </div>
        </CardContent>
      </Card>
    </motion.div>
  );
};

const ResultsStep = ({ results, onReset, processedData }) => {
  const downloadFile = async (format) => {
    try {
      const response = await axios.get(`${API}/download/${results.job_id}?format=${format}`, {
        responseType: 'blob'
      });
      
      const url = window.URL.createObjectURL(new Blob([response.data]));
      const link = document.createElement('a');
      link.href = url;
      link.setAttribute('download', `cleaned_data.${format}`);
      document.body.appendChild(link);
      link.click();
      link.remove();
      window.URL.revokeObjectURL(url);
      
      toast.success(`Downloaded cleaned data as ${format.toUpperCase()}!`, {
        icon: <Download className="w-4 h-4" />
      });
    } catch (error) {
      console.error('Download error:', error);
      
      let errorMessage = `Failed to download ${format.toUpperCase()} file`;
      
      if (error.response) {
        if (error.response.status === 404) {
          errorMessage = "File not found. Please process your data again.";
        } else if (error.response.status >= 500) {
          errorMessage = "Server error during download. Please try again.";
        }
      } else if (error.request) {
        errorMessage = "Network error during download. Please check your connection.";
      }
      
      toast.error(errorMessage, {
        icon: <X className="w-4 h-4" />
      });
    }
  };

  return (
    <motion.div
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      exit={{ opacity: 0, y: -20 }}
      transition={{ duration: 0.5 }}
      className="w-full max-w-6xl mx-auto"
    >
      <Card className="shadow-lg">
        <CardHeader className="text-center">
          <CardTitle className="text-3xl font-bold text-gray-800 mb-2">
            <CheckCircle className="w-8 h-8 text-emerald-500 inline mr-3" />
            Data Cleaning Complete!
          </CardTitle>
          <CardDescription className="text-lg text-gray-600">
            Your data has been successfully cleaned and is ready for download
          </CardDescription>
        </CardHeader>
        <CardContent className="p-8">
          {/* Statistics Summary */}
          <div className="grid grid-cols-1 md:grid-cols-4 gap-4 mb-8">
            <div className="bg-blue-50 p-4 rounded-lg text-center">
              <div className="text-2xl font-bold text-blue-600">{results.original_rows}</div>
              <div className="text-sm text-blue-500">Original Rows</div>
            </div>
            <div className="bg-emerald-50 p-4 rounded-lg text-center">
              <div className="text-2xl font-bold text-emerald-600">{results.cleaned_rows}</div>
              <div className="text-sm text-emerald-500">Cleaned Rows</div>
            </div>
            <div className="bg-orange-50 p-4 rounded-lg text-center">
              <div className="text-2xl font-bold text-orange-600">{results.duplicates_removed}</div>
              <div className="text-sm text-orange-500">Duplicates Removed</div>
            </div>
            <div className="bg-purple-50 p-4 rounded-lg text-center">
              <div className="text-2xl font-bold text-purple-600">{results.missing_handled}</div>
              <div className="text-sm text-purple-500">Missing Values Fixed</div>
            </div>
          </div>

          {/* Data Preview */}
          <div className="mb-8">
            <h3 className="text-xl font-semibold text-gray-800 mb-4">Data Preview (First 10 Rows)</h3>
            <div className="border rounded-lg overflow-hidden">
              <div className="overflow-x-auto max-h-96">
                <Table>
                  <TableHeader>
                    <TableRow className="bg-gray-50">
                      {processedData && processedData.length > 0 && Object.keys(processedData[0]).map((header, index) => (
                        <TableHead key={index} className="font-semibold text-gray-700 whitespace-nowrap">
                          {header}
                        </TableHead>
                      ))}
                    </TableRow>
                  </TableHeader>
                  <TableBody>
                    {processedData && processedData.slice(0, 10).map((row, index) => (
                      <TableRow key={index} className="hover:bg-gray-50">
                        {Object.values(row).map((cell, cellIndex) => (
                          <TableCell key={cellIndex} className="text-sm whitespace-nowrap">
                            {cell !== null && cell !== undefined ? String(cell) : '-'}
                          </TableCell>
                        ))}
                      </TableRow>
                    ))}
                  </TableBody>
                </Table>
              </div>
            </div>
          </div>

          {/* Download Buttons */}
          <div className="flex flex-col sm:flex-row gap-4 justify-center items-center">
            <Button 
              onClick={() => downloadFile('csv')}
              className="px-8 py-3 bg-emerald-600 hover:bg-emerald-700 text-white rounded-lg shadow-lg hover:shadow-xl transition-all duration-300"
            >
              <Download className="w-5 h-5 mr-2" />
              Download CSV
            </Button>
            <Button 
              onClick={() => downloadFile('xlsx')}
              variant="outline"
              className="px-8 py-3 border-emerald-600 text-emerald-600 hover:bg-emerald-50 rounded-lg shadow-lg hover:shadow-xl transition-all duration-300"
            >
              <Download className="w-5 h-5 mr-2" />
              Download Excel
            </Button>
            <Button 
              onClick={onReset}
              variant="outline"
              className="px-8 py-3 border-gray-300 text-gray-600 hover:bg-gray-50 rounded-lg transition-all duration-300"
            >
              <Upload className="w-5 h-5 mr-2" />
              Process Another File
            </Button>
          </div>
        </CardContent>
      </Card>
    </motion.div>
  );
};

function App() {
  const [currentStep, setCurrentStep] = useState(1);
  const [selectedFile, setSelectedFile] = useState(null);
  const [isUploading, setIsUploading] = useState(false);
  const [progress, setProgress] = useState(0);
  const [results, setResults] = useState(null);
  const [processedData, setProcessedData] = useState(null);

  const handleFileSelect = (file) => {
    setSelectedFile(file);
  };

  const handleSubmit = async () => {
    if (!selectedFile) return;
    
    setIsUploading(true);
    setCurrentStep(2);
    setProgress(0);

    // Simulate progress
    const progressInterval = setInterval(() => {
      setProgress(prev => {
        if (prev >= 90) {
          clearInterval(progressInterval);
          return prev;
        }
        return prev + Math.random() * 15;
      });
    }, 200);

    try {
      const formData = new FormData();
      formData.append('file', selectedFile);

      const response = await axios.post(`${API}/upload`, formData, {
        headers: {
          'Content-Type': 'multipart/form-data',
        },
      });

      clearInterval(progressInterval);
      setProgress(100);

      // Wait a moment for visual effect
      setTimeout(() => {
        setResults(response.data.results);
        setProcessedData(response.data.preview_data);
        setCurrentStep(3);
        setIsUploading(false);
      }, 1000);

    } catch (error) {
      clearInterval(progressInterval);
      console.error('Upload error:', error);
      
      let errorMessage = "Failed to process the file. Please try again.";
      
      if (error.response) {
        // Server responded with error status
        if (error.response.status === 400) {
          errorMessage = error.response.data.detail || "Invalid file format or content.";
        } else if (error.response.status === 413) {
          errorMessage = "File is too large. Please choose a smaller file.";
        } else if (error.response.status >= 500) {
          errorMessage = "Server error. Please try again later.";
        }
      } else if (error.request) {
        // Network error
        errorMessage = "Network error. Please check your connection.";
      }
      
      toast.error(errorMessage, {
        icon: <X className="w-4 h-4" />
      });
      
      setCurrentStep(1);
      setIsUploading(false);
    }
  };

  const handleReset = () => {
    setCurrentStep(1);
    setSelectedFile(null);
    setResults(null);
    setProcessedData(null);
    setProgress(0);
    setIsUploading(false);
  };

  return (
    <div className="min-h-screen bg-gradient-to-br from-slate-50 to-blue-50 py-8 px-4">
      <div className="container mx-auto">
        <motion.div
          initial={{ opacity: 0, y: -20 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.6 }}
          className="text-center mb-12"
        >
          <h1 className="text-5xl font-bold text-gray-800 mb-4">
            Data Cleaning Tool
          </h1>
          <p className="text-xl text-gray-600 max-w-2xl mx-auto">
            Upload your messy data and get a clean, standardized dataset ready for analysis
          </p>
        </motion.div>

        <StepIndicator currentStep={currentStep} totalSteps={3} />

        <AnimatePresence mode="wait">
          {currentStep === 1 && (
            <FileUploadStep 
              key="upload"
              onFileSelect={handleFileSelect}
              selectedFile={selectedFile}
              onSubmit={handleSubmit}
              isUploading={isUploading}
            />
          )}
          
          {currentStep === 2 && (
            <ProcessingStep 
              key="processing"
              progress={progress}
            />
          )}
          
          {currentStep === 3 && results && (
            <ResultsStep 
              key="results"
              results={results}
              processedData={processedData}
              onReset={handleReset}
            />
          )}
        </AnimatePresence>
      </div>
      <Toaster />
    </div>
  );
}

export default App;