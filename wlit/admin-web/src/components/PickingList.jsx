import React, { useState, useEffect, useMemo } from 'react'
import axios from 'axios'

const API_BASE_URL = '/api'

function PickingList({ batchId }) {
  const [pickingList, setPickingList] = useState([])
  const [summaryList, setSummaryList] = useState([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')
  const [viewMode, setViewMode] = useState('detail') // 'detail' or 'summary'
  const [sortBy, setSortBy] = useState('location')
  const [sortOrder, setSortOrder] = useState('asc')
  const [searchText, setSearchText] = useState('') // 검색어
  const [filterLocation, setFilterLocation] = useState('') // 로케이션 필터
  const [filterDasZone, setFilterDasZone] = useState('') // 다스존 필터

  useEffect(() => {
    loadPickingList()
    loadSummaryList()
    const interval = setInterval(() => {
      loadPickingList()
      loadSummaryList()
    }, 5000) // 5초마다 갱신
    return () => clearInterval(interval)
  }, [batchId, sortBy, sortOrder])

  const loadPickingList = async () => {
    try {
      const response = await axios.get(`${API_BASE_URL}/picking/list/${batchId}`, {
        params: { sort_by: sortBy, order: sortOrder }
      })
      setPickingList(response.data)
      setError('')
    } catch (err) {
      setError(err.response?.data?.detail || '피킹리스트 로드 실패')
    } finally {
      setLoading(false)
    }
  }

  const loadSummaryList = async () => {
    try {
      const response = await axios.get(`${API_BASE_URL}/picking/summary/${batchId}`, {
        params: { sort_by: sortBy, order: sortOrder }
      })
      setSummaryList(response.data)
    } catch (err) {
      console.error('집계 리스트 로드 실패:', err)
    }
  }

  const handleSort = (column) => {
    if (sortBy === column) {
      setSortOrder(sortOrder === 'asc' ? 'desc' : 'asc')
    } else {
      setSortBy(column)
      setSortOrder('asc')
    }
  }

  const getSortIcon = (column) => {
    if (sortBy !== column) return '↕'
    return sortOrder === 'asc' ? '↑' : '↓'
  }

  // 필터링된 리스트
  const filteredPickingList = useMemo(() => {
    let filtered = [...pickingList]
    
    if (searchText) {
      const searchLower = searchText.toLowerCase()
      filtered = filtered.filter(item => 
        item.sku_barcode?.toLowerCase().includes(searchLower) ||
        item.product_name?.toLowerCase().includes(searchLower) ||
        item.option_name?.toLowerCase().includes(searchLower) ||
        item.location?.toLowerCase().includes(searchLower)
      )
    }
    
    if (filterLocation) {
      filtered = filtered.filter(item => item.location === filterLocation)
    }
    
    if (filterDasZone) {
      filtered = filtered.filter(item => item.das_zone === filterDasZone)
    }
    
    return filtered
  }, [pickingList, searchText, filterLocation, filterDasZone])

  const filteredSummaryList = useMemo(() => {
    let filtered = [...summaryList]
    
    if (searchText) {
      const searchLower = searchText.toLowerCase()
      filtered = filtered.filter(item => 
        item.sku_barcode?.toLowerCase().includes(searchLower) ||
        item.product_name?.toLowerCase().includes(searchLower) ||
        item.option_name?.toLowerCase().includes(searchLower) ||
        item.location?.toLowerCase().includes(searchLower)
      )
    }
    
    if (filterLocation) {
      filtered = filtered.filter(item => item.location === filterLocation)
    }
    
    return filtered
  }, [summaryList, searchText, filterLocation])

  // 고유값 추출 (필터용)
  const uniqueLocations = useMemo(() => {
    const locations = new Set(pickingList.map(item => item.location).filter(Boolean))
    return Array.from(locations).sort()
  }, [pickingList])

  const uniqueDasZones = useMemo(() => {
    const zones = new Set(pickingList.map(item => item.das_zone).filter(Boolean))
    return Array.from(zones).sort()
  }, [pickingList])

  // 상품명 줄임 처리
  const truncateProductName = (name, maxLength = 50) => {
    if (!name) return '-'
    if (name.length <= maxLength) return name
    return name.substring(0, maxLength) + '...'
  }

  if (loading) {
    return <div>로딩 중...</div>
  }

  if (error) {
    return <div className="error">{error}</div>
  }

  return (
    <div style={{ padding: '20px' }}>
      {/* 헤더 섹션 */}
      <div style={{ 
        marginBottom: '20px', 
        display: 'flex', 
        flexWrap: 'wrap',
        gap: '12px', 
        alignItems: 'center',
        padding: '16px',
        backgroundColor: '#f8f9fa',
        borderRadius: '8px',
        boxShadow: '0 2px 4px rgba(0,0,0,0.1)'
      }}>
        {/* 뷰 모드 선택 */}
        <div style={{ display: 'flex', gap: '8px' }}>
          <button
            onClick={() => {
              setViewMode('detail')
              setSearchText('')
              setFilterLocation('')
              setFilterDasZone('')
            }}
            style={{
              padding: '10px 20px',
              backgroundColor: viewMode === 'detail' ? '#007bff' : 'white',
              color: viewMode === 'detail' ? 'white' : '#333',
              border: '1px solid #007bff',
              borderRadius: '6px',
              cursor: 'pointer',
              fontWeight: '500',
              transition: 'all 0.2s'
            }}
            onMouseOver={(e) => {
              if (viewMode !== 'detail') {
                e.target.style.backgroundColor = '#e7f3ff'
              }
            }}
            onMouseOut={(e) => {
              if (viewMode !== 'detail') {
                e.target.style.backgroundColor = 'white'
              }
            }}
          >
            상세 리스트
          </button>
          <button
            onClick={() => {
              setViewMode('summary')
              setSearchText('')
              setFilterLocation('')
              setFilterDasZone('')
            }}
            style={{
              padding: '10px 20px',
              backgroundColor: viewMode === 'summary' ? '#007bff' : 'white',
              color: viewMode === 'summary' ? 'white' : '#333',
              border: '1px solid #007bff',
              borderRadius: '6px',
              cursor: 'pointer',
              fontWeight: '500',
              transition: 'all 0.2s'
            }}
            onMouseOver={(e) => {
              if (viewMode !== 'summary') {
                e.target.style.backgroundColor = '#e7f3ff'
              }
            }}
            onMouseOut={(e) => {
              if (viewMode !== 'summary') {
                e.target.style.backgroundColor = 'white'
              }
            }}
          >
            SKU별 집계
          </button>
        </div>

        {/* 검색 및 필터 */}
        <div style={{ display: 'flex', gap: '8px', flexWrap: 'wrap', flex: 1, minWidth: '300px' }}>
          <input
            type="text"
            placeholder="SKU바코드, 상품명, 옵션명 검색..."
            value={searchText}
            onChange={(e) => setSearchText(e.target.value)}
            style={{
              padding: '10px 12px',
              border: '1px solid #ddd',
              borderRadius: '6px',
              flex: 1,
              minWidth: '200px',
              fontSize: '14px'
            }}
          />
          {viewMode === 'detail' && (
            <>
              <select
                value={filterLocation}
                onChange={(e) => setFilterLocation(e.target.value)}
                style={{
                  padding: '10px 12px',
                  border: '1px solid #ddd',
                  borderRadius: '6px',
                  fontSize: '14px',
                  backgroundColor: 'white'
                }}
              >
                <option value="">전체 로케이션</option>
                {uniqueLocations.map(loc => (
                  <option key={loc} value={loc}>{loc}</option>
                ))}
              </select>
              <select
                value={filterDasZone}
                onChange={(e) => setFilterDasZone(e.target.value)}
                style={{
                  padding: '10px 12px',
                  border: '1px solid #ddd',
                  borderRadius: '6px',
                  fontSize: '14px',
                  backgroundColor: 'white'
                }}
              >
                <option value="">전체 다스존</option>
                {uniqueDasZones.map(zone => (
                  <option key={zone} value={zone}>{zone}</option>
                ))}
              </select>
            </>
          )}
        </div>

        {/* 결과 카운트 */}
        <div style={{ 
          padding: '8px 16px', 
          backgroundColor: 'white', 
          borderRadius: '6px',
          fontWeight: '500',
          color: '#666'
        }}>
          {viewMode === 'detail' 
            ? `총 ${filteredPickingList.length}개 항목`
            : `총 ${filteredSummaryList.length}개 SKU`
          }
        </div>
      </div>

      {viewMode === 'detail' ? (
        <div style={{ 
          overflowX: 'auto',
          backgroundColor: 'white',
          borderRadius: '8px',
          boxShadow: '0 2px 4px rgba(0,0,0,0.1)'
        }}>
          <table style={{ 
            width: '100%', 
            borderCollapse: 'collapse',
            fontSize: '14px'
          }}>
            <thead>
              <tr style={{ 
                backgroundColor: '#f8f9fa',
                borderBottom: '2px solid #dee2e6'
              }}>
                <th 
                  style={{ 
                    padding: '14px 12px', 
                    textAlign: 'left',
                    fontWeight: '600',
                    color: '#495057',
                    cursor: 'pointer',
                    userSelect: 'none'
                  }}
                  onClick={() => handleSort('location')}
                  onMouseOver={(e) => e.target.style.backgroundColor = '#e9ecef'}
                  onMouseOut={(e) => e.target.style.backgroundColor = '#f8f9fa'}
                >
                  로케이션 <span style={{ fontSize: '12px', color: '#6c757d' }}>{getSortIcon('location')}</span>
                </th>
                <th 
                  style={{ 
                    padding: '14px 12px', 
                    textAlign: 'left',
                    fontWeight: '600',
                    color: '#495057',
                    cursor: 'pointer',
                    userSelect: 'none'
                  }}
                  onClick={() => handleSort('sku_barcode')}
                  onMouseOver={(e) => e.target.style.backgroundColor = '#e9ecef'}
                  onMouseOut={(e) => e.target.style.backgroundColor = '#f8f9fa'}
                >
                  SKU바코드 <span style={{ fontSize: '12px', color: '#6c757d' }}>{getSortIcon('sku_barcode')}</span>
                </th>
                <th 
                  style={{ 
                    padding: '14px 12px', 
                    textAlign: 'left',
                    fontWeight: '600',
                    color: '#495057',
                    cursor: 'pointer',
                    userSelect: 'none',
                    minWidth: '200px'
                  }}
                  onClick={() => handleSort('product_name')}
                  onMouseOver={(e) => e.target.style.backgroundColor = '#e9ecef'}
                  onMouseOut={(e) => e.target.style.backgroundColor = '#f8f9fa'}
                >
                  상품명 <span style={{ fontSize: '12px', color: '#6c757d' }}>{getSortIcon('product_name')}</span>
                </th>
                <th style={{ 
                  padding: '14px 12px', 
                  textAlign: 'left',
                  fontWeight: '600',
                  color: '#495057',
                  minWidth: '120px'
                }}>
                  옵션명
                </th>
                <th 
                  style={{ 
                    padding: '14px 12px', 
                    textAlign: 'right',
                    fontWeight: '600',
                    color: '#495057',
                    cursor: 'pointer',
                    userSelect: 'none'
                  }}
                  onClick={() => handleSort('quantity')}
                  onMouseOver={(e) => e.target.style.backgroundColor = '#e9ecef'}
                  onMouseOut={(e) => e.target.style.backgroundColor = '#f8f9fa'}
                >
                  수량 <span style={{ fontSize: '12px', color: '#6c757d' }}>{getSortIcon('quantity')}</span>
                </th>
                <th style={{ 
                  padding: '14px 12px', 
                  textAlign: 'right',
                  fontWeight: '600',
                  color: '#495057'
                }}>
                  남은 수량
                </th>
                <th 
                  style={{ 
                    padding: '14px 12px', 
                    textAlign: 'left',
                    fontWeight: '600',
                    color: '#495057',
                    cursor: 'pointer',
                    userSelect: 'none'
                  }}
                  onClick={() => handleSort('das_zone')}
                  onMouseOver={(e) => e.target.style.backgroundColor = '#e9ecef'}
                  onMouseOut={(e) => e.target.style.backgroundColor = '#f8f9fa'}
                >
                  다스존 <span style={{ fontSize: '12px', color: '#6c757d' }}>{getSortIcon('das_zone')}</span>
                </th>
              </tr>
            </thead>
            <tbody>
              {filteredPickingList.map((item, index) => (
                <tr 
                  key={item.id}
                  style={{
                    backgroundColor: index % 2 === 0 ? 'white' : '#f8f9fa',
                    borderBottom: '1px solid #dee2e6',
                    transition: 'background-color 0.2s'
                  }}
                  onMouseOver={(e) => {
                    if (item.remaining_quantity === 0) {
                      e.currentTarget.style.backgroundColor = '#d1e7dd'
                    } else {
                      e.currentTarget.style.backgroundColor = '#e7f3ff'
                    }
                  }}
                  onMouseOut={(e) => {
                    e.currentTarget.style.backgroundColor = index % 2 === 0 ? 'white' : '#f8f9fa'
                  }}
                >
                  <td style={{ 
                    padding: '12px', 
                    fontWeight: '500',
                    color: '#212529'
                  }}>
                    {item.location}
                  </td>
                  <td style={{ 
                    padding: '12px',
                    fontFamily: 'monospace',
                    fontSize: '13px',
                    color: '#495057'
                  }}>
                    {item.sku_barcode}
                  </td>
                  <td style={{ 
                    padding: '12px',
                    maxWidth: '300px',
                    overflow: 'hidden',
                    textOverflow: 'ellipsis',
                    whiteSpace: 'nowrap'
                  }} title={item.product_name}>
                    {truncateProductName(item.product_name, 50)}
                  </td>
                  <td style={{ 
                    padding: '12px',
                    fontWeight: '500',
                    color: item.option_name ? '#007bff' : '#6c757d',
                    fontStyle: item.option_name ? 'normal' : 'italic'
                  }}>
                    {item.option_name || '-'}
                  </td>
                  <td style={{ 
                    padding: '12px', 
                    textAlign: 'right',
                    fontWeight: '500',
                    color: '#212529'
                  }}>
                    {item.quantity}
                  </td>
                  <td style={{ 
                    padding: '12px', 
                    textAlign: 'right'
                  }}>
                    <span style={{
                      padding: '4px 8px',
                      borderRadius: '4px',
                      fontWeight: '600',
                      backgroundColor: item.remaining_quantity === 0 ? '#d4edda' : '#f8d7da',
                      color: item.remaining_quantity === 0 ? '#155724' : '#721c24'
                    }}>
                      {item.remaining_quantity}
                    </span>
                  </td>
                  <td style={{ 
                    padding: '12px',
                    fontWeight: '600',
                    color: '#007bff'
                  }}>
                    {item.das_zone}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
          {filteredPickingList.length === 0 && (
            <div style={{ 
              textAlign: 'center', 
              padding: '40px 20px', 
              color: '#6c757d',
              fontSize: '16px'
            }}>
              {pickingList.length === 0 
                ? '피킹리스트가 없습니다.' 
                : '검색 결과가 없습니다.'}
            </div>
          )}
        </div>
      ) : (
        <div style={{ 
          overflowX: 'auto',
          backgroundColor: 'white',
          borderRadius: '8px',
          boxShadow: '0 2px 4px rgba(0,0,0,0.1)'
        }}>
          <div style={{ 
            marginBottom: '16px', 
            padding: '16px', 
            backgroundColor: '#e7f3ff', 
            borderRadius: '8px',
            borderLeft: '4px solid #007bff'
          }}>
            <strong style={{ color: '#004085' }}>SKU별 집계:</strong> 
            <span style={{ color: '#004085', marginLeft: '8px' }}>
              같은 SKU의 총 수량을 보여줍니다. 전체 피킹 시 필요한 총 개수를 확인할 수 있습니다.
            </span>
          </div>
          <table style={{ 
            width: '100%', 
            borderCollapse: 'collapse',
            fontSize: '14px'
          }}>
            <thead>
              <tr style={{ 
                backgroundColor: '#f8f9fa',
                borderBottom: '2px solid #dee2e6'
              }}>
                <th 
                  style={{ 
                    padding: '14px 12px', 
                    textAlign: 'left',
                    fontWeight: '600',
                    color: '#495057',
                    cursor: 'pointer',
                    userSelect: 'none'
                  }}
                  onClick={() => handleSort('location')}
                  onMouseOver={(e) => e.target.style.backgroundColor = '#e9ecef'}
                  onMouseOut={(e) => e.target.style.backgroundColor = '#f8f9fa'}
                >
                  로케이션 <span style={{ fontSize: '12px', color: '#6c757d' }}>{getSortIcon('location')}</span>
                </th>
                <th 
                  style={{ 
                    padding: '14px 12px', 
                    textAlign: 'left',
                    fontWeight: '600',
                    color: '#495057',
                    cursor: 'pointer',
                    userSelect: 'none'
                  }}
                  onClick={() => handleSort('sku_barcode')}
                  onMouseOver={(e) => e.target.style.backgroundColor = '#e9ecef'}
                  onMouseOut={(e) => e.target.style.backgroundColor = '#f8f9fa'}
                >
                  SKU바코드 <span style={{ fontSize: '12px', color: '#6c757d' }}>{getSortIcon('sku_barcode')}</span>
                </th>
                <th 
                  style={{ 
                    padding: '14px 12px', 
                    textAlign: 'left',
                    fontWeight: '600',
                    color: '#495057',
                    cursor: 'pointer',
                    userSelect: 'none',
                    minWidth: '200px'
                  }}
                  onClick={() => handleSort('product_name')}
                  onMouseOver={(e) => e.target.style.backgroundColor = '#e9ecef'}
                  onMouseOut={(e) => e.target.style.backgroundColor = '#f8f9fa'}
                >
                  상품명 <span style={{ fontSize: '12px', color: '#6c757d' }}>{getSortIcon('product_name')}</span>
                </th>
                <th style={{ 
                  padding: '14px 12px', 
                  textAlign: 'left',
                  fontWeight: '600',
                  color: '#495057',
                  minWidth: '120px'
                }}>
                  옵션명
                </th>
                <th 
                  style={{ 
                    padding: '14px 12px', 
                    textAlign: 'right',
                    fontWeight: '600',
                    color: '#495057',
                    cursor: 'pointer',
                    userSelect: 'none'
                  }}
                  onClick={() => handleSort('total_quantity')}
                  onMouseOver={(e) => e.target.style.backgroundColor = '#e9ecef'}
                  onMouseOut={(e) => e.target.style.backgroundColor = '#f8f9fa'}
                >
                  총 수량 <span style={{ fontSize: '12px', color: '#6c757d' }}>{getSortIcon('total_quantity')}</span>
                </th>
                <th style={{ 
                  padding: '14px 12px', 
                  textAlign: 'right',
                  fontWeight: '600',
                  color: '#495057'
                }}>
                  남은 수량
                </th>
              </tr>
            </thead>
            <tbody>
              {filteredSummaryList.map((item, index) => (
                <tr 
                  key={`${item.location}-${item.sku_barcode}-${index}`}
                  style={{
                    backgroundColor: index % 2 === 0 ? 'white' : '#f8f9fa',
                    borderBottom: '1px solid #dee2e6',
                    transition: 'background-color 0.2s'
                  }}
                  onMouseOver={(e) => {
                    if (item.total_remaining_quantity === 0) {
                      e.currentTarget.style.backgroundColor = '#d1e7dd'
                    } else {
                      e.currentTarget.style.backgroundColor = '#e7f3ff'
                    }
                  }}
                  onMouseOut={(e) => {
                    e.currentTarget.style.backgroundColor = index % 2 === 0 ? 'white' : '#f8f9fa'
                  }}
                >
                  <td style={{ 
                    padding: '12px', 
                    fontWeight: '500',
                    color: '#212529'
                  }}>
                    {item.location}
                  </td>
                  <td style={{ 
                    padding: '12px',
                    fontFamily: 'monospace',
                    fontSize: '13px',
                    color: '#495057'
                  }}>
                    {item.sku_barcode}
                  </td>
                  <td style={{ 
                    padding: '12px',
                    maxWidth: '300px',
                    overflow: 'hidden',
                    textOverflow: 'ellipsis',
                    whiteSpace: 'nowrap'
                  }} title={item.product_name}>
                    {truncateProductName(item.product_name, 50)}
                  </td>
                  <td style={{ 
                    padding: '12px',
                    fontWeight: '500',
                    color: item.option_name ? '#007bff' : '#6c757d',
                    fontStyle: item.option_name ? 'normal' : 'italic'
                  }}>
                    {item.option_name || '-'}
                  </td>
                  <td style={{ 
                    padding: '12px', 
                    textAlign: 'right',
                    fontWeight: '600',
                    color: '#007bff',
                    fontSize: '16px'
                  }}>
                    {item.total_quantity}
                  </td>
                  <td style={{ 
                    padding: '12px', 
                    textAlign: 'right'
                  }}>
                    <span style={{
                      padding: '4px 8px',
                      borderRadius: '4px',
                      fontWeight: '600',
                      backgroundColor: item.total_remaining_quantity === 0 ? '#d4edda' : '#f8d7da',
                      color: item.total_remaining_quantity === 0 ? '#155724' : '#721c24'
                    }}>
                      {item.total_remaining_quantity}
                    </span>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
          {filteredSummaryList.length === 0 && (
            <div style={{ 
              textAlign: 'center', 
              padding: '40px 20px', 
              color: '#6c757d',
              fontSize: '16px'
            }}>
              {summaryList.length === 0 
                ? '집계 데이터가 없습니다.' 
                : '검색 결과가 없습니다.'}
            </div>
          )}
        </div>
      )}
    </div>
  )
}

export default PickingList

