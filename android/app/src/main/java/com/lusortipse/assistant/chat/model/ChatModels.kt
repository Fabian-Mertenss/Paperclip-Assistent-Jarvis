package com.lusortipse.assistant.chat.model

import com.google.gson.annotations.SerializedName
import java.util.UUID

/**
 * Request/response shape for POST /chat, matching backend/app/schemas.py (LUS-4).
 * Field names are snake_case on the wire (FastAPI/Pydantic default).
 */
data class ChatRequest(
    val message: String,
    @SerializedName("conversation_id") val conversationId: String? = null
)

data class ChatResponse(
    @SerializedName("conversation_id") val conversationId: String,
    val reply: String
)

data class ChatMessage(
    val id: String = UUID.randomUUID().toString(),
    val text: String,
    val isUser: Boolean
)
