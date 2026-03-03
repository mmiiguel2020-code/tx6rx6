# Snapshots rápidos (Git)

## Guardar estado actual

```powershell
git add -A
git commit -m "snapshot: estado estable"
```

## Ver historial

```powershell
git log --oneline --decorate -n 20
```

## Volver a un snapshot específico

```powershell
git reset --hard <commit>
```

## Crear etiqueta de versión

```powershell
git tag -a v0.1 -m "Primer estado funcional"
```

## Volver a una etiqueta

```powershell
git reset --hard v0.1
```
