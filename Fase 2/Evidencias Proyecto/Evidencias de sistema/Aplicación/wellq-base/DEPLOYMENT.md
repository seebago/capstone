> Estado 9 octubre: ngrok real verificado en https://cloud-stream-thing.ngrok-free.dev.
> Usuario autoriza alojamiento independiente del computador. Cuentas Vercel/Atlas pendientes de crear.
> No hay despliegue permanente verificado todavía. Registro de usuarios/aceptación de términos a cargo del usuario.
> `.vercelignore` excluye runtime/secrets/evidencias locales del upload CLI; no ejecutar scripts locales en hosting.
> `vercel.json` define duración máxima 60s para app.py. Validar el build y lifespan reales.
> Elegir base sintética nueva, activar WELLQ_DEMO_ROLE_ACCESS=true; el secreto demo_password sigue siendo
> necesario para siembra histórica aunque la UI no lo pide. No migrar credenciales ni BD local al cloud.
> Carga 4 MiB (4194304 bytes) por cuerpo binario, por debajo del límite 4.5 MB documentado por Vercel.
> Si Atlas requiere ampliar acceso de red, evaluar y acordar mecanismo; no abrir 0.0.0.0/0 automáticamente.
> Controlar conexiones/cold-start y permisos para createCollection/índices/validadores antes de anunciar URL.
> Aceptación: carga paciente, vínculo profesional, comparación/archivo completo, estado persistente tras
> nueva instancia, tenant/RBAC/feature/auditoría/i18n y disponibilidad sin túnel local.

> Entrada actual de la demo: dos botones (paciente/profesional), sin correo ni clave.
> run_local.py habilita WELLQ_DEMO_ROLE_ACCESS=true exclusivamente para personas ficticias Alpha.
> Para hosting de evaluación activar explícitamente esa variable solo en BD sintética dedicada.
> Las instrucciones históricas de clave de evaluación siguientes no aplican a la UI actual.

> Actualización posterior del 8 de octubre: la evaluación normal usa paciente → carga de archivo
> → clínico vinculado. No habilitar WELLQ_STRUCTURED_DEMO; ese modo reproduce únicamente
> fixtures de la API histórica. Carga binaria PDF/PNG/JPEG hasta 4 MiB; verificar también el
> límite efectivo del hosting. Ver NGROK.md y FLUJO_ARCHIVOS_NGROK_2026-10-08.md.

# Despliegue del MVP sintético para evaluación

Estado 2026-10-08: preparación local; sin despliegue público, push ni PR nuevo.
No acredita aprobación del motor definitivo (ADR-006/ST-022) ni del pivote móvil.

## Vercel + MongoDB Atlas: vía permanente propuesta

Importar el repositorio con Root Directory:
`Fase 2/Evidencias Proyecto/Evidencias de sistema/Aplicación/wellq-base`.
El punto de entrada `app.py` exporta `app = create_app()`;
`requirements.txt` reutiliza las versiones de `requirements.lock.txt`.
No ejecutar `run_local.py` ni `start-demo.ps1` en Vercel; esos scripts escriben secretos locales.

Configurar en el gestor de secretos del hosting, sin pegarlos en chats ni Git:
- `WELLQ_MONGO_URI`: conexión TLS al cluster Atlas dedicado a pruebas sintéticas.
- `WELLQ_DATABASE`: `wellq_demo_evaluation` u otro nombre permitido `wellq_demo*`.
- `WELLQ_JWT_SECRET`: secreto aleatorio independiente de al menos 32 caracteres.
- `WELLQ_DEMO_PASSWORD`: contraseña de evaluación independiente de al menos 12 caracteres.
- `WELLQ_ALLOWED_HOSTS`: lista separada por comas de los dominios exactos autorizados,
  sin esquema, puerto ni comodines. Incluir explícitamente cada dominio de preview usado.

El nombre de BD permitido es una barrera de configuración: no prueba por sí solo que todos
los datos sean ficticios. No copiar bases existentes ni datos médicos reales.
Usar una cuenta Atlas propia del entorno de evaluación, con permisos necesarios sobre esa BD;
la inicialización crea colecciones, validadores e índices. Configurar el acceso de red antes
de desplegar; no habilitar acceso universal de forma automática para resolver un fallo.

