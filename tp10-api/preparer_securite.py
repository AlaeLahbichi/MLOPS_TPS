"""Genere une cle locale et des certificats de test; ne jamais commiter les sorties."""
from pathlib import Path
import secrets
import trustme
root = Path(__file__).resolve().parent
env = root / ".env"
if not env.exists():
    env.write_text("API_KEY=" + secrets.token_urlsafe(32) + "\nLIMITE_PAR_MINUTE=60\n")
    print("Cle generee dans .env")
else:
    print(".env existe deja : conserve")
certs = root / "certs"
certs.mkdir(exist_ok=True)
ca = trustme.CA()
server = ca.issue_cert("localhost", "127.0.0.1", "::1")
server.cert_chain_pems[0].write_to_path(certs / "server.pem")
server.private_key_pem.write_to_path(certs / "server.key")
ca.cert_pem.write_to_path(certs / "client.pem")
print("Certificats locaux generes dans certs/")
