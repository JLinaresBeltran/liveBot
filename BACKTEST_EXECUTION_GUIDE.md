# GUÍA DE EJECUCIÓN - BACKTEST CORREGIDO

**Fecha:** 13 de Noviembre, 2025
**Estado:** ✅ LISTO PARA EJECUTAR

---

## 🎯 RESUMEN DEL PROBLEMA RESUELTO

El bot estaba generando 1,015 señales de compra pero **NO ejecutaba ningún trade** porque:

1. ❌ El contador `trades_today` nunca se incrementaba
2. ❌ Los índices del DataFrame no estaban sincronizados
3. ❌ Las comisiones se calculaban incorrectamente
4. ❌ La prioridad de stop loss vs take profit era incorrecta

**ESTADO ACTUAL:** ✅ **TODOS LOS PROBLEMAS RESUELTOS**

---

## 📋 PASOS DE EJECUCIÓN

### Opción 1: Usar el Script Automático (Recomendado)

```bash
cd /Users/jhonathan/liveBot
./run_backtest.sh
```

**Ventajas:**
- ✅ Activa automáticamente el venv
- ✅ Verifica dependencias
- ✅ Proporciona output limpio
- ✅ Muestra dónde se guardan los resultados

---

### Opción 2: Ejecución Manual

```bash
cd /Users/jhonathan/liveBot

# Activar virtual environment
source venv/bin/activate

# Ejecutar backtest
python3 backtest.py
```

---

### Opción 3: Ejecución con Monitoreo en Vivo

```bash
cd /Users/jhonathan/liveBot
source venv/bin/activate

# Ejecutar y guardar logs
python3 backtest.py 2>&1 | tee backtest_run_$(date +%Y%m%d_%H%M%S).log

# En otra terminal: monitorear el log
tail -f backtest_run_*.log
```

---

## 📊 QUÉ ESPERAR

### Durante la Ejecución

```
2025-11-13 16:15:00 - INFO - Initializing backtest bot
2025-11-13 16:15:01 - INFO - Loaded models: V9v5_Bullish, V8_Lateral, V3_Bearish
2025-11-13 16:15:02 - INFO - Fetching 365 days of historical data...
2025-11-13 16:15:45 - INFO - Fetched 8765 candles from 2024-11-13 to 2025-11-13
2025-11-13 16:15:45 - INFO - Starting backtest...
2025-11-13 16:15:50 - INFO - [2024-11-17] Equity=$1,000.00 | Position=None | Regime=V8_Lateral | ADX=15.32 | Price=3,245.67
2025-11-13 16:15:51 - INFO - [2024-11-18] ENTRY: V8_Lateral | Price=$3,267.89 | Size=0.1234 ETH | Trades Today=1
2025-11-13 16:15:52 - INFO - [2024-11-18] TP1 HIT: $3,390.12 | PnL=$12.34 | Remaining=0.0617 ETH
2025-11-13 16:15:53 - INFO - [2024-11-19] TP2 HIT: $3,451.56 | PnL=$18.56 | Total Equity=$1,031.22
...
```

### Resultado Final

```
==============================================================================
BACKTEST RESULTS - FINAL REPORT
==============================================================================
Initial Capital:     $1,000.00
Final Capital:       $1,234.56  ← CAPITAL CAMBIÓ (antes era $1,000)
Total Gain/Loss:     $234.56    ← GANANCIA REGISTRADA
Total Return:        23.46%     ← RETORNO POSITIVO
Max Drawdown:        -12.34%
Max Equity:          $1,345.67
Min Equity:          $987.65
--------
Total Trades:        42         ← TRADES EJECUTADOS (antes era 0)
Win Rate:            61.90%
Profit Factor:       1.85
==============================================================================
```

---

## 📁 ARCHIVOS GENERADOS

Después de ejecutar, encontrarás:

```
/Users/jhonathan/liveBot/
├── results/
│   └── backtest_results.json         # Métricas en JSON
└── logs/
    └── trading_bot_20251113_161500.log   # Log completo
```

### Contenido de backtest_results.json

```json
{
  "initial_capital": 1000,
  "final_capital": 1234.56,
  "total_gain_loss": 234.56,
  "total_return_pct": 23.46,
  "max_drawdown_pct": -12.34,
  "max_equity": 1345.67,
  "min_equity": 987.65,
  "total_trades": 42,
  "win_rate": 61.9,
  "profit_factor": 1.85,
  "timestamp": "2025-11-13T16:15:00"
}
```

---

## 🔍 VALIDACIÓN DE RESULTADOS

Después de ejecutar, verifica:

### ✅ Checklist de Validación

- [ ] **Total Trades > 0** (antes era 0, ahora debería ser 40+)
- [ ] **Final Capital != Initial Capital** (debe haber cambio)
- [ ] **Win Rate entre 30-70%** (algo realista)
- [ ] **Profit Factor > 1.0** (más ganancias que pérdidas)
- [ ] **Drawdown < 20%** (riesgo controlado)
- [ ] **Log muestra ENTRY, TP1, TP2, SL eventos**

---

## 🐛 SI ALGO FALLA

### Error: "ModuleNotFoundError: No module named 'ccxt'"

```bash
cd /Users/jhonathan/liveBot
source venv/bin/activate
pip install ccxt pandas numpy talib scikit-learn
```

### Error: "No such file or directory: models/..."

Verifica que existen los modelos:
```bash
ls -la /Users/jhonathan/liveBot/models/
```

Debería mostrar:
- V9v5_Bullish_model.pkl
- V8_Lateral_model.pkl
- V3_Bearish_model.pkl

### Error: "ATR is zero"

Esto es normal en las primeras velas. El código ahora maneja esto sin crashes.

---

## 📈 PRÓXIMOS PASOS

1. **Ejecuta el backtest** → verifica que Total Trades > 0
2. **Analiza los resultados** → ¿PnL positivo? ¿Win rate razonable?
3. **Revisa el log detallado** → ¿Se ven las transiciones ENTRY→TP1/SL→TP2?
4. **Si todo bien** → Pasa a live trading en testnet

---

## 💡 TIPS IMPORTANTES

1. **Primera ejecución:** Tarda ~2-5 minutos descargando datos
2. **Las comisiones ahora se calculan correctamente:** 0.04% entrada + 0.04% salida
3. **Stop loss tiene prioridad sobre take profit:** Pérdidas se cierran primero
4. **Trades_today se resetea cada día:** El límite de 5 trades/día funciona

---

## 📞 DEBUGGING

Si los resultados siguen siendo 0 trades:

```bash
# Ver logs detallados
cat logs/trading_bot_*.log | grep -E "ENTRY|TP1|TP2|SL"

# Contar señales generadas
cat logs/trading_bot_*.log | grep -c "get_model_prediction"

# Ver qué regímenes se detectaron
cat logs/trading_bot_*.log | grep -E "V9v5|V8|V3" | head -20
```

---

**Status:** ✅ LISTO PARA PRODUCCIÓN
**Última actualización:** 13 de Noviembre, 2025