Pendientes que requieren verificación real: acceso a cuenta/proyecto Vercel, cluster y permisos
Atlas, red entre Vercel y Atlas, ejecución de lifespan y primer arranque, índices/siembra bajo
arranques concurrentes, pooling/conexiones, límites del hosting y controles de intentos a nivel
plataforma. El limitador de login actual está en memoria por proceso, no es global.
La auditoría persistente cubre transiciones de examen; no se declara cobertura de todos los
logins/denegaciones ni outbox/WORM. Mantener acceso restringido a los evaluadores.

Tras autorización: desplegar primero preview y comprobar externamente `/api/health`, UI/assets,
login, paciente → corrección → confirmación → clínico → validación, idempotencia, aislamiento
Alpha/Beta, rechazo del paciente no vinculado, JWT y features. Reiniciar/crear una instancia nueva
y comprobar persistencia. Solo después promover y registrar la URL comprobada, SHA, fecha y resultados.
El ensayo local no verifica el build de Vercel ni la conectividad de Atlas.

## Ngrok: alternativa temporal para esta semana

Con la demo local saludable, y tras autorización para exponerla:

```powershell
ngrok http 8765 --host-header=rewrite
```

Conservar la protección de Host local predeterminada. No usar `ngrok http 8765` a secas.
Verificar la URL real del túnel desde fuera del equipo antes de compartirla.
La clave de `.runtime/access.txt` se entrega por un canal privado autorizado a los evaluadores;
no subirla al repositorio, informes públicos ni capturas. El equipo debe permanecer encendido;
cerrar el túnel al terminar. No es el despliegue permanente.

## Fuentes técnicas consultadas el 8 de octubre

- https://vercel.com/docs/frameworks/backend/fastapi
- https://vercel.com/docs/functions/runtimes/python
- https://vercel.com/marketplace/mongodbatlas/atlas
- https://www.mongodb.com/docs/atlas/security/ip-access-list/

## Publicación real — 9 octubre de 2026

https://wellq-mvp.vercel.app responde sin sesión Vercel y usa MongoDB Atlas. Solo perfiles y documentos sintéticos. Funciona independientemente del PC local. Ver pruebas/vercel-2026-10-09/PUBLICACION_VERIFICADA.md para comprobaciones y límites. Secrets configurados en Vercel fuera del repositorio. requirements.txt contiene versiones fijadas directamente por compatibilidad con el parser Vercel; conservar sincronía con requirements.lock.txt. No hay despliegue automático por Git configurado.

## Publicación de la rama del contrato — 1 de diciembre de 2026

https://wellq-mvp-preview.vercel.app es un proyecto Vercel **aparte** (`wellq-mvp-preview`, cuenta de Vicente). No reemplaza a `wellq-mvp.vercel.app`, que sigue con la versión de octubre en la cuenta de Sebastián.

- **Base de datos:** `wellq_demo_preview`.
- **Variables:** las mismas de arriba, solo en Production, marcadas sensitive.
- **Despliegue:** CLI desde un `git archive` del commit, sin integración Git:

  ```bash
  vercel deploy --prod --scope vicentelopezhandres-7712
  ```

- **Preset:** el proyecto necesita el framework **FastAPI**. Con preset nulo el build falla con `The pattern "app.py" defined in functions doesn't match any Serverless Functions`.
- **Por qué producción del proyecto aparte y no preview:**
  - `WELLQ_ALLOWED_HOSTS` no admite comodines, y cada URL de preview cambia, así que respondería 403 `LOCAL_DEMO_ONLY`.
  - En Hobby, la protección de Vercel pide login en las URLs de preview.
- **Arranques concurrentes:** resueltos en `initialize()` (ver bitácora 1-12).
- **Límites efectivos:** 4 MiB en la app (413 JSON). Sobre 4,5 MB responde Vercel con 413 en texto plano.
