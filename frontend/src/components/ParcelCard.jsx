import React from 'react';

const STATUS_COLORS = {
  booked:           { bg: '#dbeafe', color: '#1d4ed8' },
  picked_up:        { bg: '#fef9c3', color: '#a16207' },
  in_transit:       { bg: '#ffedd5', color: '#c2410c' },
  out_for_delivery: { bg: '#d1fae5', color: '#065f46' },
  delivered:        { bg: '#bbf7d0', color: '#14532d' },
  cancelled:        { bg: '#fee2e2', color: '#991b1b' }
};

const cardStyle = {
  border: '1px solid #e5e7eb', borderRadius: '8px', padding: '1rem',
  marginBottom: '1rem', background: '#fff', boxShadow: '0 1px 3px rgba(0,0,0,0.08)'
};

export default function ParcelCard({ trackingId, destinationCity, weightKg, serviceType, status, charge, onCancel }) {
  const colors = STATUS_COLORS[status] || { bg: '#f3f4f6', color: '#374151' };

  return (
    <div style={cardStyle}>
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start' }}>
        <div>
          <strong style={{ fontFamily: 'monospace', fontSize: '0.95rem' }}>{trackingId}</strong>
          {serviceType === 'express' && (
            <span style={{ marginLeft: '8px', background: '#fbbf24', color: '#78350f', padding: '1px 6px', borderRadius: '4px', fontSize: '0.75rem', fontWeight: 'bold' }}>
              EXPRESS
            </span>
          )}
        </div>
        <span style={{ background: colors.bg, color: colors.color, padding: '2px 10px', borderRadius: '20px', fontSize: '0.8rem', fontWeight: '600' }}>
          {status.replace(/_/g, ' ').toUpperCase()}
        </span>
      </div>
      <div style={{ marginTop: '0.5rem', color: '#374151', fontSize: '0.9rem' }}>
        <span>📍 {destinationCity}</span>
        <span style={{ marginLeft: '1rem' }}>⚖️ {weightKg} kg</span>
        <span style={{ marginLeft: '1rem' }}>💰 ₹{charge}</span>
      </div>
      {status === 'booked' && (
        <button
          onClick={() => onCancel(trackingId)}
          style={{ marginTop: '0.75rem', background: '#ef4444', color: '#fff', border: 'none', padding: '0.3rem 0.8rem', borderRadius: '4px', cursor: 'pointer', fontSize: '0.85rem' }}
        >
          Cancel Parcel
        </button>
      )}
    </div>
  );
}
