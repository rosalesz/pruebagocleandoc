## Cambios Requeridos en Componentes Existentes

### 1. FileUploadSection.tsx
**Cambios:**
- Eliminar simulación de progreso
- Conectar a endpoint POST /api/processing/start
- Implementar real file upload (multipart/form-data)
- WebSocket listener para progreso real de agentes
- Mostrar lista de agentes con progreso individual

**Nuevo Flow:**
