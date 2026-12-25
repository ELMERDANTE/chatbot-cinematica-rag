# config/

> **Documento histórico.** `config.example.yaml` es la plantilla inicial del diseño y ningún programa la lee. La configuración vigente del tutor está en la clase `ConfigTutor` de [`src/rag/tutor.py`](../src/rag/tutor.py), y las razones de cada valor, en la [bitácora de decisiones](../docs/bitacora_decisiones.md).

Configuración versionada del sistema. Todos los parámetros que afectan el comportamiento del chatbot se definen en **un único archivo**; su hash identifica la configuración de cada ejecución.

- `config.example.yaml`: plantilla con los valores iniciales del diseño.
  - Los parámetros marcados como `preliminar` son propuestas del diseño.
  - Los marcados como `calibrar` se fijan **solo** con los conjuntos de desarrollo y validación.

**Regla:** antes de ejecutar el conjunto de evaluación final, la configuración se congela (se registra con fecha y hash) y no se modifica después.
