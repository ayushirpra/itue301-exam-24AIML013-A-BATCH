import React, { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { useAuth } from '../context/AuthContext.jsx';
import ParcelCard from '../components/ParcelCard.jsx';

const STATUS_OPTIONS = ['all', 'booked', 'picked_up', 'in_transit', 'out_for_delivery', 'delivered', 'cancelled'];

const styles = {
  container: { maxWidth: '700px', margin: '2rem auto', padding: '1rem' },
  title: { color: '#1a1a2e', marginBottom: '1rem' },
  filterRow: { display: 'flex', gap: '0.5rem', flexWrap: 'wrap', marginBottom: '1.5rem' },
  filterBtn: (active) => ({
    padding: '0.3rem 0.8rem', borderRadius: '20px', border: '1px solid #ccc',
    cursor: 'pointer', background: active ? '#e94560' : '#f9fafb', color: active ? '#fff' : '#374151',
    fontWeight: active ? '600' : '400', fontSize: '0.85rem'
  })
};

export default function MyParcels() {
  const { token, logout } = useAuth();
  const navigate = useNavigate();
  const [parcels, setParcels] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const [filter, setFilter] = useState('all');

  useEffect(() => {
    async function fetchParcels() {
      try {
        const res = await fetch('/api/v1/parcels/my', {
          headers: { Authorization: `Bearer ${token}` }
        });
        if (res.status === 401) {
          logout();
          navigate('/login');
          return;
        }
        const data = await res.json();
        if (!res.ok) {
          setError(data.message || 'Failed to fetch parcels');
          return;
        }
        setParcels(data.data || []);
      } catch {
        setError('Network error');
      } finally {
        setLoading(false);
      }
    }
    fetchParcels();
  }, [token, logout, navigate]);

  async function handleCancel(trackingId) {
    const parcel = parcels.find((p) => p.trackingId === trackingId);
    if (!parcel) return;
    if (!window.confirm(`Cancel parcel ${trackingId}?`)) return;

    try {
      const res = await fetch(`/api/v1/parcels/${parcel._id}/cancel`, {
        method: 'PATCH',
        headers: { Authorization: `Bearer ${token}` }
      });
      const data = await res.json();
      if (!res.ok) {
        alert(data.message || 'Cancel failed');
        return;
      }
      // Update UI without refetch
      setParcels((prev) => prev.map((p) => p._id === parcel._id ? { ...p, status: 'cancelled' } : p));
    } catch {
      alert('Network error');
    }
  }

  const filtered = filter === 'all' ? parcels : parcels.filter((p) => p.status === filter);

  if (loading) return <div style={{ padding: '2rem' }}>Loading your parcels...</div>;
  if (error) return <div style={{ padding: '2rem', color: 'red' }}>{error}</div>;

  return (
    <div style={styles.container}>
      <h2 style={styles.title}>My Parcels ({parcels.length})</h2>
      <div style={styles.filterRow}>
        {STATUS_OPTIONS.map((s) => (
          <button key={s} style={styles.filterBtn(filter === s)} onClick={() => setFilter(s)}>
            {s.replace(/_/g, ' ')}
          </button>
        ))}
      </div>
      {filtered.length === 0 ? (
        <p style={{ color: '#6b7280' }}>No parcels found{filter !== 'all' ? ` with status "${filter}"` : ''}.</p>
      ) : (
        filtered.map((p) => (
          <ParcelCard
            key={p._id}
            trackingId={p.trackingId}
            destinationCity={p.destinationCity}
            weightKg={p.weightKg}
            serviceType={p.serviceType}
            status={p.status}
            charge={p.charge}
            onCancel={handleCancel}
          />
        ))
      )}
    </div>
  );
}
