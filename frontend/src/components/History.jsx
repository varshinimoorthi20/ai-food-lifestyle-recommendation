import React, { useState, useEffect } from 'react';
import axios from 'axios';

const History = ({ auth }) => {
    const [history, setHistory] = useState([]);
    const [loading, setLoading] = useState(true);

    useEffect(() => {
        const fetchHistory = async () => {
            try {
                const res = await axios.get('http://localhost:8000/history', {
                    headers: { Authorization: auth.token }
                });
                setHistory(res.data);
            } catch (err) {
                console.error("Failed to load history", err);
            } finally {
                setLoading(false);
            }
        };
        fetchHistory();
    }, [auth]);

    if (loading) return <div>Loading history...</div>;

    return (
        <div className="history-container" style={{ maxWidth: '800px', margin: '0 auto' }}>
            <h2>📜 Your Plan History</h2>
            {history.length === 0 ? (
                <p>No history found. Generate a plan first!</p>
            ) : (
                <div className="history-list">
                    {history.map((entry, index) => (
                        <div key={index} className="history-card" style={{
                            background: 'white', padding: '15px', marginBottom: '15px',
                            borderRadius: '8px', boxShadow: '0 2px 4px rgba(0,0,0,0.1)'
                        }}>
                            <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: '10px' }}>
                                <strong>📅 {entry.date}</strong>
                                <span style={{ color: '#666' }}>{entry.goal}</span>
                            </div>
                            <div style={{ fontSize: '0.9rem' }}>
                                <p><strong>🍳 Breakfast:</strong> {entry.plan.breakfast.item}</p>
                                <p><strong>🥗 Lunch:</strong> {entry.plan.lunch.item}</p>
                                <p><strong>🍲 Dinner:</strong> {entry.plan.dinner.item}</p>
                            </div>
                        </div>
                    ))}
                </div>
            )}
        </div>
    );
};

export default History;
