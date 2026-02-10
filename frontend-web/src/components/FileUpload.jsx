import React, { useState } from 'react';
import api from '../api';

const FileUpload = ({ onUploadSuccess }) => {
    const [file, setFile] = useState(null);
    const [loading, setLoading] = useState(false);
    const [error, setError] = useState('');

    const handleFileChange = (e) => {
        setFile(e.target.files[0]);
        setError('');
    };

    const handleUpload = async () => {
        if (!file) {
            setError("Please select a file first.");
            return;
        }

        const formData = new FormData();
        formData.append('file', file);

        setLoading(true);
        try {
            const response = await api.post('upload/', formData, {
                headers: { 'Content-Type': 'multipart/form-data' }
            });
            onUploadSuccess(response.data);
            setFile(null);
        } catch (err) {
            console.error(err);
            setError("Upload failed. Please try again.");
        } finally {
            setLoading(false);
        }
    };

    return (
        <div className="card upload-card">
            <h2>Upload Equipment Data</h2>
            <div className="upload-area">
                <input type="file" onChange={handleFileChange} accept=".csv" id="fileInput" />
                <label htmlFor="fileInput" className="file-label">
                    {file ? file.name : "Choose CSV File"}
                </label>
            </div>
            {error && <p className="error-text">{error}</p>}
            <button className="btn primary-btn" onClick={handleUpload} disabled={loading}>
                {loading ? "Uploading..." : "Analyze Data"}
            </button>
        </div>
    );
};

export default FileUpload;
