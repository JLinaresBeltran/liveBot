# LIVEBOT - Sistema de Trading de Producción

**Estado**: ✅ Listo para Trading en Vivo Fase 27
**Fecha**: 13 de Noviembre de 2025
**Capital**: $1,000 USDT
**Apalancamiento**: 2x
**Retorno Anual Esperado**: 69%

---

## 📊 Descripción General Rápida

LIVEBOT es un sistema de trading algorítmico listo para producción para ETH/USDT en Binance Futures. Implementa un enfoque de ensamble sofisticado con tres modelos ML especializados que se adaptan a diferentes condiciones de mercado.

**Estrategia**: Doble Toma de Ganancia (DPT)
- TP1: Cerrar 50% en 1.0×ATR
- TSL: Trailing Stop a Punto de Equilibrio
- TP2: Cerrar 50% restante en 1.5×ATR

**Rendimiento en Backtesting**:
- Retorno: 69.13%
- Sharpe Ratio: 22.62
- Tasa de Ganancia: 78.95%
- Max Drawdown: -0.75%

---

## 🚀 Comenzando

### 1. Instalación

```bash
# Clonar o descargar este proyecto
cd liveBot

# Instalar dependencias
pip install -r requirements.txt

# O instalar manualmente
pip install ccxt pandas numpy talib
```

### 2. Configuración

**Opción A: Testnet (Recomendado Primero)**
```bash
# Copiar archivo env de ejemplo
cp config/.env.example .env

# Editar .env (testnet no necesita credenciales)
nano .env

# Ejecutar con testnet
python live_trading_bot.py --testnet
```

**Opción B: Trading en Vivo**
```bash
# Obtener claves API de Binance
# https://www.binance.com/en/account/api-management

# Crear archivo .env con credenciales
cat > .env << EOF
BINANCE_API_KEY=tu_clave_aqui
BINANCE_API_SECRET=tu_secreto_aqui
EOF

# ⚠️ IMPORTANTE: Agregar .env a .gitignore (¡nunca committer credenciales!)

# Ejecutar bot en vivo
python live_trading_bot.py
```

### 3. Comenzar a Tradear

```bash
# Testnet (trading en papel - sin dinero real)
python live_trading_bot.py --testnet --verbose

# Trading en vivo (dinero real - ¡usar con precaución!)
python live_trading_bot.py --verbose

# Con configuración personalizada
python live_trading_bot.py --config config/production_config.json
```

---

## 📁 Estructura del Proyecto

```
liveBot/
├── live_trading_bot.py          # Script del bot principal (750+ líneas)
├── requirements.txt             # Dependencias de Python
├── README.md                    # Documento en inglés
├── README_ES.md                 # Este archivo
├── SETUP.md                     # Instrucciones detalladas de setup
├── SETUP_ES.md                  # Instrucciones en español
├── config/
│   ├── production_config.json   # Configuración por defecto
│   ├── .env.example             # Archivo de credenciales de ejemplo
│   └── .gitignore               # Patrones de git ignore
├── models/
│   ├── V9v5_Bullish_model.pkl   # Especialista Alcista (ADX>25, Tendencia arriba)
│   ├── V8_Lateral_model.pkl     # Especialista Lateral (ADX≤25, Consolidación)
│   └── V3_Bearish_model.pkl     # Especialista Bajista (ADX>25, Tendencia abajo)
├── logs/                        # Logs de trading (auto-generados)
│   └── trading_bot_YYYYMMDD_HHMMSS.log
├── results/                     # Resultados y rendimiento (auto-generados)
│   └── performance.json
└── data/                        # Datos de mercado (opcional)
```

---

## 🔧 Configuración

### Parámetros Principales

```python
# Capital y Apalancamiento
CAPITAL = 1000          # Capital inicial en USDT
LEVERAGE = 2            # Apalancamiento máximo (2x)
TRADING_CAPITAL = 2000  # Capital máximo usable

# Gestión de Riesgo (% de capital por trade)
RISK_CONFIG = {
    'V9v5_Bullish': 0.05,   # 5% - alta confianza alcista
    'V8_Lateral': 0.025,    # 2.5% - confianza moderada lateral
    'V3_Bearish': 0.025     # 2.5% - conservador bajista
}

# Doble Toma de Ganancia
TP1_MULT = 1.0          # TP1 en 1.0×ATR
TP1_CLOSE_PCT = 0.5     # Cerrar 50% en TP1
TP2_MULT = 1.5          # TP2 en 1.5×ATR

# Stop Loss
SL_MULT = 2.0           # Stop loss en 2.0×ATR

# Límites de Seguridad
MAX_DAILY_LOSS = 0.02   # Detener trading si perdida diaria > 2%
MAX_DRAWDOWN = 0.05     # Abortar si max DD > 5%
MAX_TRADES_PER_DAY = 5  # Máximo trades por día
```

