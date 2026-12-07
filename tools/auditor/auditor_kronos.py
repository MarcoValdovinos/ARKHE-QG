# auditor_kronos_v2_1.py - HEURISTICO, NO AUDITORIA FORMAL
# Uso: python3 auditor_kronos_v2_1.py CajaSeguraV3.sol
import re, sys, pathlib

def buscar(texto, patron):
    for i, l in enumerate(texto.splitlines(), 1):
        if re.search(patron, l) and not l.strip().startswith("//") and not l.strip().startswith("#"):
            return i
    return None

def auditar(path):
    texto = pathlib.Path(path).read_text(encoding="utf-8", errors="ignore")
    print("=== AUDITOR KRONOS v2.1 - INDICADORES HEURISTICOS, REQUIERE REVISION MANUAL ===")
    print(f"Archivo: {path} | Lineas: {len(texto.splitlines())}")
    print("Esto NO es auditoria formal. No es score de seguridad.\n")

    def report(sev, titulo, linea, fix):
        loc = f"linea {linea}" if linea else "no encontrado"
        print(f"[{sev}] {titulo} - {loc}")
        print(f"  -> {fix}\n")

    # 1. SECRETOS - nunca imprime valor
    if re.search(r'\b(?:export\s+)?PRIVATE_KEY\s*=\s*["\']?0x[0-9a-fA-F]{8,}', texto):
        report("CRITICO POSIBLE SECRETO", "Posible PRIVATE_KEY asignada. NO se muestra valor.", buscar(texto, r'PRIVATE_KEY'), "Si fue real: REVOCA / ROTA. Usa keystore + --account admin")
    if re.search(r'\bexport\s+PRIVATE_KEY\b', texto):
        report("CRITICO", "export PRIVATE_KEY en shell", buscar(texto, r'export\s+PRIVATE_KEY'), "Nunca export. Usa keystore")

    # 2. .env real
    gitignore = pathlib.Path(".gitignore")
    gitignore_txt = gitignore.read_text(encoding="utf-8", errors="ignore") if gitignore.exists() else ""
    if ".env" in texto and not re.search(r'^\s*\.env\s*$', gitignore_txt, re.M):
        report("ALTO", ".env mencionado pero .gitignore REAL no protege .env", None, "echo .env >> .gitignore ; git rm --cached .env ; git log --all -- .env")
    elif ".env" in texto:
        print("[OK] .gitignore real si protege .env\n")

    if re.search(r'git\s+add\b[^\n]*\.env', texto):
        report("CRITICO", "git add incluye .env", buscar(texto, r'git\s+add'), "No lo ejecutes")

    if re.search(r'\brm\s+.*-rf\b', texto):
        report("ALTO", "rm -rf destructivo", buscar(texto, r'\brm\s+.*-rf'), "No uses alias. Confirmacion manual")

    # 3. DEPLOY chainid
    if re.search(r'forge\s+script', texto):
        if not re.search(r'block\.chainid\s*==\s*(137|80002|31337)', texto):
            report("ALTO", "forge script sin check de block.chainid", buscar(texto, r'forge\s+script'), "require(block.chainid == 137) // 137 mainnet, 80002 amoy")
        else:
            print("[OK] forge script tiene check de chainid\n")

    # 4. SOLIDITY - .call
    if re.search(r'\.call\s*(\{|\()', texto):
        ln = buscar(texto, r'\.call')
        if not re.search(r'require\s*\(\s*ok', texto):
            report("MEDIO", ".call sin check de retorno", ln, "require(ok, 'CALL_FAIL')")
        if not re.search(r'onlyOwner|onlyRole|AccessControl', texto):
            report("ALTO", "Retiro sin control de acceso", ln, "Agrega onlyOwner o AccessControl")
        if not re.search(r'nonReentrant|ReentrancyGuard', texto):
            report("ALTO", "call sin proteccion reentrancia", ln, "ReentrancyGuard + nonReentrant + Checks-Effects-Interactions")

        # --- REGLA v2.1: evita falso positivo en emergencia corregida ---
        tiene_total_pending = "totalPending" in texto
        tiene_excedente = bool(re.search(r'excedente\s*=\s*balance\s*-\s*totalPending|balance\s*-\s*totalPending', texto))
        envia_balance_completo = bool(re.search(r'address\s*\(\s*this\s*\)\.balance', texto))

        if envia_balance_completo and tiene_total_pending and tiene_excedente:
            print("[INFO - REVISADO] Envia balance pero con patron excedente = balance - totalPending")
            print("  -> Parece emergencia corregida: solo mueve excedente, no fondos de usuarios. Verifica manualmente que totalPending se actualice en depositar/retirar.\n")
        elif envia_balance_completo:
            report("ALTO", "Envia balance completo sin reconciliar pending", ln, "Usa pull-payment + totalPending + excedente = balance - totalPending. Si es emergencia, solo mueve excedente")

    if re.search(r'pragma\s+solidity\s+\^', texto):
        report("MEDIO", "pragma ^ flotante", buscar(texto, r'pragma'), "pragma solidity 0.8.20; fija version")
    if re.search(r'tx\.origin', texto):
        report("ALTO", "tx.origin", buscar(texto, r'tx\.origin'), "Usa msg.sender")
    if re.search(r'delegatecall', texto) and not re.search(r'timelock|multisig', texto, re.I):
        report("ALTO", "delegatecall sin timelock/multisig visible", buscar(texto, r'delegatecall'), "Lista blanca + Timelock 48h + multisig 2-de-3")
    if re.search(r'block\.timestamp', texto) and re.search(r'random|rand', texto, re.I):
        report("ALTO", "block.timestamp para azar", buscar(texto, r'block\.timestamp'), "Usa VRF o commit-reveal")
    if re.search(r'npm\s+publish', texto) and "--provenance" not in texto:
        report("MEDIO", "npm publish sin --provenance en texto", buscar(texto, r'npm\s+publish'), "npm publish --access public --provenance")

    print("--- OPORTUNIDADES / CHECKLIST ---")
    for nombre, fix in [("forge coverage","forge coverage"),("slither","slither ."),("timelock","TimelockController 48h"),("multisig","Multisig 2-de-3"),("fork test","forge test --fork-url $RPC_URL"),("provenance","npm publish --provenance")]:
        estado = "presente en texto" if nombre in texto.lower() else "NO visto en texto"
        print(f"- {nombre}: {estado} -> {fix}")
    print("\nFIN. Revisa manualmente cada [CRITICO] y [ALTO].")

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Uso: python3 auditor_kronos_v2_1.py archivo.sol")
        raise SystemExit(1)
    auditar(sys.argv[1])
