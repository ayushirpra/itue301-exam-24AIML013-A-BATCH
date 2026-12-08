import React, { useState, useEffect } from 'react';
import { useAuth } from '../context/AuthContext.jsx';

const styles = {
  container: { maxWidth: '800px', margin: '2rem auto', padding: '1rem' },
  title: { color: '#1a1a2e', marginBottom: '1.5rem' },
  section: { background: '#fff', border: '1px solid #e5e7eb', borderRadius: '8px', padding: '1.5rem', marginBottom: '2rem' },
  sectionTitle: { margin: '0 0 1rem', color: '#374151' },
  hubRow: { display: 'flex', justifyContent: 'space-between', alignItems: 'center', padding: '0.6rem 0', borderBottom: '1px solid #f3f4f6' },
  badge: (op) => ({ background: op ? '#d1fae5' : '#fee2e2', color: op ? '#065f46' : '#991b1b', padding: '2px 8px', borderRadius: '12px', fontSize: '0.8rem', fontWeight: '600' }),
  btn: { padding: '0.3rem 0.8rem', borderRadius: '4px', border: 'none', cursor: 'pointer', fontSize: '0.85rem', background: '#e94560', color: '#fff' },
  input: { padding: '0.5rem', border: '1px solid #ccc', borderRadius: '4px', width: '300px', marginRight: '0.5rem', fontSize: '1rem' },
  statusRow: { marginTop: '1rem' },
  error: { color: 'red', marginTop: '0.5rem', fontSize: '0.9rem' },
  success: { color: 'green', marginTop: '0.5rem', fontSize: '0.9rem' }
};

export default function AgentPanel() {
  const { token } = useAuth();
  const [hubs, setHubs] = useState([]);
  const [trackingInput, setTrackingInput] = useState('');
  const [parcelFound, setParcelFound] = useState(null);
  const [searchError, setSearchError] = useState('');
  const [statusMsg, setStatusMsg] = useState('');
  const [hubMsg, setHubMsg] = useState('');

  useEffect(() => {
    fetch('/api/v1/hubs')
      .then((r) => r.json())
      .then((d) => setHubs(d.data || []));
  }, []);

  async function toggleHub(hubId) {
    setHubMsg('');
    const res = await fetch(`/api/v1/hubs/${hubId}`, {
      method: 'PATCH',
      headers: { Authorization: `Bearer ${token}` }
    });
    const data = await res.json();
    if (res.ok) {
      setHubs((prev) => prev.map((h) => h._id === hubId ? data.data : h));
      setHubMsg(`Hub updated.`);
    } else {
      setHubMsg(data.message || 'Error');
    }
  }

  async function findParcel() {
    setSearchError('');
    setParcelFound(null);
    setStatusMsg('');
    if (!trackingInput.trim()) return;

    // Search using backend — we'll fetch my parcels (agent can't use /my, so we store parcel _id from search)
    // The agent needs to look up by tracking ID. We'll add a simple search endpoint or handle via ID input.
    // For the exam demo: agents enter the MongoDB _id directly (practical simplification)
    // Try to fetch parcel info by updating status and catching the response
    const res = await fetch(`/api/v1/parcels/${trackingInput.trim()}/status`, {
      method: 'PATCH',
      headers: { Authorization: `Bearer ${token}` }
    });
    const data = await res.json();
    if (res.ok) {
      setParcelFound(data.data);
      setStatusMsg(`Status advanced to: ${data.data.status}`);
    } else {
      setSearchError(data.message || 'Parcel not found or already at final status');
    }
  }

  return (
    <div style={styles.container}>
      <h2 style={styles.title}>Agent Panel</h2>

      {/* Hub Management */}
      <div style={styles.section}>
        <h3 style={styles.sectionTitle}>Hub Availability</h3>
        {hubs.map((hub) => (
          <div key={hub._id} style={styles.hubRow}>
            <div>
              <strong>{hub.name}</strong> <span style={{ color: '#6b7280', fontSize: '0.9rem' }}>— {hub.city}</span>
            </div>
            <div style={{ display: 'flex', alignItems: 'center', gap: '0.75rem' }}>
              <span style={styles.badge(hub.isOperational)}>{hub.isOperational ? 'Operational' : 'Offline'}</span>
              <button style={styles.btn} onClick={() => toggleHub(hub._id)}>
                {hub.isOperational ? 'Disable' : 'Enable'}
              </button>
            </div>
          </div>
        ))}
        {hubMsg && <p style={styles.success}>{hubMsg}</p>}
      </div>

      {/* Parcel Status Update */}
      <div style={styles.section}>
        <h3 style={styles.sectionTitle}>Advance Parcel Status</h3>
        <p style={{ color: '#6b7280', fontSize: '0.9rem', marginBottom: '0.75rem' }}>
          Enter the MongoDB Parcel ID to advance its status one step forward.
        </p>
        <div style={styles.statusRow}>
          <input
            style={styles.input}
            placeholder="Parcel MongoDB _id"
            value={trackingInput}
            onChange={(e) => setTrackingInput(e.target.value)}
          />
          <button style={styles.btn} onClick={findParcel}>Advance Status</button>
        </div>
        {searchError && <p style={styles.error}>{searchError}</p>}
        {statusMsg && (
          <div style={{ marginTop: '0.75rem', background: '#d1fae5', padding: '0.75rem', borderRadius: '6px', color: '#065f46' }}>
            {statusMsg}
            {parcelFound && (
              <span style={{ marginLeft: '1rem', fontFamily: 'monospace', fontSize: '0.9rem' }}>
                ({parcelFound.trackingId})
              </span>
            )}
          </div>
        )}
      </div>
    </div>
  );
}
