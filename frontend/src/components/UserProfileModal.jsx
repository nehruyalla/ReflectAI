import React, { useState, useEffect } from 'react';
import { User, X } from 'lucide-react';

/**
 * Modal component for editing user profile information.
 * 
 * Allows users to update:
 * - Name
 * - Gender, Age
 * - Relationship Status
 * - Personal bio ("About")
 * 
 * @param {Object} props
 * @param {boolean} props.isOpen - Whether the modal is visible.
 * @param {Function} props.onClose - Callback to close the modal.
 * @param {Object} props.initialData - Current profile data to populate.
 * @param {Function} props.onSave - Callback when form is submitted.
 */
export default function UserProfileModal({ isOpen, onClose, initialData, onSave }) {
    if (!isOpen) return null;

    const [formData, setFormData] = useState({
        name: '',
        gender: '',
        age: '',
        relationship_status: '',
        about: ''
    });

    useEffect(() => {
        if (initialData) {
            setFormData({
                name: initialData.name || '',
                gender: initialData.gender || '',
                age: initialData.age || '',
                relationship_status: initialData.relationship_status || '',
                about: initialData.about || ''
            });
        }
    }, [initialData]);

    const handleSubmit = (e) => {
        e.preventDefault();
        onSave(formData);
    };

    return (
        <div className="modal-overlay">
            <div className="profile-modal">
                {onClose && (
                    <button className="profile-close-btn" onClick={onClose} title="Close">
                        <X size={24} />
                    </button>
                )}
                <div className="modal-header">
                    <h2><User size={24} /> Profile</h2>
                </div>
                
                <p className="modal-subtitle">Tell us about yourself to personalize your journey.</p>

                <form onSubmit={handleSubmit} className="profile-form">
                    <div className="form-group">
                        <label>Name *</label>
                        <input 
                            type="text" 
                            required 
                            value={formData.name}
                            onChange={e => setFormData({...formData, name: e.target.value})}
                            placeholder="Your Name"
                        />
                    </div>

                    <div className="form-row">
                        <div className="form-group">
                            <label>Gender</label>
                            <select 
                                value={formData.gender}
                                onChange={e => setFormData({...formData, gender: e.target.value})}
                            >
                                <option value="">Select...</option>
                                <option value="Male">Male</option>
                                <option value="Female">Female</option>
                                <option value="Non-binary">Non-binary</option>
                                <option value="Prefer not to say">Prefer not to say</option>
                            </select>
                        </div>

                        <div className="form-group">
                            <label>Age</label>
                            <input 
                                type="number" 
                                value={formData.age}
                                onChange={e => setFormData({...formData, age: e.target.value})}
                                placeholder="Age"
                            />
                        </div>
                    </div>

                    <div className="form-group">
                        <label>Relationship Status (Optional)</label>
                        <select 
                            value={formData.relationship_status}
                            onChange={e => setFormData({...formData, relationship_status: e.target.value})}
                        >
                            <option value="">Select...</option>
                            <option value="Single">Single</option>
                            <option value="In a relationship">In a relationship</option>
                            <option value="Married">Married</option>
                            <option value="Divorced">Divorced</option>
                            <option value="Widowed">Widowed</option>
                            <option value="Complicated">It's complicated</option>
                        </select>
                    </div>

                    <div className="form-group">
                        <label>About You (Optional)</label>
                        <textarea 
                            rows="3"
                            value={formData.about}
                            onChange={e => setFormData({...formData, about: e.target.value})}
                            placeholder="Briefly describe your goals or what brings you here..."
                        />
                    </div>

                    <div className="modal-actions">
                        <button type="submit" className="save-btn">Save Profile</button>
                    </div>
                </form>
            </div>
        </div>
    );
}
