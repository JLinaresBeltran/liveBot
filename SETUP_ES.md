# LIVEBOT - Guía de Setup y Despliegue

**Instrucciones Completas Paso a Paso para Trading en Vivo Fase 27**

---

## 📋 Pre-Requisitos

### Requisitos del Sistema
- Python 3.8+
- ~500MB de espacio libre en disco
- Conexión a internet
- Acceso a Terminal/Command Prompt

### Conocimiento
- Comprensión básica de conceptos de trading
- Familiaridad con línea de comandos
- Comprensión de gestión de riesgo

### Capital
- Mínimo: $1,000 USDT
- Recomendado: Comenzar con $1,000, escalar después de 4 semanas

---

## 🔧 Pasos de Instalación

### Paso 1: Instalar Dependencias de Python

```bash
# Navegar al directorio liveBot
cd /ruta/a/liveBot

# Instalar paquetes requeridos
pip install -r requirements.txt
```

**Dependencias**:
- `ccxt` - APIs de intercambios de criptomonedas
- `pandas` - Manipulación de datos
- `numpy` - Computación numérica
- `talib` - Librería de análisis técnico

### Paso 2: Crear Archivo de Entorno

```bash
# Copiar archivo de entorno de ejemplo
cp config/.env.example .env

# Editar el archivo con tu editor
nano .env
```

**Qué agregar**:
```
# Para Testnet (SIN credenciales necesarias, solo para testing)
BOT_MODE=testnet

# Para Trading en Vivo (agregar tus credenciales API de Binance)
BOT_MODE=live
BINANCE_API_KEY=tu_clave_api_aqui
BINANCE_API_SECRET=tu_secreto_api_aqui
```

### Paso 3: Obtener Claves API de Binance (Solo para Trading en Vivo)

**Si estás usando Testnet, salta este paso.**

**Para Trading en Vivo:**

1. Ve a https://www.binance.com/en/account/api-management
2. Haz clic en "Create API"
3. Ingresa etiqueta API: `liveBot_production`
4. Haz clic en "Create"
5. En la sección "Restrictions":
   - ✅ Habilitar Spot & Margin Trading
   - ✅ Habilitar Futures
   - ❌ Deshabilitar Withdrawal
   - ⚠️ Restringir a tu dirección IP (para seguridad)
6. Haz clic en "Save" y confirma vía email
7. Copia API Key y Secret en el archivo `.env`

**⚠️ ADVERTENCIA DE SEGURIDAD**:
- Nunca compartas tu API Secret
- Nunca committear archivo `.env` a git
- Usar restricción de IP para seguridad adicional
- Considerar usar una sub-cuenta con permisos limitados

---

## ✅ Checklist Pre-Lanzamiento

### Verificación de Configuración

```bash
# Verificar que todos los archivos requeridos existan
ls -la models/V*.pkl                    # 3 modelos deben estar presentes
ls -la config/production_config.json    # Config existe
cat .env                                # Credenciales configuradas (si es vivo)
```

### Verificación de Modelos

```bash
# Prueba cargando modelos
python -c "
import pickle
models = ['V9v5_Bullish_model.pkl', 'V8_Lateral_model.pkl', 'V3_Bearish_model.pkl']
for m in models:
    with open(f'models/{m}', 'rb') as f:
        model = pickle.load(f)
    print(f'✓ {m} cargado exitosamente')
"
```

### Prueba de Conexión al Exchange

```bash
# Prueba conexión a Testnet (no se necesitan credenciales)
python live_trading_bot.py --testnet

# Verificar mensaje "Connected to Binance Testnet"
# Esperar 30 segundos, luego Ctrl+C para detener
```

---

## 🚀 Ejecutando el Bot

### Opción 1: Testnet (Recomendado Primero)

```bash
# Ejecutar bot en Testnet de Binance (trading en papel, sin dinero real)
python live_trading_bot.py --testnet --verbose

# Salida esperada:
# - "Connected to Binance Testnet"
# - "Loaded model: V9v5_Bullish"
# - "Loaded model: V8_Lateral"
# - "Loaded model: V3_Bearish"
# - Actualizaciones de estado cada hora
```

**Duración de Testing en Testnet**: Mínimo 24 horas, preferiblemente 7 días

**Qué monitorear**:
- ✅ Bot se conecta sin errores
- ✅ Modelos cargan exitosamente
- ✅ Datos de mercado se obtienen correctamente
- ✅ Indicadores se calculan correctamente
- ✅ Detección de régimen funciona (logs muestran V9v5/V8/V3)
- ✅ Trades se ejecutan (si se activan señales)

