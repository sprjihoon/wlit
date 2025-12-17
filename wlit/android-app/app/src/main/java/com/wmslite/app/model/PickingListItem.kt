package com.wmslite.app.model

data class PickingListItem(
    val id: Int,
    val location: String,
    val skuBarcode: String,
    val productName: String,
    val optionName: String? = null,
    val quantity: Int,
    val remainingQuantity: Int,
    val dasZone: String
)