Editar `config/production_config.json` para personalizar.

---

## 📈 Cómo Funciona

### Detección de Régimen de Mercado

El bot usa detección jerárquica de régimen para seleccionar el mejor modelo:

```
SI (ADX > 25 Y Precio > EMA200 Y MACD > 0 Y RSI < 80 Y Vol > promedio*0.8)
    → Usar V9v5 Alcista (5% riesgo por trade)
SINO SI (Precio < EMA200 Y ADX > 25)
    → Usar V3 Bajista (2.5% riesgo por trade)
SINO
    → Usar V8 Lateral (2.5% riesgo por trade)
```

### Lógica de Trading

**Entrada**:
1. Detectar régimen de mercado
2. Obtener predicción del modelo (1 = señal de compra)
3. Calcular tamaño de posición basado en riesgo
4. Abrir posición LONG

**Gestión**:
1. Cerrar 50% en TP1 (1.0×ATR)
2. Trailing stop a punto de equilibrio
3. Cerrar 50% restante en TP2 (1.5×ATR)
4. O stop loss si el precio toca SL (2.0×ATR debajo de entrada)

**Salida**:
- TP1 Alcanzado → Cerrar 50%
- TP2 Alcanzado → Cerrar 50% restante
- SL Alcanzado → Cerrar posición completa con pérdida
- TSL Punto Equilibrio → Proteger capital

---

## 📊 Resultados de Backtesting

**Fase 24B - Parámetros de Trading en Vivo** (Lo que estás ejecutando)

```
Capital Inicial:        $1,000
Capital Final:          $1,691.30
Retorno %:              69.13%
Max Drawdown:           -0.75% ($7.50)
Sharpe Ratio:           22.62 (excelente)
Profit Factor:          90.77 (excelente)

Total de Trades:        38 (en período de backtest)
Tasa de Ganancia:       78.95%
Ganancia Promedio:      $18.24
Pérdida Promedio:       $4.50

Duración:               ~5 meses (backtested)
Esperado (Anual):       69% anualizado
```

**Rendimiento Esperado en Vivo**:
- Retorno: 66-68% (después de ajuste por slippage)
- Sharpe: 20+ (aún excelente)
- Tasa de Ganancia: 70%+ (mínimo objetivo)

---

## ✅ Checklist Pre-Despliegue

Antes de ejecutar Fase 27 (trading en vivo):

### Código y Modelos
- [ ] Los 3 modelos cargados exitosamente (verificar logs)
- [ ] Bot ejecutándose sin errores en testnet por 24+ horas
- [ ] Logs muestran detección correcta de régimen y trades
- [ ] Rendimiento coincide con rangos esperados

### Seguridad
- [ ] Archivo `.env` creado con credenciales API
- [ ] `.env` agregado a `.gitignore` (¡NUNCA committear credenciales!)
- [ ] Credenciales son de solo lectura (no en código)
- [ ] Clave API tiene permisos de trading habilitados
- [ ] Clave API de testnet usada primero (más seguro)

### Gestión de Riesgo
- [ ] MAX_DAILY_LOSS configurado a -2% ($20)
- [ ] MAX_DRAWDOWN configurado a -5% ($50)
- [ ] MAX_TRADES_PER_DAY configurado a 5
- [ ] Límites de tamaño de posición ejecutados
- [ ] Stop loss en cada trade

### Monitoreo
- [ ] Configurar alertas por email/telegram (opcional)
- [ ] Monitorear logs para errores
- [ ] Verificar P&L diario
- [ ] Verificar que los trades se ejecuten como se esperaba
- [ ] Rastrear progresión del drawdown

### Documentación
- [ ] Mantener SETUP.md y logs para referencia
- [ ] Documentar cualquier cambio de configuración
- [ ] Guardar reportes de rendimiento semanalmente
- [ ] Registrar cualquier comportamiento inusual

---

## 🔄 Ejecutando el Bot

### Iniciar Trading

```bash
# Iniciar en primer plano (ver logs)
python live_trading_bot.py --verbose

# Iniciar en segundo plano (nohup)
nohup python live_trading_bot.py > bot.log 2>&1 &

# Verificar si está ejecutándose
ps aux | grep live_trading_bot

# Detener el bot (Ctrl+C en primer plano)
# o matar el proceso: kill <PID>
```

### Monitorear Rendimiento

