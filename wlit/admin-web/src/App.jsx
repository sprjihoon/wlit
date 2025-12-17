import React, { useState, useEffect } from 'react'
import axios from 'axios'
import OrderUpload from './components/OrderUpload'
import PickingList from './components/PickingList'
import Progress from './components/Progress'
import DasZoneSettings from './components/DasZoneSettings'

const API_BASE_URL = '/api'

function App() {
  const [batches, setBatches] = useState([])
  const [selectedBatchId, setSelectedBatchId] = useState(null)
  const [refreshKey, setRefreshKey] = useState(0)

  useEffect(() => {
    loadBatches()
  }, [])

  const loadBatches = async () => {
    try {
      const response = await axios.get(`${API_BASE_URL}/orders/batches`)
      setBatches(response.data)
      if (response.data.length > 0 && !selectedBatchId) {
        setSelectedBatchId(response.data[0].id)
      }
    } catch (error) {
      console.error('회차 목록 로드 실패:', error)
    }
  }

  const handleUploadSuccess = () => {
    loadBatches()
    setRefreshKey(prev => prev + 1)
  }

  return (
    <div className="container">
      <h1>WMS Lite 관리자</h1>
      
      <div className="card">
        <h2>다스존 설정</h2>
        <DasZoneSettings />
      </div>

      <div className="card">
        <h2>주문 업로드</h2>
        <OrderUpload onSuccess={handleUploadSuccess} />
      </div>

      {batches.length > 0 && (
        <>
          <div className="card select-batch">
            <h2>회차 선택</h2>
            <select 
              value={selectedBatchId || ''} 
              onChange={(e) => setSelectedBatchId(parseInt(e.target.value))}
            >
              {batches.map(batch => (
                <option key={batch.id} value={batch.id}>
                  {batch.name} {batch.is_active === 0 ? '(완료)' : ''}
                </option>
              ))}
            </select>
          </div>

          {selectedBatchId && (
            <>
              <div className="card">
                <h2>피킹 진행률</h2>
                <Progress batchId={selectedBatchId} key={refreshKey} />
              </div>

              <div className="card">
                <h2>피킹리스트</h2>
                <PickingList batchId={selectedBatchId} key={refreshKey} />
              </div>
            </>
          )}
        </>
      )}
    </div>
  )
}

export default App

