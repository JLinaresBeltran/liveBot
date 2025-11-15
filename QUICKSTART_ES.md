# LIVEBOT - Guía de Inicio Rápido

**Comenzar a tradear en 5 minutos** ⚡

---

## 🚀 Setup Rápido (5 minutos)

### 1. Instalar Dependencias
```bash
pip install -r requirements.txt
```

### 2. Crear Archivo de Entorno
```bash
cp config/.env.example .env
```

### 3. Ejecutar en Testnet (No se necesitan credenciales)
```bash
python live_trading_bot.py --testnet --verbose
```

**Salida esperada**:
```
[INFO] Inicializando LiveTradingBot (testnet=True)
[INFO] Conectado a Testnet de Binance
[INFO] Modelo cargado: V9v5_Bullish
[INFO] Modelo cargado: V8_Lateral
[INFO] Modelo cargado: V3_Bearish
[INFO] Inicialización del bot completada
[INFO] Iniciando modo trading EN VIVO
[INFO] Estado: Equity=$1000.00 DailyPnL=$0.00 Regime=V8_Lateral Price=$4154.60 ADX=22.3
```

¡Hecho! ✅ El bot está ejecutándose en testnet.

---

## 📊 ¿Qué está sucediendo?

El bot está:
- ✅ Conectándose al Testnet de Binance
- ✅ Cargando 3 modelos ML especializados
- ✅ Obteniendo datos de mercado en vivo
- ✅ Analizando régimen de mercado (Alcista/Lateral/Bajista)
- ✅ Esperando señales de entrada
- ✅ Ejecutando estrategia de Doble Toma de Ganancia cuando se cumplen condiciones

---

## 🔄 Siguientes Pasos

### Opción A: Probar durante 24+ Horas
```bash
# Dejar ejecutándose toda la noche
# Verificar logs para trades y señales

tail -f logs/trading_bot_*.log
```

### Opción B: Ir en Vivo (Después de Validar en Testnet)
```bash
# 1. Obtener claves API de Binance:
#    https://www.binance.com/en/account/api-management

# 2. Agregar a archivo .env:
#    BINANCE_API_KEY=tu_clave
#    BINANCE_API_SECRET=tu_secreto

# 3. Iniciar trading en vivo:
python live_trading_bot.py --verbose
```

---

## 📈 Entendiendo la Salida

```
[INFO] ENTRY: V9v5_Bullish LONG @ 4083.82 Size=0.0625 SL=3987.23 TP1=4183.82 TP2=4245.18
       ↑ Señal de entrada - Bot abrió posición
       - Modelo: V9v5 (régimen alcista)
       - Precio: $4,083.82
       - Stop Loss: $3,987.23
       - Take Profit 1: $4,183.82 (cerrar 50%)
       - Take Profit 2: $4,245.18 (cerrar 50% restante)

[INFO] TP1 HIT: Cerrado 50% @ 4183.82 PnL=+$6.25
       ↑ Primer take profit alcanzado - 50% de posición cerrada con ganancia +$6.25

[INFO] TP2 HIT: Cerrado restante @ 4245.18 PnL=+$10.12
       ↑ Segundo take profit alcanzado - Trade completado, ganancia total +$10.12

[INFO] Estado: Equity=$1,051.40 DailyPnL=$51.40 Regime=V8_Lateral Price=$4154.60 ADX=22.3
       ↑ Actualización de estado cada hora:
       - Capital actual: $1,051.40 (↑ $51.40 desde inicio)
       - Ganancia diaria: $51.40
       - Régimen de mercado: Lateral (consolidando)
       - Precio actual: $4,154.60
       - ADX: 22.3 (fortaleza de tendencia)
```

---

## ✅ Checklist: ¿Todo está funcionando?

Después de ejecutar por 1-2 horas, verificar:

- [ ] Bot se conecta sin errores
- [ ] Modelos cargados exitosamente (3 total)
- [ ] Datos obtenidos cada hora
- [ ] Detección de régimen funcionando (logs muestran V9v5/V8/V3)
- [ ] Sin errores API
- [ ] Capital actualizado (debe ser $1,000 si no hay trades aún)

Si todos ✅, ¡estás listo para continuar!

---

## 🚨 Parada de Emergencia

Si algo sale mal:
```bash
# Detener bot (Ctrl+C en terminal)
Ctrl+C

# O en otra terminal:
kill $(pgrep -f live_trading_bot)
```

---

## 📚 Documentación Completa

- **README.md** o **README_ES.md** - Descripción general completa
- **SETUP.md** o **SETUP_ES.md** - Setup detallado y solución de problemas
- **config/production_config.json** - Opciones de configuración
- **logs/** - Logs de trading con todos los eventos

---

## 🎯 Métricas Clave (Esperadas)

Después de 1-2 semanas en testnet:
- **Retorno**: 5-15% (anualiza a 60-180%)
- **Tasa de Ganancia**: 70%+
- **Drawdown**: < 5% ($50)
- **Trades**: 2-5 por semana

---

## 💡 Consejos Profesionales

1. **Monitorear diariamente** - Verificar logs para errores, trades y P&L
2. **Comenzar pequeño** - Usar $1,000 primero, escalar después de 2-4 semanas
3. **Tradear durante horas pico** - 8am-4pm UTC para mejor liquidez
4. **Dejar ejecutar** - No sobre-tradear o cerrar posiciones por pánico
5. **Mantener credenciales seguras** - Nunca compartir claves API

---

## 🔗 Comandos Útiles

```bash
# Ver logs en vivo
tail -f logs/trading_bot_*.log

# Filtrar solo trades
tail -f logs/trading_bot_*.log | grep "ENTRY\|TP1\|TP2\|SL"

# Verificar si bot está ejecutándose
ps aux | grep live_trading_bot

# Ver rendimiento más reciente
cat results/performance.json | jq
```

---

**¿Listo para tradear?** 🚀

¡Comienza ahora con `python live_trading_bot.py --testnet`!

¿Necesitas ayuda? Lee SETUP_ES.md para instrucciones detalladas.

---

**Versión**: 1.0
**Estado**: ✅ Listo para Producción
**Fecha**: 13 de Noviembre de 2025
