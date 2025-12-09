# Proyecto Móviles Dashboard - API

API REST desarrollada con Django y Django REST Framework, conectada a Firebase Firestore y Culqi como pasarela de pagos, siguiendo principios de Clean Architecture, SOLID y POO.

## 🏗️ Arquitectura

El proyecto sigue **Clean Architecture**:

```
proyecto-moviles-dashboard/
├── core/                    # Configuración principal de Django
├── api/                     # Capa de presentación (Controllers/Views)
├── domain/                  # Capa de dominio
│   ├── entities/           # Entidades (Product, Payment)
│   ├── repositories/       # Interfaces de repositorios
│   └── use_cases/          # Casos de uso
├── application/            # Capa de aplicación
│   └── services/           # Servicios (PaymentService)
├── infrastructure/         # Capa de infraestructura
│   ├── firebase/          # Cliente de Firebase
│   ├── culqi/             # Cliente de Culqi
│   └── repositories/      # Implementaciones de repositorios
├── templates/              # Templates del admin
└── venv/                   # Entorno virtual Python
```

## 🚀 Instalación

### 1. Crear entorno virtual

```bash
cd proyecto-moviles-dashboard
python3 -m venv venv
source venv/bin/activate  # Linux/Mac
```

### 2. Instalar dependencias

```bash
pip install -r requirements.txt
```

### 3. Configurar variables de entorno

```bash
cp .env.example .env
# Editar .env con tus configuraciones
```

### 4. Configurar Firebase

1. Ve a [Firebase Console](https://console.firebase.google.com/)
2. Descarga las credenciales del proyecto
3. Guarda como `firebase-credentials.json`
4. Actualiza `FIREBASE_CREDENTIALS_PATH` en `.env`

### 5. Configurar Culqi

1. Ve a [Panel de Culqi](https://panel.culqi.com/)
2. Obtén tus llaves de API (test o live)
3. Actualiza en `.env`:
   ```
   CULQI_PUBLIC_KEY=pk_test_xxxxx
   CULQI_SECRET_KEY=sk_test_xxxxx
   ```

### 6. Ejecutar migraciones e iniciar

```bash
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

## 🔐 Panel de Administración

**URL:** http://localhost:8000/admin/

Gestiona productos de Firestore con CRUD completo.

## 📡 Endpoints API

### Health Check
```
GET /api/v1/health/
```

### Test Firestore
```
GET /api/v1/test-firestore/
```

---

## 💳 API de Pagos (Culqi)

### Crear Pago

```
POST /api/v1/payments/
```

**Request:**
```json
{
    "token": "tkn_test_xxxxx",
    "amount": 5000,
    "email": "cliente@email.com",
    "currency": "PEN",
    "description": "Compra de producto",
    "product_id": "abc123",
    "user_id": "user123",
    "metadata": {}
}
```

**Response (éxito):**
```json
{
    "success": true,
    "message": "Pago procesado exitosamente",
    "data": {
        "payment_id": "abc123",
        "culqi_charge_id": "chr_test_xxxxx",
        "amount": 5000,
        "amount_decimal": 50.0,
        "currency": "PEN",
        "status": "captured",
        "email": "cliente@email.com"
    },
    "errors": null
}
```

### Obtener Pago

```
GET /api/v1/payments/<payment_id>/
```

### Reembolsar Pago

```
POST /api/v1/payments/<payment_id>/refund/
```

**Request:**
```json
{
    "reason": "solicitud_comprador"
}
```

### Historial de Pagos de Usuario

```
GET /api/v1/payments/user/<user_id>/
```

---

## 📱 Integración con Flutter

### 1. Instalar Culqi en Flutter

```yaml
# pubspec.yaml
dependencies:
  http: ^1.1.0
```

### 2. Tokenizar tarjeta (Frontend)

```dart
// En Flutter - usa la PUBLIC KEY
const culqiPublicKey = 'pk_test_xxxxx';

// Crear token con Culqi.js o HTTP directo
final tokenResponse = await http.post(
  Uri.parse('https://secure.culqi.com/v2/tokens'),
  headers: {
    'Authorization': 'Bearer $culqiPublicKey',
    'Content-Type': 'application/json',
  },
  body: jsonEncode({
    'card_number': '4111111111111111',
    'cvv': '123',
    'expiration_month': '09',
    'expiration_year': '2025',
    'email': 'cliente@email.com',
  }),
);

final token = jsonDecode(tokenResponse.body)['id'];
```

### 3. Procesar pago (Backend)

```dart
// Enviar token a TU backend Django
final paymentResponse = await http.post(
  Uri.parse('https://tu-api.com/api/v1/payments/'),
  headers: {'Content-Type': 'application/json'},
  body: jsonEncode({
    'token': token,  // Token de Culqi
    'amount': 5000,  // 50.00 PEN en centavos
    'email': 'cliente@email.com',
    'description': 'Compra de producto',
    'product_id': 'abc123',
  }),
);
```

### 4. Modelo Payment para Flutter

```dart
enum PaymentStatus { pending, captured, declined, refunded }

class Payment {
  final String id;
  final String? culqiChargeId;
  final int amount;
  final String currency;
  final String email;
  final PaymentStatus status;
  final String? productId;
  final DateTime createdAt;

  const Payment({
    required this.id,
    this.culqiChargeId,
    required this.amount,
    this.currency = 'PEN',
    required this.email,
    required this.status,
    this.productId,
    required this.createdAt,
  });

  double get amountDecimal => amount / 100;
}
```

---

## 🔒 Seguridad

| Regla | Descripción |
|-------|-------------|
| 🔴 SECRET_KEY solo en backend | NUNCA expongas `sk_xxx` en Flutter |
| 🟢 PUBLIC_KEY en frontend | `pk_xxx` es segura para el app |
| 🔴 HTTPS obligatorio | Todas las conexiones cifradas |
| 🟢 Tokenización | Datos de tarjeta nunca tocan tu servidor |
| 🟢 PCI-DSS | Culqi maneja el cumplimiento |

---

## 🧪 Tarjetas de Prueba (Culqi)

| Tarjeta | Resultado |
|---------|-----------|
| 4111 1111 1111 1111 | ✅ Aprobada |
| 4000 0000 0000 0002 | ❌ Rechazada |
| 4000 0000 0000 3220 | 🔐 Requiere 3DS |

CVV: cualquier 3 dígitos | Fecha: cualquier fecha futura

---

## 🔧 Principios de Diseño

### SOLID
- **S**ingle Responsibility: PaymentService solo maneja pagos
- **O**pen/Closed: CulqiClient extensible sin modificar
- **L**iskov Substitution: Repositorios intercambiables
- **I**nterface Segregation: PaymentRepository específico
- **D**ependency Inversion: Servicios dependen de abstracciones

### Clean Architecture
- `domain/` → Sin dependencias externas
- `application/` → Orquesta casos de uso
- `infrastructure/` → Implementa interfaces
- `api/` → Presentación HTTP

---

## 📝 Formato de Respuesta API

```json
{
    "success": true|false,
    "message": "Mensaje descriptivo",
    "data": {} | [] | null,
    "errors": [] | null
}
```

## 📄 Licencia

MIT
