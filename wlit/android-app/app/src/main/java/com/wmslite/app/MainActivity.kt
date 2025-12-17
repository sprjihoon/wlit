package com.wmslite.app

import android.os.Bundle
import android.widget.Toast
import androidx.appcompat.app.AlertDialog
import androidx.appcompat.app.AppCompatActivity
import androidx.lifecycle.lifecycleScope
import androidx.recyclerview.widget.LinearLayoutManager
import com.google.zxing.integration.android.IntentIntegrator
import com.wmslite.app.adapter.PickingListAdapter
import com.wmslite.app.api.ApiService
import com.wmslite.app.databinding.ActivityMainBinding
import com.wmslite.app.model.PickingListItem
import com.wmslite.app.model.ScanRequest
import com.wmslite.app.model.ScanResponse
import kotlinx.coroutines.launch

class MainActivity : AppCompatActivity() {
    private lateinit var binding: ActivityMainBinding
    private lateinit var adapter: PickingListAdapter
    private var currentBatchId: Int? = null
    private var currentLocation: String? = null
    private var workerName: String = "작업자1"

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        binding = ActivityMainBinding.inflate(layoutInflater)
        setContentView(binding.root)

        // 초기 상태 설정
        binding.batchNameText.text = "회차 로딩 중..."
        binding.statusText.text = "초기화 중..."
        binding.currentLocationText.text = "현재 로케이션: 선택 안됨"
        binding.dasZoneText.text = "다스존: -"
        
        setupRecyclerView()
        setupButtons()
        
