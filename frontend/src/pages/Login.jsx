import React, { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { useAuth } from '../context/AuthContext.jsx';

const API = '/api/v1/auth';

const styles = {
  container: { maxWidth: '400px', margin: '4rem auto', padding: '2rem', border: '1px solid #e5e7eb', borderRadius: '8px', boxShadow: '0 2px 8px rgba(0,0,0,0.1)' },
  title: { textAlign: 'center', marginBottom: '1.5rem', color: '#1a1a2e' },
  input: { width: '100%', padding: '0.6rem', marginBottom: '1rem', border: '1px solid #ccc', borderRadius: '4px', boxSizing: 'border-box', fontSize: '1rem' },
  btn: { width: '100%', padding: '0.7rem', background: '#e94560', color: '#fff', border: 'none', borderRadius: '4px', cursor: 'pointer', fontSize: '1rem', marginTop: '0.5rem' },
  toggle: { textAlign: 'center', marginTop: '1rem', color: '#555', cursor: 'pointer' },
  error: { color: 'red', marginBottom: '0.5rem', fontSize: '0.9rem' }
};

export default function Login() {
  const [isRegister, setIsRegister] = useState(false);
  const [form, setForm] = useState({ name: '', email: '', password: '', phone: '' });
  const [error, setError] = useState('');
  const { login } = useAuth();
  const navigate = useNavigate();

  function handleChange(e) {
    setForm({ ...form, [e.target.name]: e.target.value });
  }

  async function handleSubmit(e) {
    e.preventDefault();
    setError('');
    try {
      const endpoint = isRegister ? `${API}/register` : `${API}/login`;
      const body = isRegister
        ? { name: form.name, email: form.email, password: form.password, phone: form.phone }
        : { email: form.email, password: form.password };

      const res = await fetch(endpoint, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(body)
      });
      const data = await res.json();

      if (!res.ok) {
        setError(data.message || 'Something went wrong');
        return;
      }

      if (isRegister) {
        setIsRegister(false);
        setError('');
        alert('Registration successful! Please log in.');
        return;
      }

      login(data.user, data.token);
      if (data.user.role === 'agent' || data.user.role === 'admin') {
        navigate('/agent');
      } else {
        navigate('/book');
      }
    } catch {
      setError('Network error');
    }
  }

  return (
    <div style={styles.container}>
      <h2 style={styles.title}>{isRegister ? 'Register' : 'Login'} — SwiftParcel</h2>
      {error && <p style={styles.error}>{error}</p>}
      <form onSubmit={handleSubmit}>
        {isRegister && (
          <>
            <input style={styles.input} name="name" placeholder="Full Name" value={form.name} onChange={handleChange} required />
            <input style={styles.input} name="phone" placeholder="Phone (optional)" value={form.phone} onChange={handleChange} />
          </>
        )}
        <input style={styles.input} name="email" type="email" placeholder="Email" value={form.email} onChange={handleChange} required />
        <input style={styles.input} name="password" type="password" placeholder="Password" value={form.password} onChange={handleChange} required />
        <button style={styles.btn} type="submit">{isRegister ? 'Register' : 'Login'}</button>
      </form>
      <p style={styles.toggle} onClick={() => { setIsRegister(!isRegister); setError(''); }}>
        {isRegister ? 'Already have an account? Login' : "Don't have an account? Register"}
      </p>
    </div>
  );
}
