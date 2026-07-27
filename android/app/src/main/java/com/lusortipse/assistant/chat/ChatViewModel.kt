package com.lusortipse.assistant.chat

import androidx.lifecycle.ViewModel
import androidx.lifecycle.viewModelScope
import com.lusortipse.assistant.chat.model.ChatMessage
import com.lusortipse.assistant.chat.model.ChatRequest
import com.lusortipse.assistant.chat.network.ChatApiService
import com.lusortipse.assistant.chat.network.NetworkModule
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.flow.update
import kotlinx.coroutines.launch
import retrofit2.HttpException
import java.io.IOException

class ChatViewModel(
    private val api: ChatApiService = NetworkModule.chatApi
) : ViewModel() {

    private val _uiState = MutableStateFlow(ChatUiState())
    val uiState: StateFlow<ChatUiState> = _uiState

    private var conversationId: String? = null

    fun onInputChange(newInput: String) {
        _uiState.update { it.copy(input = newInput) }
    }

    fun sendMessage() {
        val text = _uiState.value.input.trim()
        if (text.isEmpty() || _uiState.value.isSending) return

        val userMessage = ChatMessage(text = text, isUser = true)
        _uiState.update {
            it.copy(
                messages = it.messages + userMessage,
                input = "",
                isSending = true,
                errorMessage = null
            )
        }

        viewModelScope.launch {
            try {
                val response = api.sendMessage(ChatRequest(message = text, conversationId = conversationId))
                conversationId = response.conversationId
                _uiState.update {
                    it.copy(
                        messages = it.messages + ChatMessage(text = response.reply, isUser = false),
                        isSending = false
                    )
                }
            } catch (e: IOException) {
                _uiState.update { it.copy(isSending = false, errorMessage = "Can't reach server. Check your connection and try again.") }
            } catch (e: HttpException) {
                val message = if (e.code() == 502) "Assistant is temporarily unavailable. Try again." else "Server error (${e.code()})."
                _uiState.update { it.copy(isSending = false, errorMessage = message) }
            } catch (e: Exception) {
                _uiState.update { it.copy(isSending = false, errorMessage = "Something went wrong: ${e.message ?: "unknown error"}") }
            }
        }
    }

    fun dismissError() {
        _uiState.update { it.copy(errorMessage = null) }
    }
}
