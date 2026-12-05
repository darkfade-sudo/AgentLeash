import React from 'react'

export default function RiskBadge({ risk }) {
  let color = '#34d399'
  if (risk >= 30 && risk < 60) {
    color = '#fbbf24'
  } else if (risk >= 60) {
    color = '#f87171'
  }
  return (
    <span className="risk" style={{ backgroundColor: color, color: '#111827', padding: '0.1rem 0.4rem', borderRadius: '4px', fontWeight: 'bold' }}>
      {risk}
    </span>
  )
}
