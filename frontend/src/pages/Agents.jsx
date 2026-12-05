import React, { useState, useEffect } from 'react'
import api from '../api.js'
import Loader from '../components/Loader.jsx'

export default function Agents() {
  const [agents, setAgents] = useState([])
  const [selectedAgent, setSelectedAgent] = useState(null)
  const [rules, setRules] = useState([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')

  const [newName, setNewName] = useState('')
  const [newBudget, setNewBudget] = useState(100)

  const [rulePriority, setRulePriority] = useState(10)
  const [ruleActionType, setRuleActionType] = useState('*')
  const [ruleDecision, setRuleDecision] = useState('allow')
  const [ruleMaxAmount, setRuleMaxAmount] = useState('')
  const [ruleTargetContains, setRuleTargetContains] = useState('')

  const fetchAgents = async () => {
    try {
      const res = await api.get('/agents/')
      setAgents(res.data)
      if (res.data.length > 0 && !selectedAgent) {
        setSelectedAgent(res.data[0])
      } else if (selectedAgent) {
        const updated = res.data.find(a => a.id === selectedAgent.id)
        if (updated) setSelectedAgent(updated)
      }
    } catch (err) {
      setError('Failed to load agents')
    } finally {
      setLoading(false)
    }
  }

  const fetchRules = async (agentId) => {
    try {
      const res = await api.get(`/agents/${agentId}/rules/`)
      setRules(res.data)
    } catch (err) {
      setError('Failed to load rules')
    }
  }

  useEffect(() => {
    fetchAgents()
  }, [])

  useEffect(() => {
    if (selectedAgent) {
      fetchRules(selectedAgent.id)
    }
  }, [selectedAgent])

  const handleCreateAgent = async (e) => {
    e.preventDefault()
    try {
      await api.post('/agents/', { name: newName, daily_budget: parseFloat(newBudget) })
      setNewName('')
      setNewBudget(100)
      fetchAgents()
    } catch (err) {
      setError('Failed to create agent')
    }
  }

  const handleDeleteAgent = async (id) => {
    if (!confirm('Delete this agent?')) return
    try {
      await api.delete(`/agents/${id}/`)
      if (selectedAgent && selectedAgent.id === id) {
        setSelectedAgent(null)
      }
      fetchAgents()
    } catch (err) {
      setError('Failed to delete agent')
    }
  }

  const handleTogglePause = async (agent) => {
    try {
      await api.patch(`/agents/${agent.id}/`, { is_paused: !agent.is_paused })
      fetchAgents()
    } catch (err) {
      setError('Failed to update agent')
    }
  }

  const handleCreateRule = async (e) => {
    e.preventDefault()
    if (!selectedAgent) return
    try {
      await api.post(`/agents/${selectedAgent.id}/rules/`, {
        priority: parseInt(rulePriority),
        action_type: ruleActionType,
        decision: ruleDecision,
        max_amount: ruleMaxAmount ? parseFloat(ruleMaxAmount) : null,
        target_contains: ruleTargetContains
      })
      setRuleMaxAmount('')
      setRuleTargetContains('')
      fetchRules(selectedAgent.id)
    } catch (err) {
      setError('Failed to create rule')
    }
  }

  const handleDeleteRule = async (ruleId) => {
    try {
      await api.delete(`/rules/${ruleId}/`)
      if (selectedAgent) fetchRules(selectedAgent.id)
    } catch (err) {
      setError('Failed to delete rule')
    }
  }

  const copyKey = (key) => {
    navigator.clipboard.writeText(key)
    alert('API Key copied to clipboard')
  }

  if (loading) return <Loader />

  return (
    <div>
      <h1>Agents & Rules</h1>
      {error && <div className="error">{error}</div>}

      <div className="grid" style={{ gridTemplateColumns: '1fr 1fr', gap: '2rem', marginBottom: '2rem' }}>
        <div>
          <h3>Add Agent</h3>
          <form onSubmit={handleCreateAgent} className="card">
            <div className="field" style={{ marginBottom: '1rem' }}>
              <label>Name</label>
              <input type="text" value={newName} onChange={e => setNewName(e.target.value)} required />
            </div>
            <div className="field" style={{ marginBottom: '1rem' }}>
              <label>Daily Budget ($)</label>
              <input type="number" value={newBudget} onChange={e => setNewBudget(e.target.value)} required />
            </div>
            <button type="submit" className="btn btn-primary">Create Agent</button>
          </form>
        </div>

        <div>
          <h3>All Agents</h3>
          <div className="feed">
            {agents.map(ag => (
              <div key={ag.id} className="card" style={{ marginBottom: '1rem', borderColor: selectedAgent?.id === ag.id ? '#34d399' : '#1f293d' }} onClick={() => setSelectedAgent(ag)}>
                <div className="row" style={{ justifyContent: 'space-between', alignItems: 'center', marginBottom: '0.5rem' }}>
                  <strong>{ag.name}</strong>
                  <div style={{ display: 'flex', gap: '0.5rem', alignItems: 'center' }}>
                    <label className="switch" onClick={e => e.stopPropagation()}>
                      <input type="checkbox" checked={ag.is_paused} onChange={() => handleTogglePause(ag)} />
                    </label>
                    <button className="btn btn-danger" onClick={(e) => { e.stopPropagation(); handleDeleteAgent(ag.id); }}>Delete</button>
                  </div>
                </div>
                <div style={{ marginBottom: '0.5rem' }}>
                  API Key: <span className="code">{ag.api_key}</span>
                  <button className="btn btn-ghost" style={{ marginLeft: '0.5rem', padding: '0.2rem 0.5rem' }} onClick={(e) => { e.stopPropagation(); copyKey(ag.api_key); }}>Copy</button>
                </div>
                <div className="muted" style={{ display: 'flex', justifyContent: 'space-between' }}>
                  <span>Budget: ${ag.daily_budget}</span>
                  <span>Spent Today: ${ag.spent_today.toFixed(2)}</span>
                </div>
              </div>
            ))}
          </div>
        </div>
      </div>

      {selectedAgent && (
        <div className="card">
          <h3>Rules for {selectedAgent.name}</h3>
          
          <div className="table-wrap" style={{ marginBottom: '1.5rem' }}>
            <table>
              <thead>
                <tr>
                  <th>Priority</th>
                  <th>Action Type</th>
                  <th>Decision</th>
                  <th>Max Amount</th>
                  <th>Target Contains</th>
                  <th>Actions</th>
                </tr>
              </thead>
              <tbody>
                {rules.map(r => (
                  <tr key={r.id}>
                    <td>{r.priority}</td>
                    <td>{r.action_type}</td>
                    <td><span className={`chip chip-${r.decision === 'allow' ? 'allowed' : r.decision === 'block' ? 'blocked' : 'pending'}`}>{r.decision}</span></td>
                    <td>{r.max_amount !== null ? `$${r.max_amount}` : '-'}</td>
                    <td>{r.target_contains || '-'}</td>
                    <td>
                      <button className="btn btn-danger" style={{ padding: '0.2rem 0.5rem' }} onClick={() => handleDeleteRule(r.id)}>Delete</button>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>

          <h4>Add Rule</h4>
          <form onSubmit={handleCreateRule} className="row" style={{ gap: '1rem', alignItems: 'flex-end', flexWrap: 'wrap' }}>
            <div className="field">
              <label>Priority</label>
              <input type="number" value={rulePriority} onChange={e => setRulePriority(e.target.value)} style={{ width: '80px' }} required />
            </div>
            <div className="field">
              <label>Action Type</label>
              <select value={ruleActionType} onChange={e => setRuleActionType(e.target.value)}>
                <option value="*">* (All)</option>
                <option value="email.send">email.send</option>
                <option value="calendar.create">calendar.create</option>
                <option value="file.delete">file.delete</option>
                <option value="payment.spend">payment.spend</option>
                <option value="web.browse">web.browse</option>
                <option value="code.run">code.run</option>
                <option value="data.export">data.export</option>
              </select>
            </div>
            <div className="field">
              <label>Decision</label>
              <select value={ruleDecision} onChange={e => setRuleDecision(e.target.value)}>
                <option value="allow">allow</option>
                <option value="ask">ask</option>
                <option value="block">block</option>
              </select>
            </div>
            <div className="field">
              <label>Max Amount</label>
              <input type="number" placeholder="Optional" value={ruleMaxAmount} onChange={e => setRuleMaxAmount(e.target.value)} style={{ width: '100px' }} />
            </div>
            <div className="field">
              <label>Target Contains</label>
              <input type="text" placeholder="Optional" value={ruleTargetContains} onChange={e => setRuleTargetContains(e.target.value)} style={{ width: '140px' }} />
            </div>
            <button type="submit" className="btn btn-primary">Add Rule</button>
          </form>
        </div>
      )}
    </div>
  )
}
