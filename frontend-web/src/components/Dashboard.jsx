import React from 'react';
import { Bar, Line } from 'react-chartjs-2';
import { Chart as ChartJS, CategoryScale, LinearScale, PointElement, LineElement, BarElement, Title, Tooltip, Legend, ArcElement, Filler } from 'chart.js';
import { FaServer, FaTachometerAlt, FaThermometerHalf } from 'react-icons/fa';

ChartJS.register(CategoryScale, LinearScale, PointElement, LineElement, BarElement, Title, Tooltip, Legend, ArcElement, Filler);

const Dashboard = ({ data, summary }) => {

    // Chart 1: Distribution
    const barData = {
        labels: Object.keys(summary.type_distribution || {}),
        datasets: [{
            label: 'Count',
            data: Object.values(summary.type_distribution || {}),
            backgroundColor: ['#3b82f6', '#10b981', '#f59e0b', '#ef4444', '#8b5cf6'],
            borderRadius: 6,
        }]
    };

    // Chart 2: Flowrate & Pressure Trends (Mocking a line chart behavior with data)
    // In a real app we would map 'uploaded_at' or index. using index here.
    const indices = data ? data.map((_, i) => i + 1).slice(0, 20) : [];
    const flowData = data ? data.map(d => d.flowrate).slice(0, 20) : [];
    const pressData = data ? data.map(d => d.pressure).slice(0, 20) : [];

    const lineData = {
        labels: indices,
        datasets: [
            {
                label: 'Flowrate',
                data: flowData,
                borderColor: '#3b82f6',
                backgroundColor: 'rgba(59, 130, 246, 0.1)',
                tension: 0.4,
                fill: true,
            },
            {
                label: 'Pressure',
                data: pressData,
                borderColor: '#f59e0b',
                backgroundColor: 'rgba(245, 158, 11, 0.1)',
                tension: 0.4,
                fill: true,
            }
        ]
    };

    return (
        <div className="dashboard-grid">
            <h2 style={{ marginBottom: '1.5rem', color: '#1e293b' }}>Dashboard</h2>

            {/* Stats Row */}
            <div className="stats-row">
                <div className="stat-card-widget stat-blue">
                    <div className="stat-icon"><FaServer /></div>
                    <div className="stat-label">Total Equipment</div>
                    <div className="stat-val">{summary.total_count} Units</div>
                </div>
                <div className="stat-card-widget stat-green">
                    <div className="stat-icon"><FaTachometerAlt /></div>
                    <div className="stat-label">Avg Pressure</div>
                    <div className="stat-val">{(summary.avg_pressure || 0).toFixed(1)} Bar</div>
                </div>
                <div className="stat-card-widget stat-yellow">
                    <div className="stat-icon"><FaThermometerHalf /></div>
                    <div className="stat-label">Avg Temperature</div>
                    <div className="stat-val">{(summary.avg_temperature || 0).toFixed(1)} °C</div>
                </div>
            </div>

            {/* Charts Row */}
            <div className="charts-row">
                <div className="white-card">
                    <h3 className="card-title">Equipment Type Distribution</h3>
                    <div style={{ height: '300px' }}>
                        <Bar
                            data={barData}
                            options={{
                                responsive: true,
                                preserveAspectRatio: false,
                                plugins: { legend: { display: false } },
                                scales: { y: { grid: { borderDash: [4, 4] } }, x: { grid: { display: false } } }
                            }}
                        />
                    </div>
                </div>
                <div className="white-card">
                    <h3 className="card-title">Flowrate & Pressure Trends</h3>
                    <div style={{ height: '300px' }}>
                        <Line
                            data={lineData}
                            options={{
                                responsive: true,
                                preserveAspectRatio: false,
                                plugins: { legend: { position: 'bottom' } },
                                scales: { y: { grid: { borderDash: [4, 4] } }, x: { grid: { display: false } } }
                            }}
                        />
                    </div>
                </div>
            </div>

            {/* Table Row */}
            <div className="white-card">
                <h3 className="card-title">Recent Equipment Data</h3>
                <div className="table-responsive">
                    <table>
                        <thead>
                            <tr>
                                <th>Equipment Name</th>
                                <th>Type</th>
                                <th>Flowrate (L/min)</th>
                                <th>Pressure (PSI)</th>
                                <th>Temperature (°C)</th>
                                <th>Status</th>
                            </tr>
                        </thead>
                        <tbody>
                            {data && data.slice(0, 5).map((item, index) => (
                                <tr key={index}>
                                    <td>{item.equipment_name}</td>
                                    <td>{item.equipment_type}</td>
                                    <td>{item.flowrate}</td>
                                    <td>{item.pressure}</td>
                                    <td>{item.temperature}</td>
                                    <td>
                                        <span className={item.temperature > 200 ? "status-offline" : "status-running"}>
                                            ● {item.temperature > 200 ? "Warning" : "Running"}
                                        </span>
                                    </td>
                                </tr>
                            ))}
                            {(!data || data.length === 0) && (
                                <tr><td colSpan="6" style={{ textAlign: 'center' }}>No data available</td></tr>
                            )}
                        </tbody>
                    </table>
                </div>
            </div>
        </div>
    );
};

export default Dashboard;
