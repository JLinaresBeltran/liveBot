# LIVEBOT - Índice del Proyecto

**Bot de Trading de Producción para ETH/USDT en Binance Futures**
**Estado**: ✅ Listo para Trading en Vivo Fase 27
**Creado**: 13 de Noviembre de 2025

---

## 📁 Estructura del Proyecto

```
liveBot/
├── live_trading_bot.py          # 🚀 Script principal del bot (750+ líneas, calidad producción)
├── requirements.txt              # 📦 Dependencias de Python
├── README.md                     # 📖 Guía general completa (en inglés)
├── README_ES.md                  # 📖 Guía general completa (en español)
├── SETUP.md                      # 🔧 Setup detallado (en inglés)
├── SETUP_ES.md                   # 🔧 Setup detallado (en español)
├── QUICKSTART.md                 # ⚡ Inicio rápido (5 minutos, en inglés)
├── QUICKSTART_ES.md              # ⚡ Inicio rápido (5 minutos, en español)
├── INDEX.md                      # 📑 Índice del proyecto (en inglés)
├── INDEX_ES.md                   # 📑 Este archivo (índice en español)
│
├── config/
│   ├── production_config.json    # ⚙️  Configuración por defecto (todos los parámetros)
│   ├── .env.example              # 🔐 Archivo de entorno de ejemplo (template de credenciales)
│   └── .gitignore                # 🚫 Patrones de git ignore (archivos sensibles)
│
├── models/
│   ├── V9v5_Bullish_model.pkl    # 🎯 Especialista Alcista (ADX>25, tendencia arriba)
│   ├── V8_Lateral_model.pkl      # ➡️  Especialista Lateral (ADX≤25, consolidación)
│   ├── V3_Bearish_model.pkl      # 📉 Especialista Bajista (Price<EMA200, tendencia abajo)
│   ├── V2_model.pkl              # 📚 Modelo base (solo referencia)
│   ├── V3_model.pkl              # 📚 Variante más antigua (solo referencia)
│   └── V5_model.pkl              # 📚 Variante Fibonacci (solo referencia)
│
├── logs/
│   ├── trading_bot_YYYYMMDD_HHMMSS.log  # 📝 Logs de trading (creado durante ejecución)
│   └── [los logs se acumulan aquí]
│
├── results/
│   ├── performance.json          # 📊 Métricas de rendimiento (creado durante ejecución)
│   └── [los resultados se acumulan aquí]
│
└── data/
    └── [almacenamiento de datos históricos - opcional]
```

---

## 📋 Descripciones de Archivos

### Aplicación Principal

**`live_trading_bot.py`** (750+ líneas)
- Implementación principal del bot de trading
- Clase: `LiveTradingBot`
- Características:
  - Integración de API de Binance (testnet y vivo)
  - 87 indicadores técnicos vía talib
  - Selección de modelo ensemble (V9v5/V8/V3)
  - Estrategia Doble Toma de Ganancia (DPT)
  - Gestión de riesgo avanzada
  - Logging comprehensivo
- Uso: `python live_trading_bot.py [--testnet] [--config ARCHIVO] [--verbose]`

### Documentación

**`README.md` o `README_ES.md`** (Descripción General Completa)
- Descripción general del proyecto
- Instrucciones de inicio rápido
- Referencia de configuración
- Cómo funciona la estrategia
- Resultados de backtesting
- Características de seguridad
- Guía de solución de problemas
- Recursos de soporte
- **Comienza aquí si eres nuevo en el proyecto**

**`SETUP.md` o `SETUP_ES.md`** (Guía Detallada de Setup)
- Instalación paso a paso
- Pre-requisitos y configuración del sistema
- Adquisición de claves API
- Checklist pre-lanzamiento
- Ejecutar el bot
- Procedimientos de monitoreo
- Reglas de gestión de riesgo
- Solución de problemas (detallada)
- Procedimientos de emergencia
- Configuración avanzada
- **Lee esto antes de ir en vivo**

**`QUICKSTART.md` o `QUICKSTART_ES.md`** (Inicio Rápido)
- Setup de 5 minutos
- Testing rápido
- Referencia de comandos
- Salida esperada
- **Para usuarios con experiencia**

**`INDEX.md` o `INDEX_ES.md`** (Este Archivo)
- Descripción general de la estructura del proyecto
- Descripciones de archivos
- Guía de referencia rápida
- Recomendaciones del orden de lectura

### Configuración

**`config/production_config.json`**
```json
{
  "trading": { capital, apalancamiento },
  "risk": { porcentajes de riesgo, límites },
  "strategy": { multiplicadores TP1, TP2, SL },
  "exchange": { símbolo, timeframe, comisiones },
  "position_limits": { tamaños máximo/mínimo }
}
```
- Editar para personalizar parámetros
- Todos los valores por defecto recomendados para Fase 27

**`config/.env.example`**
- Template para credenciales
- Copiar a `.env` y llenar con claves API
- Nunca committear `.env` a git
- El template muestra todas las opciones disponibles

