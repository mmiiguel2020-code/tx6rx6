# Checkpoint 2026-03-18: Git Workflow Established

## Decisión
**Desde esta fecha (2026-03-18) TODOS los cambios se registran y documentan en git.**

## Repositorio actual
- **Rama main:** `master`
- **Commit actual:** `ee750d9` (session: 2026-03-18 diagnosing TX serial port issue)

## Branches de trabajo activas
```
feature/tx-espnow-upload        ← Para subida de TX (bloqueado por puerto COM)
feature/rx-espnow-upload        ← Para subida de RX (depends on TX)
feature/fl-studio-script-2groups ← Script FL actualizado
master                          ← Rama principal
```

## Workflow a seguir
Cada tarea se maneja como rama + commit:

### 1. Resolver TX (en progreso)
```bash
# Diagnóstico del puerto COM
git checkout feature/tx-espnow-upload
# ... resolver puerto ...
# Una vez suba:
git commit -m "feat: TX firmware uploaded with 2-group logic"
git checkout master && git merge feature/tx-espnow-upload
```

### 2. Subir RX (después de TX)
```bash
git checkout feature/rx-espnow-upload
pio run -e esp32s3_rx -t upload
git commit -m "feat: RX firmware uploaded with 2-group state"
git checkout master && git merge feature/rx-espnow-upload
```

### 3. Validación en FL Studio
```bash
git commit -m "test: validation on FL Studio 25 - 2 group button logic confirmed"
```

## Commits registrados
- **ee750d9:** session: 2026-03-18 diagnosing TX serial port issue
- **ad06205:** feat: RX con lógica de 2 grupos
- **f93728c:** feat: 2 grupos de botones MIDI
- Anteriores: checkpoints de trabajo previos

## Pendiente
- ✅ Git workflow iniciado
- ❌ TX: Resolver puerto COM
- ❌ RX: Subir firmware
- ❌ FL Studio: Validación

## Notas
- Mantener descripción clara en commits (qué + por qué)
- Una rama = una funcionalidad
- Merge a master solo después de validación exitosa
