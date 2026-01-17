import React, { useState } from 'react';

const ProfileForm = ({ onSubmit, isLoading }) => {
    const [formData, setFormData] = useState({
        age: '',
        weight: '',
        activity: 'moderate',
        diet: 'veg',
        goal: 'weight loss',
        allergies: ''
    });

    const [error, setError] = useState(null);

    const handleChange = (e) => {
        const { name, value } = e.target;
        setFormData(prev => ({ ...prev, [name]: value }));
        setError(null); // Clear error on edit
    };

    const handleSubmit = (e) => {
        e.preventDefault();

        // Validation (V4)
        const age = parseInt(formData.age);
        const weight = parseFloat(formData.weight);

        if (age < 10 || age > 80) {
            setError("Age must be between 10 and 80.");
            return;
        }
        if (weight <= 30) {
            setError("Weight must be greater than 30 kg.");
            return;
        }

        onSubmit(formData);
    };

    return (
        <div className="form-container">
            <h2>Your Profile</h2>
            {error && <div className="error-message" style={{ color: 'red', marginBottom: '10px' }}>{error}</div>}
            <form onSubmit={handleSubmit}>
                <div className="form-group">
                    <label>Age (10-80)</label>
                    <input
                        type="number"
                        name="age"
                        value={formData.age}
                        onChange={handleChange}
                        required
                        min="10"
                        max="80"
                    />
                </div>

                <div className="form-group">
                    <label>Weight (kg) (Greater than 30)</label>
                    <input
                        type="number"
                        name="weight"
                        value={formData.weight}
                        onChange={handleChange}
                        required
                        min="30"
                        max="200"
                    />
                </div>

                <div className="form-group">
                    <label>Activity Level</label>
                    <select name="activity" value={formData.activity} onChange={handleChange}>
                        <option value="low">Low (Sedentary)</option>
                        <option value="moderate">Moderate (Light Exercise)</option>
                        <option value="high">High (Active/Sports)</option>
                    </select>
                </div>

                <div className="form-group">
                    <label>Diet Preference</label>
                    <select name="diet" value={formData.diet} onChange={handleChange}>
                        <option value="veg">Vegetarian</option>
                        <option value="non-veg">Non-Vegetarian</option>
                        <option value="vegan">Vegan</option>
                    </select>
                </div>

                <div className="form-group">
                    <label>Goal</label>
                    <select name="goal" value={formData.goal} onChange={handleChange}>
                        <option value="weight loss">Weight Loss</option>
                        <option value="maintenance">Maintenance</option>
                        <option value="fitness">Muscle Gain / Fitness</option>
                    </select>
                </div>

                <div className="form-group">
                    <label>Allergies (comma separated, optional)</label>
                    <input
                        type="text"
                        name="allergies"
                        value={formData.allergies}
                        onChange={handleChange}
                        placeholder="e.g., nuts, dairy"
                    />
                </div>

                <button type="submit" disabled={isLoading} className="submit-btn">
                    {isLoading ? 'Generating Plan...' : 'Get Recommendations'}
                </button>
            </form>
        </div>
    );
};

export default ProfileForm;
