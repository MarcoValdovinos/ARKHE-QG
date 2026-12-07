#!/bin/bash
echo "=== ARKHE-QG VERIFICADOR ==="
echo "Autor: Marco Antonio Rojas Valdovinos"
echo "Canario: 39-65 | Sigilo: 51-49"
openssl pkeyutl -verify -pubin -inkey arkhe_sign_pub.pem -rawin -in manifiesto.txt -sigfile manifiesto.txt.sig
sha512sum manifiesto.txt
