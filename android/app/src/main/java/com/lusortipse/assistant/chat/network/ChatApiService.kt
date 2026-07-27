package com.lusortipse.assistant.chat.network

import com.lusortipse.assistant.chat.model.ChatRequest
import com.lusortipse.assistant.chat.model.ChatResponse
import retrofit2.http.Body
import retrofit2.http.POST

interface ChatApiService {
    @POST("chat")
    suspend fun sendMessage(@Body request: ChatRequest): ChatResponse
}