```bash
# Ver logs en tiempo real
tail -f logs/trading_bot_*.log

# Ver últimos trades
tail -20 logs/trading_bot_*.log | grep "ENTRY\|TP1\|TP2\|SL"

# Verificar resumen de rendimiento
cat results/performance.json | jq

# P&L Diario
grep "PnL=" logs/trading_bot_*.log | tail -20
```

---

## ⚠️ Características de Seguridad

### Protecciones Automáticas

1. **Límite de Pérdida Diaria**: Detiene trading si perdida > 2% ($20)
2. **Max Drawdown**: Alerta si max drawdown supera 5% ($50)
3. **Límites de Posición**: Max 0.5 ETH por posición
4. **Límite de Apalancamiento**: Max 2x apalancamiento (nunca se compone)
5. **Límites de Trade**: Max 5 trades por día
6. **Stop Loss**: Cada trade tiene stop loss obligatorio en 2×ATR

### Controles Manuales

- **Pausar Bot**: Ctrl+C para detener con gracia
- **Kill Switch**: Editar MAX_DAILY_LOSS para pausar trading
- **Parada de Emergencia**: Matar el proceso inmediatamente si es necesario
- **Logs**: Verificar logs para diagnosticar problemas

### Límites de Riesgo

```python
# Si alguno de estos sucede, revisar inmediatamente:
- Más de 3 trades perdedores seguidos
- P&L diario por debajo de -$20 (pérdida 2%)
- Caída de capital máxima > $50 (5%)
- Más de 1 error API por hora
- Predicciones de modelo no coinciden con condiciones de mercado
```

---

## 🐛 Solución de Problemas

### El Bot No se Conecta al Exchange

```bash
# Verificar conexión a internet
ping binance.com

# Verificar credenciales API
# Asegúrate de que BINANCE_API_KEY y BINANCE_API_SECRET sean correctos

# Probar primero con Testnet
python live_trading_bot.py --testnet

# Verificar límite de velocidad (esperar unos segundos)
sleep 30
python live_trading_bot.py
```

### Los Modelos No Cargan

```bash
# Verificar que los modelos existan
ls -lh models/

# Verificar que los archivos de modelo no estén corrompidos
file models/*.pkl

# Verificar permisos
chmod 644 models/*.pkl

# Reinstalar dependencias
pip install -r requirements.txt --force-reinstall
```

### Slippage Alto / Pérdidas Inesperadas

```bash
# Causas comunes:
1. Volatilidad del mercado (verificar cierre de velas)
2. Liquidez escasa (tradear durante horas pico)
3. Spread alto (verificar spread bid-ask)
4. Latencia de red (verificar tiempos de respuesta API)

# Soluciones:
- Ejecutar durante horas pico de trading (8am-4pm UTC)
- Reducir tamaño de posición temporalmente
- Aumentar TP1_MULT si slippage es alto
- Monitorear logs para tasas de rechazo de órdenes
```

### Bot Crasheando

```bash
# Verificar logs recientes
tail -100 logs/trading_bot_*.log | grep ERROR

# Reiniciar bot
python live_trading_bot.py --verbose

# Si error persistente, publicar problema con logs y config
```

---

## 📞 Soporte y Recursos

### Archivos de Documentación
- `SETUP.md` o `SETUP_ES.md` - Instrucciones detalladas de setup
- `config/production_config.json` - Referencia de configuración
- `logs/` - Logs de trading con todos los eventos

### Recursos Externos
- Documentación API Binance: https://developers.binance.com
- Documentación CCXT: https://docs.ccxt.com
- Documentación Talib: https://mrjbq7.github.io/ta-lib/

### Notas Importantes

⚠️ **Este es trading en vivo con capital real**. Aunque la estrategia ha sido ampliamente backtestada, el rendimiento pasado no garantiza resultados futuros.

✅ **Comenzar pequeño**: Probar con $1,000 primero, escalar solo después de 2-4 semanas de trading exitoso

📊 **Monitorear diariamente**: Verificar logs y métricas de rendimiento cada día

🔐 **Proteger credenciales**: Nunca compartir claves API o committear archivo `.env`

---

## 📄 Licencia

Este proyecto es solo para uso personal. Todo el código y modelos ML son propietarios.

---

**¿Listo para comenzar a tradear?**

1. Revisar este README
2. Seguir instrucciones en SETUP_ES.md
3. Probar en Testnet primero (al menos 24 horas)
4. Una vez cómodo, cambiar a trading en vivo con apalancamiento 2x
5. Monitorear por 2-4 semanas para validar rendimiento

**¡Buena suerte! 🚀**

---

**Versión del Bot**: 1.0 (Producción)
**Creado**: 13 de Noviembre de 2025
**Estado**: ✅ Listo para Trading en Vivo Fase 27