### Opción 2: Trading en Vivo (Después de Validar en Testnet)

```bash
# Ejecutar bot en Binance Futures en vivo
python live_trading_bot.py --verbose

# Primeros pasos esperados:
# 1. Verifica credenciales API
# 2. Se conecta a Binance en Vivo
# 3. Carga modelos
# 4. Obtiene datos de mercado
# 5. Comienza a monitorear señales de entrada
```

**Seguridad en Trading en Vivo**:
- Comenzar con capital más pequeño ($1,000)
- Ejecutar por al menos 2-4 semanas antes de escalar
- Monitorear P&L diario y drawdown
- Revisar logs para cualquier error
- Nunca arriesgar más de lo que puedas perder

---

## 📊 Monitoreo Durante Trading

### Monitoreo en Tiempo Real

```bash
# Ver logs de trading en vivo (en nueva terminal)
tail -f logs/trading_bot_*.log

# Filtrar eventos específicos
tail -f logs/trading_bot_*.log | grep "ENTRY\|TP1\|TP2\|SL"

# Ver últimas actualizaciones de estado
tail -20 logs/trading_bot_*.log
```

### Checklist Diario

```
Cada Día:
□ Bot está ejecutándose (verificar proceso)
□ Sin errores críticos en logs
□ Modelos cargan correctamente
□ Datos se obtienen (timestamps actualizándose)
□ P&L está dentro de expectativas
□ Drawdown no excede límites
□ Conexión API es estable

Semanalmente:
□ Revisar todos los trades ejecutados
□ Calcular tasa de ganancia real
□ Verificar P&L acumulado
□ Verificar que no hay posiciones atrapadas
□ Guardar reporte de rendimiento
```

### Interpretación de Logs

```bash
# Señal de entrada detectada
[INFO] ENTRY: V9v5_Bullish LONG @ 4083.82 Size=0.0625 SL=3987.23 TP1=4183.82 TP2=4245.18

# TP1 alcanzado (cerrar 50%)
[INFO] TP1 HIT: Cerrado 50% @ 4183.82 PnL=+$6.25

# TP2 alcanzado (cerrar 50% restante)
[INFO] TP2 HIT: Cerrado restante @ 4245.18 PnL=+$10.12

# Stop loss alcanzado
[INFO] SL HIT: Cerrado @ 3987.23 PnL=-$6.00

# Actualización de estado
[INFO] Estado: Equity=$1,051.40 DailyPnL=$51.40 Regime=V8_Lateral Price=$4154.60 ADX=22.3
```

---

## ⚠️ Reglas de Gestión de Riesgo

### Límites de Riesgo Diario

```
SI pérdida_diaria < -2% ($20):
    → Bot detiene automáticamente el trading para el día
    → Revisar trades y condiciones de mercado
    → Resumir al día siguiente si no hay problemas

SI max_drawdown > 5% ($50):
    → Alerta inmediata
    → Revisar estrategia
    → Considerar pausar o ajustar parámetros
```

### Límites de Trade

```
SI 3+ trades perdedores consecutivos:
    → Revisar condiciones de mercado
    → Verificar si detección de régimen está funcionando
    → Considerar pausar temporalmente

SI tasa_ganancia < 70% después de 20 trades:
    → Pausar y analizar
    → Comparar rendimiento en vivo vs backtest
    → Verificar condiciones de mercado inusuales
```

### Límites de Posición

```
- Tamaño máximo de posición: 0.5 ETH
- Máximo trades por día: 5
- Límite de apalancamiento: 2x (límite duro)
- Cada trade tiene stop loss obligatorio en 2.0×ATR
```

---

## 🔄 Procedimientos Operacionales

### Iniciar el Bot

```bash
# Opción 1: Primer plano (ver todos los logs)
python live_trading_bot.py --verbose

# Opción 2: Segundo plano (ejecutar independientemente)
nohup python live_trading_bot.py --verbose > logs/bot_$(date +%s).log 2>&1 &

# Opción 3: Con configuración personalizada
python live_trading_bot.py --config config/production_config.json --verbose

# Verificar si está ejecutándose
ps aux | grep live_trading_bot
```

### Monitorear Bot Activo

```bash
# Ver logs (en terminal separada)
tail -f logs/trading_bot_*.log

# Obtener PID actual
pgrep -f live_trading_bot

# Monitorear uso de recursos
top -p $(pgrep -f live_trading_bot)
```

### Detener el Bot

