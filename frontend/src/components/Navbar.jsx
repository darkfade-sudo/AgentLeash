import React, { useState, useEffect } from 'react'
import { Link } from 'react-router-dom'
import api from '../api.js'

export default function Navbar() {
  const [pendingCount, setPendingCount] = useState(0)

  useEffect(() => {
    const fetchPending = async () => {
      try {
        const res = await api.get('/stats/')
        setPendingCount(res.data.pending)
      } catch (err) {
        console.error(err)
      }
    }
    fetchPending()
    const interval = setInterval(fetchPending, 5000)
    return () => clearInterval(interval)
  }, [])

  return (
    <div className="row" style={{ padding: '1rem 2rem', background: '#121824', borderBottom: '1px solid #1f293d', justifyContent: 'space-between', alignItems: 'center' }}>
      <div style={{ display: 'flex', alignItems: 'center', gap: '2rem' }}>
        <h2 style={{ margin: 0, color: '#34d399' }}>AgentLeash</h2>
        <div style={{ display: 'flex', gap: '1.5rem' }}>
          <Link to="/" style={{ color: '#e5e7eb', textDecoration: 'none' }}>Dashboard</Link>
          <Link to="/inbox" style={{ color: '#e5e7eb', textDecoration: 'none' }}>Inbox</Link>
          <Link to="/agents" style={{ color: '#e5e7eb', textDecoration: 'none' }}>Agents</Link>
        </div>
      </div>
      <div>
        {pendingCount > 0 && (
          <Link to="/inbox" style={{ textDecoration: 'none' }}>
            <span className="badge">{pendingCount} pending</span>
          </Link>
        )}
      </div>
    </div>
  )
}
