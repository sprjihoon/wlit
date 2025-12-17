package com.wmslite.app.model

data class ScanResponse(
    val success: Boolean,
    val message: String,
    val dasZone: String? = null,
    val currentCount: Int? = null,
    val totalCount: Int? = null,
    val isProductCompleted: Boolean = false,
    val isAllCompleted: Boolean = false
)