```bash
# Parada correcta (guarda resultados)
# Si está en primer plano: Ctrl+C

# Si está en segundo plano:
kill $(pgrep -f live_trading_bot)

# Fuerza kill (si es necesario)
kill -9 $(pgrep -f live_trading_bot)
```

---

## 🔧 Solución de Problemas

### Problema: Error "Connection refused"

**Causa**: No se puede conectar a API de Binance

**Soluciones**:
```bash
# 1. Verificar conexión a internet
ping binance.com

# 2. Verificar si API está habilitada
# Ve a https://www.binance.com/en/account/api-management

# 3. Verificar restricción de IP
# Agregar tu IP actual a la lista blanca

# 4. Probar Testnet primero
python live_trading_bot.py --testnet
```

### Problema: Error "Model not found"

**Causa**: Archivos de modelo ML faltando

**Soluciones**:
```bash
# 1. Verificar que los modelos existan
ls -lh models/

# 2. Verificar nombres de archivo (debe coincidir exactamente)
# Deben ser:
#   - V9v5_Bullish_model.pkl
#   - V8_Lateral_model.pkl
#   - V3_Bearish_model.pkl

# 3. Verificar tamaño de archivo > 700KB (si es muy pequeño, está corrompido)
ls -lh models/*.pkl

# 4. Restaurar desde respaldo si está corrompido
# (los modelos están en /Users/jhonathan/scalpingBot/results/triple_ensemble/)
```

### Problema: Slippage alto / pérdidas inesperadas

**Causa**: Volatilidad de mercado, liquidez escasa, o latencia de red

**Soluciones**:
```bash
# 1. Tradear durante horas pico (8am-4pm UTC)
# 2. Reducir tamaño de posición en períodos de alta volatilidad
# 3. Verificar spread (bid-ask) antes de trade
# 4. Monitorear latencia de red
#    Esperado: <200ms
#    Malo: >500ms

# 5. Si es persistente, reducir TP1_MULT temporalmente:
# Editar config/production_config.json:
#   "tp1_mult": 0.8  # Take profit más apretado
```

### Problema: No se ejecutan trades

**Causa**: Régimen de mercado no coincide con condiciones de filtro

**Razones posibles**:
1. Condiciones de mercado no coinciden con ningún régimen
2. Predicción de modelo ML no se activa
3. Límite de pérdida diaria alcanzado anteriormente

**Soluciones**:
```bash
# 1. Verificar detección de régimen
grep "Regime=" logs/trading_bot_*.log | tail -10

# 2. Si todo es V8_Lateral (lateral), mercado está consolidando
#    V9v5 requiere tendencia alcista fuerte (ADX>25, Price>EMA200)
#    V3 requiere tendencia bajista fuerte (Price<EMA200, ADX>25)

# 3. Verificar P&L diario
grep "DailyPnL=" logs/trading_bot_*.log

# 4. Si DailyPnL < -2%, trading pausado hasta el próximo día
```

### Problema: Bot crashea con error

**Soluciones**:
```bash
# 1. Verificar logs para mensaje de error
tail -50 logs/trading_bot_*.log | grep ERROR

# 2. Problemas comunes:
#    - Límite de velocidad de API alcanzado (esperar 60 segundos)
#    - Carga de modelo falló (verificar archivos de modelo)
#    - Sin conexión a internet (verificar red)
#    - Credenciales inválidas (verificar archivo .env)

# 3. Reiniciar bot
python live_trading_bot.py --verbose

# 4. Si es persistente, publicar error con logs
```

---

## 📊 Rastreo de Rendimiento

### Reporte Diario de Rendimiento

```bash
# Crear un reporte diario simple
python -c "
import json
import glob
from datetime import datetime

# Obtener performance.json más reciente
perf_files = glob.glob('results/performance.json')
if perf_files:
    with open(perf_files[-1]) as f:
        data = json.load(f)

    print('=== RENDIMIENTO DIARIO ===')
    print(f'Capital: \${data[\"capital_final\"]:.2f}')
    print(f'Retorno: {data[\"retorno_pct\"]:.2f}%')
    print(f'P&L Diario: \${data[\"ganancia_total\"]:.2f}')
    print(f'Trades: {data[\"total_trades\"]}')
    print(f'Max DD: {((data[\"min_equity\"]-data[\"capital_inicial\"])/data[\"capital_inicial\"])*100:.2f}%')
"
```

### Checklist de Revisión Semanal

