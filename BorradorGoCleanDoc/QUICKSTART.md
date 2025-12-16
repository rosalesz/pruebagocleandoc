# ⚡ Quick Start - 5 Minutos

## Opción 1: Docker (Más Fácil)

\`\`\`bash
# 1. Backend + Servicios
cd backend
docker-compose up --build

# ✓ Esperar a que levante todo (1-2 minutos)
# Debería ver:
# - postgres started
# - redis started
# - rabbitmq started  
# - backend running on 0.0.0.0:8000
# - celery worker ready
\`\`\`

En otra terminal:

\`\`\`bash
# 2. Frontend
cd frontend
npm install
npm run dev

# ✓ Esperar a que compile
# Debería ver:
# ➜  Local:   http://localhost:5173/
\`\`\`

**¡Listo! Abre http://localhost:5173**

---

## Opción 2: Sin Docker (Más Control)

### Requisitos Previos
```bash
# Instalar si no tienes:
# - Python 3.11: https://www.python.org/downloads/
# - Node 18+: https://nodejs.org/
# - PostgreSQL: https://www.postgresql.org/download/
# - Redis: https://redis.io/download
# - RabbitMQ: https://www.rabbitmq.com/download.html
```

### Ejecutar (4 terminales)

**Terminal 1: Backend API**
```bash
cd backend
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

**Terminal 2: Celery Worker**
```bash
cd backend
source venv/bin/activate  # Windows: venv\Scripts\activate
celery -A app.tasks.processing_tasks worker --loglevel=info
```

**Terminal 3: Frontend**
```bash
cd frontend
npm install
npm run dev
```

**Terminal 4: Servicios (si no los tienes como servicios del OS)**
```bash
# Redis
redis-server

# RabbitMQ (otra terminal)
rabbitmq-server
```

---

## ✅ Verificación Rápida

| URL | Qué ver |
|-----|---------|
| http://localhost:5173 | Landing page + navbar |
| http://localhost:8000/docs | API Swagger |
| http://localhost:15672 | RabbitMQ Admin (guest/guest) |
| http://localhost:5555 | Flower (Celery) |

---

## 🧪 Test Rápido del Sistema

```bash
# 1. Registrarse
curl -X POST "http://localhost:8000/api/v1/auth/register" \
  -H "Content-Type: application/json" \
  -d '{
    "email":"test@example.com",
    "password":"TestPass123!",
    "company_name":"Test Co"
  }'

# ✓ Debería retornar token

# 2. Crear Proyecto
# (Abierto en navegador web http://localhost:5173)
# - Click "Get Started"
# - Registrarse
# - Click "Nuevo Proyecto"
# - Ingresar nombre
# - Click Crear

# 3. Subir Archivo
# - Descargar test.csv desde:
#   https://gist.githubusercontent.com/...
# - Drag & drop en upload area
# - Esperar procesamiento
# - Ver resultados

# ✓ Si ves KPIs = TODO FUNCIONA
```

---

## 🐛 Si No Funciona

### Error: "Connection refused localhost:8000"
\`\`\`bash
# Backend no está corriendo
# Solución:
cd backend
source venv/bin/activate
uvicorn app.main:app --reload
\`\`\`

### Error: "Cannot find module 'app'"
\`\`\`bash
# Venv no activado
# Solución:
source venv/bin/activate  # macOS/Linux
# o
venv\Scripts\activate  # Windows
\`\`\`

### Error: "Redis connection refused"
\`\`\`bash
# Redis no está corriendo
# Solución:
redis-server
\`\`\`

### Error: "RabbitMQ connection refused"
\`\`\`bash
# RabbitMQ no está corriendo
# Solución:
rabbitmq-server
\`\`\`

### Error: "database does not exist"
\`\`\`bash
# PostgreSQL no configurado
# Solución:
psql -U postgres -c "CREATE DATABASE goclean_db;"
\`\`\`

---

## 📚 Ver Documentación Completa

Abrir: `SETUP.md` para guía detallada paso a paso.

---

**¿Necesitas ayuda? Revisa los logs:**
```bash
# Docker
docker-compose logs -f

# Manual
tail -f backend.log
```