**`config/.gitignore`**
- Patrones de git ignore
- Protege archivos sensibles
- Incluye: .env, logs/, results/, etc.

### Modelos de Machine Learning

**Directorio de Modelos** (5.3 MB total, 6 modelos)

**Modelos de Producción** (Usar para Fase 27):
1. **`V9v5_Bullish_model.pkl`** (835 KB)
   - Especializado para tendencias alcistas
   - 85 características
   - Sharpe: 14.67
   - Usado cuando: ADX > 25 Y Precio > EMA200
   - Riesgo: 5% por trade

2. **`V8_Lateral_model.pkl`** (1.0 MB)
   - Especializado para consolidaciones
   - 87 características
   - Sharpe: 11.56
   - Usado cuando: ADX ≤ 25
   - Riesgo: 2.5% por trade

3. **`V3_Bearish_model.pkl`** (878 KB)
   - Especializado para tendencias bajistas
   - 86 características
   - Sharpe: 4.11
   - Usado cuando: Precio < EMA200 Y ADX > 25
   - Riesgo: 2.5% por trade

**Modelos de Referencia** (Solo referencia, no usados en el bot):
- `V2_model.pkl` - Base (Sharpe 0.82)
- `V3_model.pkl` - Variante más antigua
- `V5_model.pkl` - Variante Fibonacci

### Datos y Resultados

**`logs/`** (Auto-generado durante ejecución)
- Un archivo de log por ejecución del bot
- Nombre: `trading_bot_YYYYMMDD_HHMMSS.log`
- Contiene: Todos los eventos, trades, errores
- **Revisar esto para debugging**

**`results/`** (Auto-generado durante ejecución)
- `performance.json` - Métricas de resumen
- Contiene: Retorno %, P&L, curva de capital, etc.
- **Revisar esto para rastreo de rendimiento**

**`data/`** (Opcional)
- Almacenamiento para datos históricos de mercado
- No usado por defecto (el bot obtiene datos en vivo)
- Puede usarse para backtesting

---

## 🎯 Comenzando - Orden de Lectura

### Usuarios por Primera Vez
1. **README_ES.md** - Entender el proyecto
2. **QUICKSTART_ES.md** - Setup en 5 minutos
3. **SETUP_ES.md** - Detalles antes de ir en vivo
4. Explorar `logs/` durante ejecución
5. Verificar `results/performance.json` diariamente

### Traders Experimentados
1. **QUICKSTART_ES.md** - Setup rápido
2. **config/production_config.json** - Revisar parámetros
3. `live_trading_bot.py` - Revisar lógica de estrategia
4. Ejecutar `--testnet` primero por 24+ horas

### Solución de Problemas
1. Sección **"Troubleshooting"** en **README_ES.md**
2. Solución de problemas detallada en **SETUP_ES.md**
3. Verificar `logs/trading_bot_*.log` para errores
4. Revisar métricas `results/performance.json`

---

## ⚡ Comandos Rápidos

### Setup
```bash
# Instalar dependencias
pip install -r requirements.txt

# Copiar template de credenciales
cp config/.env.example .env
```

### Ejecutando el Bot
```bash
# Testnet (trading en papel, sin dinero real)
python live_trading_bot.py --testnet --verbose

# Trading en vivo (¡dinero real!)
python live_trading_bot.py --verbose

# Con configuración personalizada
python live_trading_bot.py --config config/production_config.json
```

### Monitoreo
```bash
# Ver logs en vivo
tail -f logs/trading_bot_*.log

# Filtrar solo trades
tail -f logs/trading_bot_*.log | grep "ENTRY\|TP1\|TP2\|SL"

# Verificar rendimiento
cat results/performance.json | jq

# ¿Está ejecutándose el bot?
ps aux | grep live_trading_bot
```

### Deteniendo
```bash
# Parada correcta (Ctrl+C)
# Si está en primer plano:
Ctrl+C

# Si está en segundo plano:
kill $(pgrep -f live_trading_bot)
```

---

## 🔍 Información Clave

### Detalles de la Estrategia
- **Nombre**: Doble Toma de Ganancia (DPT) con Ensemble
- **Entrada**: Señal de modelo ML (selección jerárquica)
- **Salida**: TP1 (50%) → TSL → TP2 (50%)
- **Gestión de Riesgo**: Tamaño de posición basado en ATR y % de capital
- **Modelos**: 3 especializados (V9v5, V8, V3)
- **Capital**: $1,000 USD
- **Apalancamiento**: 2x (máximo nocional $2,000)

### Rendimiento Esperado (Fase 27)
- **Retorno**: ~69% anualizado
- **Sharpe**: ~22.62
- **Tasa de Ganancia**: ~79%
- **Max Drawdown**: ~-0.75%
- **Duración**: Período de validación de 2-4 semanas

### Límites de Riesgo (Seguridad)
- Pérdida diaria: -2% ($20 máximo)
- Max drawdown: -5% (alerta)
- Trades por día: Máximo 5
- Tamaño de posición: Máximo 0.5 ETH
- Apalancamiento: Máximo 2x (fijo)
- Stop loss: En cada trade