```
Revisión Semanal:
□ Total trades ejecutados: __
□ Total ganancias: __
□ Total pérdidas: __
□ Tasa de ganancia real: __ %
□ P&L acumulado: $ __
□ Trade promedio: $ __
□ Mayor ganancia: $ __
□ Mayor pérdida: $ __
□ Drawdown: __ %

Comparar con lo esperado:
□ Tasa de ganancia >= 70%?
□ Drawdown <= 5%?
□ Retorno diario >= 0.2%?

Acciones:
□ Revisar cualquier patrón inusual
□ Verificar si detección de régimen funciona
□ Verificar que no hay posiciones atrapadas
□ Guardar reporte de rendimiento
```

---

## 🚨 Procedimientos de Emergencia

### Si el Bot Funciona Mal

```bash
# 1. DETENER inmediatamente
kill $(pgrep -f live_trading_bot)

# 2. Cerrar cualquier posición abierta manualmente
# Ve a: https://www.binance.com/en/futures/ETHUSDT
# Encuentra la posición, haz clic en "Close All"

# 3. Verificar logs
tail -100 logs/trading_bot_*.log | grep ERROR

# 4. Diagnosticar problema
# (Usar sección de troubleshooting arriba)

# 5. Reiniciar después de arreglar
python live_trading_bot.py --verbose
```

### Si hay Pérdida Grande Inesperada

```bash
# 1. DETENER bot inmediatamente
kill $(pgrep -f live_trading_bot)

# 2. Verificar cuenta de Binance manualmente
# https://www.binance.com/en/account/dashboard

# 3. Cerrar posiciones si es necesario
# (Órdenes limitadas más seguras que órdenes de mercado)

# 4. Revisar logs para entender qué sucedió
tail -200 logs/trading_bot_*.log

# 5. NO reiniciar hasta investigar causa raíz

# 6. Publicar problema con logs completos para debug
```

### Si Credenciales API Comprometidas

```bash
# 1. Eliminar clave API inmediatamente
# https://www.binance.com/en/account/api-management

# 2. Crear nueva clave API
# Seguir sección "Obtener Claves API de Binance" arriba

# 3. Actualizar archivo .env con nuevas credenciales
nano .env

# 4. Reiniciar bot
python live_trading_bot.py --verbose
```

---

## ✨ Configuración Avanzada

### Ajustar Parámetros de Riesgo

Editar `config/production_config.json`:

```json
{
  "risk": {
    "risk_config": {
      "V9v5_Bullish": 0.05,
      "V8_Lateral": 0.025,
      "V3_Bearish": 0.025
    },
    "max_daily_loss": 0.02,
    "max_drawdown": 0.05,
    "max_trades_per_day": 5
  }
}
```

### Ajustar Niveles de Entrada/Salida

```json
{
  "strategy": {
    "tp1_mult": 1.0,
    "tp2_mult": 1.5,
    "sl_mult": 2.0,
    "tp1_close_pct": 0.5
  }
}
```

---

## 📞 Soporte

### Preguntas Comunes

**P: ¿Puedo ejecutar múltiples bots simultáneamente?**
R: No, no es recomendado. Un bot por cuenta.

**P: ¿Qué si el bot pierde un trade?**
R: Normal. Las condiciones de mercado pueden no coincidir.

**P: ¿Puedo cambiar el capital durante trading?**
R: No es recomendado. Cerrar todas las posiciones primero.

**P: ¿Con qué frecuencia debo monitorear?**
R: Al menos diariamente. 2-4 semanas para validar estrategia.

**P: ¿Puedo pausar y resumir?**
R: Sí. Detener con Ctrl+C. Reiniciar con mismo comando.

---

## ✅ Checklist de Validación

Antes de ir en vivo:

- [ ] Leer completamente README_ES.md y SETUP_ES.md
- [ ] Instalar Python y dependencias
- [ ] Crear archivo .env con credenciales correctas
- [ ] Probar en Testnet por mínimo 24 horas
- [ ] Sin errores en logs durante ejecución en testnet
- [ ] Modelos cargando exitosamente
- [ ] Datos de mercado obteniéndose correctamente
- [ ] Detección de régimen funcionando (logs muestran V9v5/V8/V3)
- [ ] Parámetros de gestión de riesgo revisados
- [ ] Clave API restringida a IP (recomendado)
- [ ] Entendido límite de pérdida diaria (-2%)
- [ ] Listo para monitorear bot diariamente
- [ ] Tener contacto de emergencia si surge problemas

---

**¡Estás listo para Fase 27! 🚀**

Comenzar pequeño, monitorear diariamente, y escalar gradualmente.

¡Buena suerte!

---

**Última Actualización**: 13 de Noviembre de 2025
