import React, { useState, useEffect } from 'react'
import api from '../api.js'
import RiskBadge from '../components/RiskBadge.jsx'
import Loader from '../components/Loader.jsx'

export default function Dashboard() {
  const [stats, setStats] = useState(null)
  const [actions, setActions] = useState([])
  const [agents, setAgents] = useState([])
  const [error, setError] = useState('')

  const fetchData = async () => {
    try {
      const [statsRes, actionsRes, agentsRes] = await Promise.all([
        api.get('/stats/'),
        api.get('/actions/'),
        api.get('/agents/')
      ])
      setStats(statsRes.data)
      setActions(actionsRes.data)
      setAgents(agentsRes.data)
    } catch (err) {
      setError('Failed to load dashboard data')
    }
  }

  useEffect(() => {
    fetchData()
    const interval = setInterval(fetchData, 3000)
    return () => clearInterval(interval)
  }, [])

  const handleSimulate = async () => {
    try {
      if (agents.length === 0) {
        alert('No agents available to simulate')
        return
      }
      await api.post('/simulate/', { agent_id: agents[0].id })
      fetchData()
    } catch (err) {
      setError('Simulation failed')
    }
  }

  if (!stats) return <Loader />

  return (
    <div>
      <div className="row" style={{ justifyContent: 'space-between', alignItems: 'center', marginBottom: '1.5rem' }}>
        <h1>Dashboard</h1>
        <button className="btn btn-primary" onClick={handleSimulate}>Simulate Agent Action</button>
      </div>

      {error && <div className="error">{error}</div>}

      <div className="grid" style={{ gridTemplateColumns: 'repeat(5, 1fr)', gap: '1rem', marginBottom: '2rem' }}>
        <div className="card">
          <div className="muted">Agents</div>
          <h2>{stats.agents}</h2>
        </div>
        <div className="card">
          <div className="muted">Pending Inbox</div>
          <h2>{stats.pending}</h2>
        </div>
        <div className="card">
          <div className="muted">Allowed Today</div>
          <h2>{stats.allowed_today}</h2>
        </div>
        <div className="card">
          <div className="muted">Blocked Today</div>
          <h2>{stats.blocked_today}</h2>
        </div>
        <div className="card">
          <div className="muted">Spent Today</div>
          <h2>${stats.spent_today.toFixed(2)}</h2>
        </div>
      </div>

      <h3>Live Activity Feed</h3>
      <div className="table-wrap">
        <div className="feed">
          {actions.length === 0 && <div className="muted">No actions recorded yet.</div>}
          {actions.map(act => {
            let chipClass = 'chip'
            if (act.status === 'allowed' || act.status === 'approved') chipClass += ' chip-allowed'
            else if (act.status === 'blocked' || act.status === 'denied') chipClass += ' chip-blocked'
            else if (act.status === 'pending') chipClass += ' chip-pending'

            return (
              <div key={act.id} className="feed-item card" style={{ marginBottom: '0.75rem' }}>
                <div className="row" style={{ justifyContent: 'space-between', marginBottom: '0.5rem' }}>
                  <div style={{ display: 'flex', gap: '0.75rem', alignItems: 'center' }}>
                    <span className={chipClass}>{act.status}</span>
                    <strong>{act.agent_name}</strong>
                    <span className="muted">({act.action_type})</span>
                  </div>
                  <div>
                    Risk: <RiskBadge risk={act.risk} />
                  </div>
                </div>
                <div style={{ marginBottom: '0.5rem' }}>{act.summary} {act.amount !== null && <strong>(${act.amount})</strong>}</div>
                <div className="row" style={{ justifyContent: 'space-between', fontSize: '0.85rem' }}>
                  <span className="muted">Reason: {act.reason}</span>
                  <span className="muted">{new Date(act.created_at).toLocaleTimeString()}</span>
                </div>
              </div>
            )
          })}
        </div>
      </div>
    </div>
  )
}
