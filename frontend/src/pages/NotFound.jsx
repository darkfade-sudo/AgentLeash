import React from 'react'
import { Link } from 'react-router-dom'

export default function NotFound() {
  return (
    <div className="card" style={{ textAlign: 'center', padding: '4rem' }}>
      <h2>Page Not Found</h2>
      <p className="muted">The requested page does not exist.</p>
      <Link to="/" className="btn btn-primary" style={{ display: 'inline-block', marginTop: '1rem', textDecoration: 'none' }}>Go Home</Link>
    </div>
  )
}
