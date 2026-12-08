import React, { useState, useEffect } from 'react';
import { useAuth } from '../context/AuthContext.jsx';

const styles = {
  container: { maxWidth: '500px', margin: '2rem auto', padding: '2rem', border: '1px solid #e5e7eb', borderRadius: '8px' },
  title: { marginBottom: '1.5rem', color: '#1a1a2e' },
  label: { display: 'block', marginBottom: '0.3rem', fontWeight: '500', color: '#374151' },
  input: { width: '100%', padding: '0.6rem', border: '1px solid #ccc', borderRadius: '4px', boxSizing: 'border-box', fontSize: '1rem', marginBottom: '1rem' },
  select: { width: '100%', padding: '0.6rem', border: '1px solid #ccc', borderRadius: '4px', boxSizing: 'border-box', fontSize: '1rem', marginBottom: '1rem' },
  chargeBox: { background: '#f0fdf4', border: '1px solid #bbf7d0', padding: '0.75rem', borderRadius: '6px', marginBottom: '1rem', color: '#065f46', fontWeight: '600' },
  btn: { width: '100%', padding: '0.75rem', background: '#e94560', color: '#fff', border: 'none', borderRadius: '4px', cursor: 'pointer', fontSize: '1rem' },
  success: { background: '#d1fae5', border: '1px solid #6ee7b7', padding: '1rem', borderRadius: '6px', color: '#065f46', marginTop: '1rem' },
  error: { color: 'red', marginBottom: '0.5rem' }
};

function calcCharge(weight, serviceType) {
  const w = parseFloat(weight);
  if (!w || w < 0.1 || w > 30) return null;
  const base = 50 + 20 * w;
  return Math.round(serviceType === 'express' ? base * 1.5 : base);
}

export default function BookParcel() {
  const { token } = useAuth();
  const [hubs, setHubs] = useState([]);
  const [form, setForm] = useState({ originHubId: '', destinationCity: '', weightKg: '', serviceType: 'standard' });
  const [error, setError] = useState('');
  const [success, setSuccess] = useState(null);

  useEffect(() => {
    fetch('/api/v1/hubs')
      .then((r) => r.json())
      .then((d) => setHubs(d.data || []))
      .catch(() => setError('Could not load hubs'));
  }, []);

  const charge = calcCharge(form.weightKg, form.serviceType);

  function handleChange(e) {
    setForm({ ...form, [e.target.name]: e.target.value });
    setError('');
    setSuccess(null);
  }

  async function handleSubmit(e) {
    e.preventDefault();
    setError('');
    setSuccess(null);

    if (!charge) {
      setError('Enter a valid weight between 0.1 and 30 kg');
      return;
    }

    try {
      const res = await fetch('/api/v1/parcels', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json', Authorization: `Bearer ${token}` },
        body: JSON.stringify({ ...form, weightKg: parseFloat(form.weightKg) })
      });
      const data = await res.json();
      if (!res.ok) {
        setError(data.message || 'Booking failed');
        return;
      }
      setSuccess(data.data);
      setForm({ originHubId: '', destinationCity: '', weightKg: '', serviceType: 'standard' });
    } catch {
      setError('Network error');
    }
  }

  return (
    <div style={styles.container}>
      <h2 style={styles.title}>Book a Parcel</h2>
      {error && <p style={styles.error}>{error}</p>}
      <form onSubmit={handleSubmit}>
        <label style={styles.label}>Origin Hub</label>
        <select style={styles.select} name="originHubId" value={form.originHubId} onChange={handleChange} required>
          <option value="">-- Select Hub --</option>
          {hubs.filter((h) => h.isOperational).map((h) => (
            <option key={h._id} value={h._id}>{h.name} — {h.city}</option>
          ))}
        </select>

        <label style={styles.label}>Destination City</label>
        <input style={styles.input} name="destinationCity" placeholder="e.g. Mumbai" value={form.destinationCity} onChange={handleChange} required />

        <label style={styles.label}>Weight (kg)</label>
        <input style={styles.input} name="weightKg" type="number" step="0.1" min="0.1" max="30" placeholder="0.1 – 30" value={form.weightKg} onChange={handleChange} required />

        <label style={styles.label}>Service Type</label>
        <select style={styles.select} name="serviceType" value={form.serviceType} onChange={handleChange}>
          <option value="standard">Standard</option>
          <option value="express">Express</option>
        </select>

        {charge !== null && (
          <div style={styles.chargeBox}>
            Estimated Charge: ₹{charge}
            {form.serviceType === 'express' && ' (Express ×1.5)'}
          </div>
        )}

        <button style={styles.btn} type="submit">Book Parcel</button>
      </form>

      {success && (
        <div style={styles.success}>
          <strong>Booking Confirmed!</strong><br />
          Tracking ID: <code>{success.trackingId}</code><br />
          Charge: ₹{success.charge} | Status: {success.status}
        </div>
      )}
    </div>
  );
}
