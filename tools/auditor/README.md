# Auditor Kronos v2.1 - ARKHE-QG

**Indicadores heuristicos, NO auditoria formal. No es score de seguridad.**

Este script busca patrones de texto en Solidity / Bash / JS.
No hace analisis sintactico, no ejecuta el contrato, no verifica en cadena.

## Que detecta
- `PRIVATE_KEY` asignada o con `export` - NUNCA imprime el valor
- `git add .env` y `.gitignore` real que no protege `.env`
- `rm -rf` destructivo
- `forge script` sin `require(block.chainid == 137)` - 137 mainnet, 80002 amoy
- `.call` sin `require(ok)`, sin `onlyOwner`, sin `nonReentrant`
- Envio de balance completo sin reconciliar `pending`
- `pragma ^` flotante, `tx.origin`, `delegatecall` sin timelock/multisig

## Regla v2.1 - Falso positivo corregido
Si detecta patron:excedente = balance - totalPendingBaja de `[ALTO]` a `[INFO - REVISADO]`.
Significa: parece emergencia corregida que solo mueve excedente.
Aun asi debes verificar manualmente que `totalPending` se actualice en `depositar()` y `retirar()`.

## Uso en Termux - SOLO con fixtures falsos, NUNCA con secretos reales
```bash
python3 tools/auditor/auditor_kronos.py tools/auditor/ejemplo_malo.sol
python3 tools/auditor/auditor_kronos.py tools/auditor/ejemplo_CajaSeguraV3.sol
Verificacion real que el auditor NO hace
Que owner() en Polygonscan sea el TimelockController 48h, no tu wallet
Que totalPending sea correcto - corre forge test
slither . + forge coverage + fork test

Seguridad
No pegues tu PRIVATE_KEY real en terminal, ni en este auditor, ni en ningun chat
Usa: cast wallet import admin --keystore ~/keystore/admin.json y --account admin
Si alguna vez hiciste export PRIVATE_KEY real, ROTA / REVOCA la llave. history -c no basta.

KRONOS3HASH PROTOCOL - Simulacion educativa
