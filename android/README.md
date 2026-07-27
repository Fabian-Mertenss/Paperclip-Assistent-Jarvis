# Assistant — Android skeleton

Kotlin + Jetpack Compose chat client. Message list, text input, send button,
loading indicator, and error display over a Retrofit call to the backend's
`POST /chat`.

## Structure

```
app/src/main/java/com/lusortipse/assistant/
  MainActivity.kt
  ui/theme/Theme.kt              Material3 theme wrapper
  chat/
    ChatScreen.kt                Compose UI (message list, input bar, snackbar errors)
    ChatViewModel.kt             State + send-message flow, loading/error handling
    ChatUiState.kt                UI state data class
    model/ChatModels.kt          ChatRequest / ChatResponse / ChatMessage
    network/ChatApiService.kt    Retrofit interface (POST /chat)
    network/NetworkModule.kt     Retrofit/OkHttp client (manual DI, no Hilt yet)
```

## Backend contract

Matches `backend/app/schemas.py` (LUS-4, FastAPI/Pydantic — field names are
snake_case on the wire):

```
POST /chat
Request:  { "message": "string", "conversation_id": "string | null" }
Response: { "conversation_id": "string", "reply": "string" }
```

Omit `conversation_id` to start a new conversation; the client stores whatever
the server returns and sends it back on the next call so the backend can
replay full history to Claude. Errors come back as FastAPI's standard
`{"detail": "..."}` with 404 (unknown conversation_id), 500, or 502 (Claude
API error) — see `backend/README.md`.

## Running against a local backend on the emulator

The Android emulator can't reach `localhost` on your dev machine directly;
`10.0.2.2` is the emulator's alias for the host loopback. That's the default
in `app/build.gradle.kts`, matching the backend's default `uvicorn --port 8000`:

```kotlin
buildConfigField("String", "CHAT_BASE_URL", "\"http://10.0.2.2:8000/\"")
```

`network_security_config.xml` allows plaintext HTTP to `10.0.2.2` and
`localhost` only — tighten this once the backend has a real HTTPS/Tailscale
address.

For a physical device or a Tailscale-reachable backend, change
`CHAT_BASE_URL` to that host's address (and add it to the network security
config's allow-list if it's still plain HTTP).

## Build & run

This skeleton doesn't include committed Gradle wrapper binaries yet (`gradlew`,
`gradlew.bat`, `gradle-wrapper.jar` — the jar is a binary this environment
can't fetch without network access). CI's Android job (`.github/workflows/ci.yml`)
looks for `android/gradlew` and no-ops until it exists.

To finish bootstrapping locally (needs network access once):

```bash
cd android
gradle wrapper --gradle-version 8.7   # generates gradlew, gradlew.bat, gradle-wrapper.jar
git add gradlew gradlew.bat gradle/wrapper/gradle-wrapper.jar
```

Or open `android/` in Android Studio, which generates/syncs the wrapper
automatically on first open.

Then: with an emulator running and the backend up on port 8000 —

```bash
./gradlew :app:installDebug
```

or run from Android Studio. `./gradlew :app:assembleDebug` just builds the APK.

## Known gaps (not in scope for this skeleton)

- Gradle wrapper binaries not committed (see above) — CI Android job is a
  no-op until someone runs `gradle wrapper` once and commits it.
- No conversation persistence across app restarts (conversation_id is only
  held in memory by the ViewModel).
- No retry/backoff on failed sends.
- No Hilt/DI graph — `NetworkModule` is a plain singleton object.
- No unit/instrumented tests yet.
