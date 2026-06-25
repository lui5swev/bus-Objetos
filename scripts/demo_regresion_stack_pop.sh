#!/usr/bin/env bash
set -euo pipefail

TARGET="src/objects/stack.py"
MARKER="# DEMO_REGRESION_STACK_POP"

if ! git diff --quiet -- "$TARGET"; then
  echo "El archivo $TARGET tiene cambios locales. No se aplica la demo."
  exit 1
fi

case "${1:-}" in
  apply)
    python - <<'PY'
from pathlib import Path

path = Path("src/objects/stack.py")
text = path.read_text(encoding="utf-8")
old = """            value = self.top.value
            self.top = self.top.next
            return value
"""
new = """            # DEMO_REGRESION_STACK_POP
            return "0"
"""
if "# DEMO_REGRESION_STACK_POP" in text:
    raise SystemExit("La demo ya esta aplicada.")
if old not in text:
    raise SystemExit("No se encontro el bloque esperado para aplicar la demo.")
path.write_text(text.replace(old, new), encoding="utf-8")
PY
    echo "Regresion aplicada. Ejecuta: python -m pytest tests/regression/test_regression_stack.py -q"
    ;;
  restore)
    python - <<'PY'
from pathlib import Path

path = Path("src/objects/stack.py")
text = path.read_text(encoding="utf-8")
old = """            # DEMO_REGRESION_STACK_POP
            return "0"
"""
new = """            value = self.top.value
            self.top = self.top.next
            return value
"""
if old not in text:
    raise SystemExit("La demo no esta aplicada o el archivo cambio manualmente.")
path.write_text(text.replace(old, new), encoding="utf-8")
PY
    echo "Regresion restaurada."
    ;;
  *)
    echo "Uso: $0 apply|restore"
    echo "El script no usa git checkout ni descarta cambios del usuario."
    exit 2
    ;;
esac
