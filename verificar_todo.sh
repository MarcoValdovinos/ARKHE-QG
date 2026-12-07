#!/bin/bash
echo "=== ARKHE-QG AUDITORIA E2E ==="
echo "Autor: Marco Antonio Rojas Valdovinos"
echo ""
echo "[1] ARCHIVOS"
ls -l
echo ""
echo "[2] .gitignore - ¿llaves privadas FUERA de GitHub?"
cat .gitignore
echo ""
echo "[3] ¿LLAVES PRIVADAS FILTRADAS EN GITHUB? (debe salir vacio)"
git ls-files | grep -E "priv|private" || echo "OK - No hay llaves privadas en GitHub"
echo ""
echo "[4] TIPO DE LLAVE DE FIRMA - ¿Es post-cuántica?"
head -5 arkhe_sign_pub.pem
openssl pkey -in arkhe_sign_pub.pem -text -noout 2>&1 | head -20
echo ""
echo "[5] TIPO DE LLAVE KEM - ¿Es post-cuántica?"
head -5 arkhe_kem_pub.pem
echo ""
echo "[6] FIRMA - ¿Verifica?"
./verificar.sh
echo ""
echo "[7] HASH - ¿SHA-512 intacto?"
sha512sum -c <<< "8e65e7e5ffb05aee06fbb0d6e8516cf9d5e195e5df769d61ec4ad959d60ff437876fad302891698000f60ba6e7c272525c8a91829cad52db2dfb07669f9965ee  manifiesto.txt" && echo "HASH OK" || echo "HASH FALLÓ"
echo ""
echo "[8] GIT - ¿Repo y commit firmados?"
git log --oneline -3
git remote -v
git status
echo ""
echo "[9] LICENCIA Y DUEÑO"
cat README.md | head -15
cat LICENSE
echo ""
echo "=== FIN AUDITORIA ==="