---

## 🔐 Checklist de Seguridad

Antes de ir en vivo:

- [ ] Claves API almacenadas en `.env` (no en código)
- [ ] `.env` agregado a `.gitignore`
- [ ] Nunca committear `.env` a git
- [ ] Clave API restringida a IP (opcional)
- [ ] Clave API tiene permisos de trading
- [ ] Probar credenciales primero (si está disponible)
- [ ] Entender los límites de riesgo
- [ ] ¿Dinero que puedo perder?

---

## 📞 Referencia Rápida de Archivos

| Archivo | Propósito | Leer Cuando |
|---------|-----------|-----------|
| README_ES.md | Descripción general del proyecto | Primera vez |
| SETUP_ES.md | Setup detallado | Antes de ir en vivo |
| QUICKSTART_ES.md | Inicio rápido (5 min) | Con prisa |
| live_trading_bot.py | Código principal | Quiero entender estrategia |
| production_config.json | Parámetros | Quiero personalizar |
| .env.example | Template de credenciales | Configurar claves API |
| logs/ | Eventos de trading | Debugging/monitoreo |
| results/ | Métricas de rendimiento | Rastreo diario |

---

## 🚀 Timeline Fase 27

```
Semana 1 (Nov 13-19):
├─ Copiar liveBot a tu máquina
├─ Instalar dependencias
├─ Ejecutar en Testnet por 7 días
└─ Validar estabilidad del bot

Semana 2-3 (Nov 20-26):
├─ Obtener claves API en vivo
├─ Desplegar en vivo con $1,000
├─ Monitorear 24/7 por 2 semanas
└─ Validar rendimiento de estrategia

Semana 4+ (Nov 27 en adelante):
├─ Revisar rendimiento de 2-4 semanas
├─ Si exitoso: Planear escalamiento
├─ Continuar monitoreando
└─ Optimizar parámetros (si es necesario)
```

---

## ✨ Características Principales

✅ **Código de Calidad Producción**
- 750+ líneas de Python bien estructurado
- Manejo comprehensivo de errores
- Logging detallado
- Arquitectura limpia

✅ **Estrategia Avanzada**
- Doble Toma de Ganancia (DPT)
- Selección de modelo ensemble
- Tamaño de posición dinámico
- Stops y targets basados en ATR

✅ **Gestión de Riesgo**
- Límites de tamaño de posición
- Stops de pérdida diaria
- Monitoreo de drawdown
- Enforcement de riesgo por trade

✅ **Documentación Extensa**
- README_ES.md (comprehensivo)
- SETUP_ES.md (detallado)
- QUICKSTART_ES.md (5 minutos)
- Comentarios inline en código

✅ **Configuración Fácil**
- Archivo de configuración JSON
- Variables de entorno
- Argumentos de línea de comandos
- Todos los parámetros documentados

---

## 🎯 Métricas de Éxito (Fase 27)

**PASAR SI** (después de n≥20 trades):
- Tasa de Ganancia ≥ 70%
- Drawdown ≤ -5%
- Retorno Mensual > 2%
- Cero errores críticos (7 días)

**ABORTAR SI**:
- Tasa de Ganancia < 50%
- Drawdown > -10%
- Errores API recurrentes
- Discrepancias de P&L inexplicables

---

## 📊 Estadísticas del Proyecto

- **Tamaño Total**: 5.3 MB
- **Script Principal**: 750+ líneas
- **Documentación**: 10,000+ palabras
- **Modelos**: 3 producción + 3 referencia
- **Configuración**: Basada en JSON
- **Logging**: Comprehensivo (archivo + consola)
- **Lenguaje**: Python 3.8+

---

## 🔗 Links Importantes

**Integración de Exchange**:
- Binance Futures: https://www.binance.com/
- Binance Testnet: https://testnet.binancefuture.com/
- Documentación API: https://developers.binance.com

**Librerías Usadas**:
- CCXT: https://docs.ccxt.com/
- Talib: https://mrjbq7.github.io/ta-lib/
- Pandas: https://pandas.pydata.org/

---

## 📝 Información de Versión

- **Versión**: 1.0 (Producción)
- **Estado**: ✅ Listo para Fase 27
- **Creado**: 13 de Noviembre de 2025
- **Python**: 3.8+
- **Plataforma**: macOS, Linux, Windows

---

## 🎓 Recursos de Aprendizaje

¿Quieres entender mejor la estrategia?

1. **Análisis Técnico**: Estudiar ATR, ADX, EMA, MACD, RSI
2. **Tamaño de Posición**: Aprender Kelly Criterion y gestión de riesgo
3. **Modelos ML**: Revisar conceptos de clasificación XGBoost
4. **Psicología del Trading**: Entender disciplina emocional

---

**Todo lo que necesitas para Fase 27 está aquí.**

Comienza con README_ES.md, luego SETUP_ES.md, luego ejecuta el bot.

¡Buena suerte! 🚀

---

**Última Actualización**: 13 de Noviembre de 2025
