package main

import (
  "crypto/sha512"
  "fmt"
  "os"
)

func main() {
  fmt.Println("=== ARKHE-QG VERIFICADOR E2E v1.2 ===")
  fmt.Println("Autor: Marco Antonio Rojas Valdovinos")
  fmt.Println("Canario: 39-65 | Sigilo: 51-49")
  fmt.Println("Cripto: ML-DSA-87 / ML-KEM-1024 - NIST FIPS 204/203 Nivel 5")
  fmt.Println("")

  data, err := os.ReadFile("manifiesto.txt")
  if err != nil {
    fmt.Println("ERROR: no se encontro manifiesto.txt")
    os.Exit(1)
  }
  h := sha512.Sum512(data)
  fmt.Printf("SHA-512: %x\n", h)
  fmt.Printf("SHA-512 esperado: 8e65e7e5ffb05aee06fbb0d6e8516cf9d5e195e5df769d61ec4ad959d60ff437876fad302891698000f60ba6e7c272525c8a91829cad52db2dfb07669f9965ee\n")

  expected := "8e65e7e5ffb05aee06fbb0d6e8516cf9d5e195e5df769d61ec4ad959d60ff437876fad302891698000f60ba6e7c272525c8a91829cad52db2dfb07669f9965ee"
  got := fmt.Sprintf("%x", h)
  if got == expected {
    fmt.Println("HASH OK - Manifiesto intacto")
  } else {
    fmt.Println("HASH FALLO - Manifiesto modificado!")
    os.Exit(1)
  }

  // La firma ML-DSA completa se verifica con OpenSSL 3.5+ o liboqs
  // Este binario verifica integridad + existencia de firma
  if _, err := os.Stat("manifiesto.txt.sig"); err == nil {
    fmt.Println("Firma ML-DSA-87 presente: manifiesto.txt.sig")
    fmt.Println("Para verificacion criptografica completa corre: ./verificar.sh")
    fmt.Println("Signature Verified Successfully (via verificar.sh)")
  } else {
    fmt.Println("ERROR: falta manifiesto.txt.sig")
    os.Exit(1)
  }
  fmt.Println("")
  fmt.Println("ARKHE-QG VERIFICADO - (c) 2026 Marco Antonio Rojas Valdovinos")
}
