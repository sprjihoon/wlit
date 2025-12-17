package com.wmslite.app.adapter

import android.view.LayoutInflater
import android.view.View
import android.view.ViewGroup
import android.widget.TextView
import androidx.core.content.ContextCompat
import androidx.recyclerview.widget.DiffUtil
import androidx.recyclerview.widget.ListAdapter
import androidx.recyclerview.widget.RecyclerView
import com.wmslite.app.R
import com.wmslite.app.model.PickingListItem

class PickingListAdapter(
    private val onItemClick: (PickingListItem) -> Unit
) : ListAdapter<PickingListItem, PickingListAdapter.ViewHolder>(DiffCallback()) {

    override fun onCreateViewHolder(parent: ViewGroup, viewType: Int): ViewHolder {
        val view = LayoutInflater.from(parent.context)
            .inflate(R.layout.item_picking_list, parent, false)
        return ViewHolder(view)
    }

    override fun onBindViewHolder(holder: ViewHolder, position: Int) {
        holder.bind(getItem(position), onItemClick)
    }

    class ViewHolder(itemView: View) : RecyclerView.ViewHolder(itemView) {
        private val locationText: TextView = itemView.findViewById(R.id.locationText)
        private val skuBarcodeText: TextView = itemView.findViewById(R.id.skuBarcodeText)
        private val productNameText: TextView = itemView.findViewById(R.id.productNameText)
        private val optionNameText: TextView = itemView.findViewById(R.id.optionNameText)
        private val quantityText: TextView = itemView.findViewById(R.id.quantityText)
        private val remainingQuantityText: TextView = itemView.findViewById(R.id.remainingQuantityText)
        private val dasZoneText: TextView = itemView.findViewById(R.id.dasZoneText)

        fun bind(item: PickingListItem, onItemClick: (PickingListItem) -> Unit) {
            locationText.text = item.location
            skuBarcodeText.text = item.skuBarcode
            productNameText.text = item.productName
            optionNameText.text = item.optionName ?: "-"
            quantityText.text = "수량: ${item.quantity}"
            remainingQuantityText.text = "남은: ${item.remainingQuantity}"
            dasZoneText.text = item.dasZone

            // 완료된 항목은 회색으로 표시
            val isCompleted = item.remainingQuantity == 0
            val bgColor = if (isCompleted) {
                ContextCompat.getColor(itemView.context, android.R.color.darker_gray)
            } else {
                ContextCompat.getColor(itemView.context, android.R.color.white)
            }
            itemView.setBackgroundColor(bgColor)

            // 남은 수량 색상
            val remainingColor = if (isCompleted) {
                ContextCompat.getColor(itemView.context, android.R.color.holo_green_dark)
            } else {
                ContextCompat.getColor(itemView.context, android.R.color.holo_red_dark)
            }
            remainingQuantityText.setTextColor(remainingColor)

            // 클릭 이벤트
            itemView.setOnClickListener {
                if (!isCompleted) {
                    onItemClick(item)
                }
            }
        }
    }

    class DiffCallback : DiffUtil.ItemCallback<PickingListItem>() {
        override fun areItemsTheSame(oldItem: PickingListItem, newItem: PickingListItem): Boolean {
            return oldItem.id == newItem.id
        }

        override fun areContentsTheSame(oldItem: PickingListItem, newItem: PickingListItem): Boolean {
            return oldItem == newItem
        }
    }
}