        // 약간의 지연 후 로드 (UI가 완전히 렌더링된 후)
        lifecycleScope.launch {
            kotlinx.coroutines.delay(500)
            loadBatches()
        }
    }

    private fun setupRecyclerView() {
        adapter = PickingListAdapter { item ->
            // 피킹리스트 항목 클릭 시 해당 로케이션으로 설정
            if (item.remainingQuantity > 0) {
                currentLocation = item.location
                binding.currentLocationText.text = "현재 로케이션: ${item.location}"
                binding.statusText.text = "로케이션 설정됨: ${item.location}"
                binding.statusText.setTextColor(getColor(android.R.color.holo_blue_dark))
                Toast.makeText(this, "로케이션 설정: ${item.location}", Toast.LENGTH_SHORT).show()
            } else {
                Toast.makeText(this, "이 항목은 이미 완료되었습니다.", Toast.LENGTH_SHORT).show()
            }
        }
        binding.pickingListRecyclerView.layoutManager = LinearLayoutManager(this)
        binding.pickingListRecyclerView.adapter = adapter
    }

    private fun setupButtons() {
        // 작업자 이름 저장
        binding.saveWorkerButton.setOnClickListener {
            val name = binding.workerNameEditText.text.toString().trim()
            if (name.isNotEmpty()) {
                workerName = name
                Toast.makeText(this, "작업자 이름 저장: $workerName", Toast.LENGTH_SHORT).show()
            } else {
                Toast.makeText(this, "작업자 이름을 입력해주세요.", Toast.LENGTH_SHORT).show()
            }
        }

        // 바코드 스캔
        binding.scanButton.setOnClickListener {
            if (currentBatchId == null) {
                showErrorDialog("회차를 먼저 선택해주세요.")
                return@setOnClickListener
            }
            if (currentLocation == null) {
                showErrorDialog("피킹리스트에서 로케이션을 선택해주세요.")
                return@setOnClickListener
            }
            if (workerName.isEmpty()) {
                showErrorDialog("작업자 이름을 입력해주세요.")
                return@setOnClickListener
            }
            startBarcodeScan()
        }

        // 새로고침
        binding.refreshButton.setOnClickListener {
            if (currentBatchId != null) {
                loadPickingList(currentBatchId!!)
                binding.statusText.text = "피킹리스트 새로고침 중..."
                binding.statusText.setTextColor(getColor(android.R.color.holo_blue_dark))
            } else {
                loadBatches()
            }
        }
    }

    private fun showErrorDialog(message: String) {
        AlertDialog.Builder(this)
            .setTitle("오류")
            .setMessage(message)
            .setPositiveButton("확인", null)
            .show()
    }

    private fun loadBatches() {
        lifecycleScope.launch {
            try {
                binding.statusText.text = "회차 로딩 중..."
                binding.statusText.setTextColor(getColor(android.R.color.holo_blue_dark))
                
                val batches = ApiService.getBatches()
                
                if (batches.isNotEmpty()) {
                    // 가장 최근 활성 회차 선택
                    val activeBatch = batches.find { it.isActive == 1 } ?: batches.first()
                    currentBatchId = activeBatch.id
                    binding.batchNameText.text = "회차: ${activeBatch.name}"
                    binding.statusText.text = "회차 로드 완료"
                    binding.statusText.setTextColor(getColor(android.R.color.holo_green_dark))
                    loadPickingList(activeBatch.id)
                } else {
                    binding.batchNameText.text = "등록된 회차가 없습니다."
                    binding.statusText.text = "주문을 먼저 업로드해주세요."
                    binding.statusText.setTextColor(getColor(android.R.color.holo_red_dark))
                    
                    // 빈 리스트 표시
                    adapter.submitList(emptyList())
                }
            } catch (e: Exception) {
                val errorMessage = when {
                    e.message?.contains("Unable to resolve host") == true -> 
                        "서버에 연결할 수 없습니다. 서버 주소를 확인하세요."
                    e.message?.contains("timeout") == true -> 
                        "서버 응답 시간 초과. 서버가 실행 중인지 확인하세요."
                    e.message?.contains("Connection refused") == true -> 
                        "서버 연결 거부. 백엔드 서버가 실행 중인지 확인하세요."
                    else -> "회차 로드 실패: ${e.message}"
                }
                
                binding.batchNameText.text = "회차 로드 실패"
                binding.statusText.text = errorMessage
                binding.statusText.setTextColor(getColor(android.R.color.holo_red_dark))
                
                // 빈 리스트 표시
                adapter.submitList(emptyList())
                
                AlertDialog.Builder(this@MainActivity)
                    .setTitle("연결 오류")
                    .setMessage("$errorMessage\n\n서버 주소: ${ApiService.getBaseUrl()}\n\n확인 사항:\n1. 백엔드 서버가 실행 중인가요?\n2. 서버 주소가 올바른가요?\n3. 같은 네트워크에 연결되어 있나요?")
                    .setPositiveButton("확인", null)
                    .show()
            }
        }
    }

    private fun loadPickingList(batchId: Int) {
        lifecycleScope.launch {
            try {
                binding.statusText.text = "피킹리스트 로딩 중..."
                binding.statusText.setTextColor(getColor(android.R.color.holo_blue_dark))
                
                val pickingList = ApiService.getPickingList(batchId)
                adapter.submitList(pickingList)
                
                val completedCount = pickingList.count { it.remainingQuantity == 0 }
                val totalCount = pickingList.size
                
                binding.statusText.text = "피킹리스트 로드 완료 ($completedCount/$totalCount 완료)"
                binding.statusText.setTextColor(getColor(android.R.color.holo_green_dark))
                
                // 모든 항목 완료 확인
                if (pickingList.all { it.remainingQuantity == 0 }) {
                    binding.dasZoneText.text = "모든 다스존 피킹 완료"
                    binding.dasZoneText.setTextColor(getColor(android.R.color.holo_green_dark))
                } else if (pickingList.isEmpty()) {
                    binding.statusText.text = "피킹리스트가 비어있습니다."
                    binding.statusText.setTextColor(getColor(android.R.color.holo_orange_dark))
                }
            } catch (e: Exception) {
                val errorMessage = when {
                    e.message?.contains("Unable to resolve host") == true -> 
                        "서버에 연결할 수 없습니다."
                    e.message?.contains("timeout") == true -> 
                        "서버 응답 시간 초과."
                    e.message?.contains("Connection refused") == true -> 
                        "서버 연결 거부."
                    else -> "피킹리스트 로드 실패: ${e.message}"
                }
                
                binding.statusText.text = errorMessage
                binding.statusText.setTextColor(getColor(android.R.color.holo_red_dark))
                
                // 빈 리스트 표시
                adapter.submitList(emptyList())
                
                Toast.makeText(this@MainActivity, errorMessage, Toast.LENGTH_LONG).show()
            }
        }
    }

    private fun startBarcodeScan() {
        val integrator = IntentIntegrator(this)
        integrator.setDesiredBarcodeFormats(IntentIntegrator.ALL_CODE_TYPES)
        integrator.setPrompt("바코드를 스캔하세요")
        integrator.setCameraId(0)
        integrator.setBeepEnabled(true)
        integrator.setBarcodeImageEnabled(false)
        integrator.setOrientationLocked(false)
        integrator.initiateScan()
    }

    override fun onActivityResult(requestCode: Int, resultCode: Int, data: android.content.Intent?) {
        val result = IntentIntegrator.parseActivityResult(requestCode, resultCode, data)
        if (result != null) {
            if (result.contents == null) {
                Toast.makeText(this, "스캔 취소", Toast.LENGTH_SHORT).show()
            } else {
                handleBarcodeScan(result.contents)
            }
        } else {
            super.onActivityResult(requestCode, resultCode, data)
        }
    }

    private fun handleBarcodeScan(skuBarcode: String) {
        if (currentBatchId == null || currentLocation == null) {
            return
        }

        binding.statusText.text = "스캔 처리 중..."
        binding.statusText.setTextColor(getColor(android.R.color.holo_blue_dark))

        lifecycleScope.launch {
            try {
                val request = ScanRequest(
                    workerName = workerName,
                    location = currentLocation!!,
                    skuBarcode = skuBarcode,
                    batchId = currentBatchId!!
                )
                val response = ApiService.scanProduct(request)
                handleScanResponse(response, skuBarcode)
            } catch (e: Exception) {
                val errorMessage = e.message ?: "스캔 실패"
                binding.statusText.text = errorMessage
                binding.statusText.setTextColor(getColor(android.R.color.holo_red_dark))
                
                AlertDialog.Builder(this@MainActivity)
                    .setTitle("스캔 실패")
                    .setMessage(errorMessage)
                    .setPositiveButton("확인", null)
                    .show()
            }
        }
    }

    private fun handleScanResponse(response: ScanResponse, skuBarcode: String) {
        if (response.success) {
            // 성공 메시지 표시
            binding.statusText.text = "스캔 성공: $skuBarcode"
            binding.statusText.setTextColor(getColor(android.R.color.holo_green_dark))
            
            // 다스존 안내 표시
            if (response.dasZone != null && response.currentCount != null && response.totalCount != null) {
                binding.dasZoneText.text = "${response.dasZone} (${response.currentCount}/${response.totalCount})"
                binding.dasZoneText.setTextColor(getColor(android.R.color.holo_blue_dark))
            }
            
            // 상품 완료 또는 전체 완료 메시지
            if (response.isAllCompleted) {
                binding.dasZoneText.text = "🎉 모든 다스존 피킹 완료"
                binding.dasZoneText.setTextColor(getColor(android.R.color.holo_green_dark))
                binding.statusText.text = "모든 다스존 피킹이 완료되었습니다!"
                
                AlertDialog.Builder(this)
                    .setTitle("완료")
                    .setMessage("모든 다스존 피킹이 완료되었습니다!")
                    .setPositiveButton("확인", null)
                    .show()
            } else if (response.isProductCompleted) {
                binding.dasZoneText.text = "✅ 이 상품 피킹 완료"
                binding.dasZoneText.setTextColor(getColor(android.R.color.holo_green_dark))
                binding.statusText.text = "이 상품의 피킹이 완료되었습니다."
                
                Toast.makeText(this, "이 상품 피킹 완료", Toast.LENGTH_LONG).show()
            }
            
            // 피킹리스트 새로고침
            if (currentBatchId != null) {
                loadPickingList(currentBatchId!!)
            }
        } else {
            binding.statusText.text = response.message
            binding.statusText.setTextColor(getColor(android.R.color.holo_red_dark))
        }
    }
}
