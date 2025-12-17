import React, { useState, useEffect } from 'react'
import axios from 'axios'

const API_BASE_URL = '/api'

function Progress({ batchId }) {
  const [progress, setProgress] = useState(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')

  useEffect(() => {
    loadProgress()
    const interval = setInterval(loadProgress, 3000) // 3초마다 갱신
    return () => clearInterval(interval)
  }, [batchId])

  const loadProgress = async () => {
    try {
      const response = await axios.get(`${API_BASE_URL}/picking/progress/${batchId}`)
      setProgress(response.data)
      setError('')
    } catch (err) {
      setError(err.response?.data?.detail || '진행률 로드 실패')
    } finally {
      setLoading(false)
    }
  }

  if (loading) {
    return <div>로딩 중...</div>
  }

  if (error) {
    return <div className="error">{error}</div>
  }

  if (!progress) {
    return null
  }

  return (
    <div>
      <div className="info">
        <div className="info-item">
          <div className="info-label">총 항목</div>
          <div className="info-value">{progress.total_items}</div>
        </div>
        <div className="info-item">
          <div className="info-label">완료 항목</div>
          <div className="info-value">{progress.completed_items}</div>
        </div>
        <div className="info-item">
          <div className="info-label">총 수량</div>
          <div className="info-value">{progress.total_quantity}</div>
        </div>
        <div className="info-item">
          <div className="info-label">스캔 수량</div>
          <div className="info-value">{progress.scanned_quantity}</div>
        </div>
        <div className="info-item">
          <div className="info-label">남은 수량</div>
          <div className="info-value">{progress.remaining_quantity}</div>
        </div>
        <div className="info-item">
          <div className="info-label">완료 다스존</div>
          <div className="info-value">
            {progress.completed_das_zones} / {progress.total_das_zones}
          </div>
        </div>
      </div>

      <div style={{ marginTop: '16px' }}>
        <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: '8px' }}>
          <span>진행률</span>
          <span><strong>{progress.progress_percentage}%</strong></span>
        </div>
        <div className="progress-bar">
          <div 
            className="progress-fill"
            style={{ width: `${progress.progress_percentage}%` }}
          >
            {progress.progress_percentage >= 10 && `${progress.progress_percentage}%`}
          </div>
        </div>
      </div>

      {progress.is_all_completed && (
        <div className="success" style={{ marginTop: '16px', fontSize: '18px', fontWeight: '600' }}>
          ✓ 모든 다스존 피킹 완료
        </div>
      )}
    </div>
  )
}

export default Progress

