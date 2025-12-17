import React, { useState, useEffect } from 'react'
import axios from 'axios'

const API_BASE_URL = '/api'

function DasZoneSettings() {
  const [dasZoneCount, setDasZoneCount] = useState(30) // 기본값 30으로 시작
  const [saving, setSaving] = useState(false)
  const [message, setMessage] = useState('')
  const [error, setError] = useState('')

  useEffect(() => {
    // 백그라운드에서 API 호출하여 값 업데이트 (로딩 없이)
    loadDasZoneCount()
  }, [])

  const loadDasZoneCount = async () => {
    try {
      const response = await axios.get(`${API_BASE_URL}/admin/settings/das-zone-count`, {
        timeout: 10000  // 타임아웃 5초 -> 10초로 증가
      })
      
      if (response.data && typeof response.data.count === 'number') {
        setDasZoneCount(response.data.count)
      }
    } catch (err) {
      // 오류 발생 시에도 기본값 30 유지 (에러 표시 안 함)
      // 타임아웃이나 네트워크 오류는 조용히 처리
      if (err.code !== 'ECONNABORTED' && err.code !== 'ERR_NETWORK') {
        console.warn('다스존 개수 조회 실패, 기본값 사용:', err)
      }
    }
  }

  const handleSave = async () => {
    if (dasZoneCount < 1 || dasZoneCount > 1000) {
      setError('다스존 개수는 1 이상 1000 이하로 설정해주세요.')
      return
    }

    setSaving(true)
    setError('')
    setMessage('')

    try {
      const response = await axios.post(`${API_BASE_URL}/admin/settings/das-zone-count`, {
        count: dasZoneCount
      })
      setMessage(`다스존 개수가 ${dasZoneCount}개로 설정되었습니다.`)
      
      // 2초 후 메시지 제거
      setTimeout(() => setMessage(''), 2000)
    } catch (err) {
      setError(err.response?.data?.detail || '다스존 개수 설정 실패')
    } finally {
      setSaving(false)
    }
  }

  return (
    <div>
      <div style={{ 
        display: 'flex', 
        gap: '12px', 
        alignItems: 'center',
        flexWrap: 'wrap'
      }}>
        <label style={{ 
          fontWeight: '500',
          color: '#495057',
          fontSize: '14px'
        }}>
          다스존 개수:
        </label>
        <input
          type="number"
          min="1"
          max="1000"
          value={dasZoneCount}
          onChange={(e) => {
            const value = parseInt(e.target.value) || 1
            setDasZoneCount(Math.max(1, Math.min(1000, value)))
            setMessage('')
            setError('')
          }}
          style={{
            padding: '10px 12px',
            border: '1px solid #ddd',
            borderRadius: '6px',
            width: '120px',
            fontSize: '14px',
            textAlign: 'center'
          }}
        />
        <span style={{ 
          color: '#6c757d',
          fontSize: '13px'
        }}>
          (1 ~ 1000)
        </span>
        <button
          onClick={handleSave}
          disabled={saving}
          style={{
            padding: '10px 20px',
            backgroundColor: saving ? '#6c757d' : '#007bff',
            color: 'white',
            border: 'none',
            borderRadius: '6px',
            cursor: saving ? 'not-allowed' : 'pointer',
            fontWeight: '500',
            transition: 'background-color 0.2s'
          }}
          onMouseOver={(e) => {
            if (!saving) {
              e.target.style.backgroundColor = '#0056b3'
            }
          }}
          onMouseOut={(e) => {
            if (!saving) {
              e.target.style.backgroundColor = '#007bff'
            }
          }}
        >
          {saving ? '저장 중...' : '저장'}
        </button>
      </div>

      {error && (
        <div style={{ 
          marginTop: '12px', 
          padding: '12px', 
          backgroundColor: '#fee',
          border: '1px solid #fcc',
          borderRadius: '4px',
          color: '#721c24'
        }}>
          <strong>오류:</strong> {error}
        </div>
      )}

      {message && (
        <div style={{ 
          marginTop: '12px', 
          padding: '12px', 
          backgroundColor: '#efe',
          border: '1px solid #cfc',
          borderRadius: '4px',
          color: '#155724'
        }}>
          <strong>성공:</strong> {message}
        </div>
      )}

      <div style={{ 
        marginTop: '12px', 
        padding: '12px', 
        backgroundColor: '#f8f9fa',
        borderRadius: '6px',
        fontSize: '13px',
        color: '#6c757d'
      }}>
        <strong>설명:</strong> 다스존 개수를 설정하면, 새로운 주문을 업로드할 때 이 개수만큼 다스존이 생성됩니다. 
        (예: 30개 설정 시 DAS-01 ~ DAS-30)
      </div>
    </div>
  )
}

export default DasZoneSettings

