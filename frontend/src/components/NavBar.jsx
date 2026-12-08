import React from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { useAuth } from '../context/AuthContext.jsx';

const styles = {
  nav: { background: '#1a1a2e', padding: '0.75rem 2rem', display: 'flex', alignItems: 'center', gap: '1.5rem', color: '#fff' },
  brand: { fontWeight: 'bold', fontSize: '1.2rem', color: '#e94560', textDecoration: 'none' },
  link: { color: '#ccc', textDecoration: 'none' },
  btn: { marginLeft: 'auto', background: '#e94560', border: 'none', color: '#fff', padding: '0.4rem 1rem', borderRadius: '4px', cursor: 'pointer' }
};

export default function NavBar() {
  const { user, logout } = useAuth();
  const navigate = useNavigate();

  function handleLogout() {
    logout();
    navigate('/login');
  }

  return (
    <nav style={styles.nav}>
      <Link to="/" style={styles.brand}>SwiftParcel</Link>
      {user && user.role === 'customer' && (
        <>
          <Link to="/book" style={styles.link}>Book Parcel</Link>
          <Link to="/my-parcels" style={styles.link}>My Parcels</Link>
        </>
      )}
      {user && (user.role === 'agent' || user.role === 'admin') && (
        <Link to="/agent" style={styles.link}>Agent Panel</Link>
      )}
      {user && (
        <button style={styles.btn} onClick={handleLogout}>
          Logout ({user.name})
        </button>
      )}
    </nav>
  );
}
