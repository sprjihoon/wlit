package com.wmslite.app.model

data class ScanRequest(
    val workerName: String,
    val location: String,
    val skuBarcode: String,
    val batchId: Int
)

