# Chat Endpoint Documentation

## Endpoint: `/api/chat/`

### Description
Este endpoint recibe mensajes de chat, valida la autenticación de Firebase, y reenvía las solicitudes a una API externa de chat.

### Method
`POST`

### Headers
```
Authorization: Bearer <firebase_id_token>
Content-Type: application/json
```

### Request Body
```json
{
  "sessionId": "string",
  "message": "string"
}
```

#### Parameters:
- **sessionId** (string, required): Identificador de la sesión de chat
- **message** (string, required): Mensaje del usuario

### Response

#### Success Response (200 OK)
```json
{
  "success": true,
  "data": {
    "output": "Respuesta del chatbot..."
  },
  "message": "Mensaje procesado exitosamente"
}
```

#### Error Responses

**401 Unauthorized - Token no proporcionado**
```json
{
  "success": false,
  "message": "Token de autenticación no proporcionado",
  "errors": ["El header Authorization con formato 'Bearer <token>' es requerido"]
}
```

**401 Unauthorized - Token inválido**
```json
{
  "success": false,
  "message": "Autenticación fallida",
  "errors": ["Token inválido"]
}
```

**400 Bad Request - Datos faltantes**
```json
{
  "success": false,
  "message": "Datos inválidos",
  "errors": ["El campo 'sessionId' es requerido"]
}
```

**502 Bad Gateway - Error del servicio de chat**
```json
{
  "success": false,
  "message": "Error al comunicarse con el servicio de chat",
  "errors": ["Error del servicio de chat: 500 - ..."]
}
```

**504 Gateway Timeout**
```json
{
  "success": false,
  "message": "Tiempo de espera agotado",
  "errors": ["El servicio de chat no respondió a tiempo"]
}
```

### Configuration

Asegúrate de configurar las siguientes variables de entorno en tu archivo `.env`:

```bash
# Chat API Configuration
CHAT_API_URL=https://api.example.com/chat
CHAT_API_KEY=your-chat-api-key-here
```

### Example Usage

#### Using cURL
```bash
curl -X POST http://localhost:8000/api/chat/ \
  -H "Authorization: Bearer eyJhbGciOiJSUzI1NiIsImtpZCI6..." \
  -H "Content-Type: application/json" \
  -d '{
    "sessionId": "session-123",
    "message": "Hola, ¿cómo estás?"
  }'
```

#### Using Python (requests)
```python
import requests

url = "http://localhost:8000/api/chat/"
headers = {
    "Authorization": "Bearer eyJhbGciOiJSUzI1NiIsImtpZCI6...",
    "Content-Type": "application/json"
}
data = {
    "sessionId": "session-123",
    "message": "Hola, ¿cómo estás?"
}

response = requests.post(url, json=data, headers=headers)
print(response.json())
```

#### Using JavaScript (fetch)
```javascript
const url = 'http://localhost:8000/api/chat/';
const token = 'eyJhbGciOiJSUzI1NiIsImtpZCI6...';

const response = await fetch(url, {
  method: 'POST',
  headers: {
    'Authorization': `Bearer ${token}`,
    'Content-Type': 'application/json'
  },
  body: JSON.stringify({
    sessionId: 'session-123',
    message: 'Hola, ¿cómo estás?'
  })
});

const data = await response.json();
console.log(data);
```

### How It Works

1. **Authentication**: El endpoint extrae el token de Firebase del header `Authorization`
2. **Validation**: Valida el token usando Firebase Admin SDK
3. **Request Validation**: Verifica que `sessionId` y `message` estén presentes
4. **API Call**: Hace una solicitud POST a la API externa con:
   - Header: `X-API-KEY` con el valor de `CHAT_API_KEY`
   - Body: `{ "sessionId": "...", "message": "..." }`
5. **Response**: Devuelve la respuesta de la API externa que debe contener un campo `output`

### Security Notes

- El token de Firebase se valida en cada solicitud
- El token de la API externa (`CHAT_API_KEY`) nunca se expone al cliente
- Todos los errores se manejan de forma segura sin exponer detalles internos
