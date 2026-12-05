import React, { useState, useEffect } from 'react'
import api from '../api.js'
import RiskBadge from '../components/RiskBadge.jsx'
import Loader from '../components/Loader.jsx'

export default function Inbox() {
  const [pendingActions, setPendingActions] = useState([])
  const [agents, setAgents] = useState([])
  const [suggestions, setSuggestions] = useState({})
  const [loading, setLoading] = useState(true)

  const fetchData = async () => {
    try {
      const actRes = await api.get('/actions/?status=pending')
      setPendingActions(actRes.data)

      const agRes = await api.get('/agents/')
      setAgents(agRes.data)

      const suggMap = {}
      for (const ag of agRes.data) {
        const sRes = await api.get(`/agents/${ag.id}/suggestions/`)
        if (sRes.data.length > 0) {
          suggMap[ag.id] = { agentName: ag.name, items: sRes.data }
        }
      }
      setSuggestions(suggMap)
    } catch (err) {
      console.error(err)
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    fetchData()
    const interval = setInterval(fetchData, 3000)
    return () => clearInterval(interval)
  }, [])

  const handleDecide = async (id, decision) => {
    try {
      await api.post(`/actions/${id}/decide/`, { decision })
      fetchData()
    } catch (err) {
      alert('Failed to update decision')
    }
  }

  const handleMakeRule = async (agentId, actionType) => {
    try {
      await api.post(`/agents/${agentId}/rules/`, {
        priority: 1,
        action_type: actionType,
        decision: 'allow'
      })
      fetchData()
    } catch (err) {
      alert('Failed to create rule')
    }
  }

  if (loading) return <Loader />

  return (
    <div>
      <h1>Approval Inbox</h1>

      {Object.keys(suggestions).length > 0 && (
        <div style={{ marginBottom: '2rem' }}>
          <h3>Suggestions</h3>
          {Object.entries(suggestions).map(([agId, data]) => (
            <div key={agId} className="card" style={{ marginBottom: '1rem', borderColor: '#34d399' }}>
              <strong>{data.agentName}:</strong>
              {data.items.map((s, idx) => (
                <div key={idx} className="row" style={{ justifyContent: 'space-between', alignItems: 'center', marginTop: '0.5rem' }}>
                  <span>{s.message}</span>
                  <button className="btn btn-primary" onClick={() => handleMakeRule(agId, s.action_type)}>Make Rule</button>
                </div>
              ))}
            </div>
          ))}
        </div>
      )}

      <h3>Pending Requests</h3>
      {pendingActions.length === 0 ? (
        <div className="card" style={{ textAlign: 'center', padding: '3rem' }}>
          <p className="muted">Nothing waiting for you</p>
        </div>
      ) : (
        <div className="feed">
          {pendingActions.map(act => (
            <div key={act.id} className="card" style={{ marginBottom: '1rem' }}>
              <div className="row" style={{ justifyContent: 'space-between', marginBottom: '0.75rem' }}>
                <div style={{ display: 'flex', gap: '1rem', alignItems: 'center' }}>
                  <span className="chip chip-pending">pending</span>
                  <strong>{act.agent_name}</strong>
                  <span className="muted">{act.action_type}</span>
                </div>
                <div>
                  Risk: <RiskBadge risk={act.risk} />
                </div>
              </div>
              <div style={{ fontSize: '1.1rem', marginBottom: '0.5rem' }}>
                {act.summary} {act.amount !== null && <strong>(${act.amount})</strong>}
              </div>
              {act.target && <div className="muted" style={{ marginBottom: '0.5rem' }}>Target: {act.target}</div>}
              <div className="muted" style={{ marginBottom: '1rem' }}>Reason: {act.reason}</div>
              <div className="row" style={{ gap: '1rem' }}>
                <button className="btn btn-primary" onClick={() => handleDecide(act.id, 'approved')}>Approve</button>
                <button className="btn btn-danger" onClick={() => handleDecide(act.id, 'denied')}>Deny</button>
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  )
}
