import React, { useState, useEffect, useRef } from 'react'
import axios from 'axios'

const API_BASE_URL = '/api'

function OrderUpload({ onSuccess }) {
  const [file, setFile] = useState(null)
  const [uploading, setUploading] = useState(false)
  const [message, setMessage] = useState('')
  const [error, setError] = useState('')
  const [progress, setProgress] = useState(0)
  const [progressMessage, setProgressMessage] = useState('')
  const [jobId, setJobId] = useState(null)
  const eventSourceRef = useRef(null)

  // SSE 연결 정리
  useEffect(() => {
    return () => {
      if (eventSourceRef.current) {
        eventSourceRef.current.close()
        eventSourceRef.current = null
      }
    }
  }, [])

  const handleFileChange = (e) => {
    setFile(e.target.files[0])
    setMessage('')
    setError('')
    setProgress(0)
    setProgressMessage('')
    setJobId(null)
    
    // 기존 SSE 연결 종료
    if (eventSourceRef.current) {
      eventSourceRef.current.close()
      eventSourceRef.current = null
    }
  }

  const handleUpload = async () => {
    if (!file) {
      setError('파일을 선택해주세요.')
      return
    }

    if (!file.name.endsWith('.xlsx') && !file.name.endsWith('.xls')) {
      setError('엑셀 파일만 업로드 가능합니다.')
      return
    }

    setUploading(true)
    setError('')
    setMessage('')
    setProgress(0)
    setProgressMessage('파일 업로드 준비 중...')

    const formData = new FormData()
    formData.append('file', file)

    try {
      setProgressMessage('파일 전송 중...')
      const response = await axios.post(
        `${API_BASE_URL}/orders/upload`,
        formData,
        {
          headers: {
            'Content-Type': 'multipart/form-data',
          },
          timeout: 300000, // 5분 타임아웃 (대용량 파일용)
          onUploadProgress: (progressEvent) => {
            if (progressEvent.total) {
              const percentCompleted = Math.round(
                (progressEvent.loaded * 100) / progressEvent.total
              )
              // 파일 전송 진행률 (0-90%)
              setProgress(Math.min(90, percentCompleted))
              setProgressMessage(`파일 전송 중... ${percentCompleted}%`)
            }
          },
        }
      )

      // 파일 전송 완료 (90%)
      setProgress(90)
      setProgressMessage('파일 전송 완료. 서버에서 처리 중...')

      // 작업 ID 저장 및 SSE 연결 시작
      const newJobId = response.data.job_id
      setJobId(newJobId)
      setProgress(10) // 처리 시작 (10%)
      setProgressMessage('서버에서 파일 처리 중...')

      // SSE 연결하여 진행 상황 수신
      const eventSource = new EventSource(`${API_BASE_URL}/orders/upload/progress/${newJobId}`)
      eventSourceRef.current = eventSource

      eventSource.onmessage = (event) => {
        try {
          const data = JSON.parse(event.data)
          
          // 처리 진행률 (10-100%)
          // 백엔드에서 오는 progress는 0-100이지만, 파일 전송(90%) 이후이므로 10-100으로 매핑
          const backendProgress = data.progress || 0
          const mappedProgress = Math.min(100, 10 + Math.floor(backendProgress * 0.9))
          setProgress(mappedProgress)
          setProgressMessage(data.message || '처리 중...')

          if (data.status === 'completed') {
            eventSource.close()
            eventSourceRef.current = null
            
            let successMessage = `업로드 완료: ${data.orders_count || 0}개 주문이 등록되었습니다.`
            
            if (data.processing_time) {
              successMessage += ` (처리 시간: ${data.processing_time}초)`
            }
            
            if (data.errors && data.errors.length > 0) {
              successMessage += ` (경고 ${data.errors.length}개)`
            }
            
            setMessage(successMessage)
            setProgress(100)
            setUploading(false)
            setFile(null)
            
            // 파일 입력 초기화
            const fileInput = document.querySelector('input[type="file"]')
            if (fileInput) {
              fileInput.value = ''
            }
            
            if (onSuccess) {
              onSuccess()
            }
          } else if (data.status === 'error') {
            eventSource.close()
            eventSourceRef.current = null
            
            setError(data.message || '업로드 중 오류가 발생했습니다.')
            setUploading(false)
          }
        } catch (e) {
          console.error('SSE 데이터 파싱 오류:', e)
        }
      }

      eventSource.onerror = (err) => {
        console.error('SSE 연결 오류:', err)
        // SSE 연결 오류는 무시하고 폴백으로 전환 (연결이 끊어졌을 수 있음)
        if (eventSource.readyState === EventSource.CLOSED) {
          eventSource.close()
          eventSourceRef.current = null
        }
        
        // SSE 연결 실패 시 폴백: 상태 조회 API 사용
        const checkStatus = async () => {
          try {
            const statusResponse = await axios.get(`${API_BASE_URL}/orders/upload/status/${newJobId}`)
            const status = statusResponse.data
            
            // 처리 진행률 매핑 (10-100%)
            const backendProgress = status.progress || 0
            const mappedProgress = Math.min(100, 10 + Math.floor(backendProgress * 0.9))
            setProgress(mappedProgress)
            setProgressMessage(status.message || '처리 중...')
            
            if (status.status === 'completed') {
              let successMessage = `업로드 완료: ${status.orders_count || 0}개 주문이 등록되었습니다.`
              if (status.processing_time) {
                successMessage += ` (처리 시간: ${status.processing_time}초)`
              }
              setMessage(successMessage)
              setProgress(100)
              setUploading(false)
              setFile(null)
              
              if (onSuccess) {
                onSuccess()
              }
            } else if (status.status === 'error') {
              setError(status.message || '업로드 중 오류가 발생했습니다.')
              setUploading(false)
            } else {
              // 아직 처리 중이면 2초 후 다시 확인
              setTimeout(checkStatus, 2000)
            }
          } catch (e) {
            console.error('상태 조회 오류:', e)
            setError('진행 상황을 확인할 수 없습니다. 잠시 후 다시 시도해주세요.')
            setUploading(false)
          }
        }
        
        setTimeout(checkStatus, 1000)
      }

    } catch (err) {
      console.error('업로드 오류:', err)
      
      let errorMessage = '업로드 실패'
      
      if (err.code === 'ECONNABORTED' || err.message?.includes('timeout')) {
        errorMessage = '업로드 시간이 초과되었습니다. 파일이 너무 크거나 서버 응답이 느립니다.'
      } else if (err.response) {
        errorMessage = err.response.data?.detail || err.response.data?.message || errorMessage
      } else if (err.request) {
        errorMessage = '서버에 연결할 수 없습니다. 서버가 실행 중인지 확인하세요.'
      } else {
        errorMessage = err.message || errorMessage
      }
      
      setError(errorMessage)
      setUploading(false)
    }
  }

  return (
    <div>
      <input
        type="file"
        accept=".xlsx,.xls"
        onChange={handleFileChange}
        disabled={uploading}
      />
      <button onClick={handleUpload} disabled={uploading || !file}>
        {uploading ? '업로드 중...' : '업로드'}
      </button>
      
      {/* 진행 상황 표시 */}
      {uploading && (
        <div style={{ 
          marginTop: '16px', 
          padding: '16px', 
          backgroundColor: '#f8f9fa',
          border: '1px solid #dee2e6',
          borderRadius: '4px'
        }}>
          <div style={{ marginBottom: '8px', fontSize: '14px', color: '#495057' }}>
            {progressMessage}
          </div>
          <div style={{ 
            width: '100%', 
            height: '24px', 
            backgroundColor: '#e9ecef', 
            borderRadius: '12px',
            overflow: 'hidden'
          }}>
            <div style={{
              width: `${progress}%`,
              height: '100%',
              backgroundColor: progress === 100 ? '#28a745' : '#007bff',
              transition: 'width 0.3s ease',
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'center',
              color: 'white',
              fontSize: '12px',
              fontWeight: 'bold'
            }}>
              {progress > 0 && `${progress}%`}
            </div>
          </div>
        </div>
      )}
      
      {error && (
        <div className="error" style={{ 
          marginTop: '12px', 
          padding: '12px', 
          backgroundColor: '#fee',
          border: '1px solid #fcc',
          borderRadius: '4px'
        }}>
          <strong>오류:</strong> {error}
        </div>
      )}
      {message && (
        <div className="success" style={{ 
          marginTop: '12px', 
          padding: '12px', 
          backgroundColor: '#efe',
          border: '1px solid #cfc',
          borderRadius: '4px'
        }}>
          <strong>성공:</strong> {message}
        </div>
      )}
      <div style={{ marginTop: '16px', fontSize: '14px', color: '#666' }}>
        <p><strong>엑셀 형식:</strong> 주문번호 | SKU바코드 | 상품명 | 로케이션 | 수량</p>
        <p>첫 번째 행은 헤더로 간주됩니다.</p>
        <p style={{ marginTop: '8px', color: '#999' }}>
          지원 형식: .xlsx, .xls | 호환 컬럼명: order/tracking_no, barcode/sku, product_name, location, qty/quantity
        </p>
        <div style={{ marginTop: '12px', padding: '10px', backgroundColor: '#fff3cd', border: '1px solid #ffc107', borderRadius: '4px', fontSize: '13px' }}>
          <strong>⚠️ HTML 파일 오류가 발생하는 경우:</strong>
          <ul style={{ marginTop: '8px', marginBottom: '0', paddingLeft: '20px' }}>
            <li>Excel에서 파일을 열어서 "다른 이름으로 저장" → "Excel 통합 문서(.xlsx)"로 저장하세요</li>
            <li>브라우저에서 다운로드한 파일이 아닌 원본 엑셀 파일을 사용하세요</li>
            <li>파일을 메모장으로 열어서 HTML 태그(&lt;html&gt;, &lt;meta&gt; 등)가 보이면 잘못된 파일입니다</li>
          </ul>
        </div>
      </div>
    </div>
  )
}

export default OrderUpload

