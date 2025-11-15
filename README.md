To run frontend
- podman run -it --rm   --network host   -v $PWD/frontend:/app   -w /app   zeph-frontend

To run opracle
- podman run --rm \
  -e CONTRACT_ADDRESS=0x5FbDB2315678afecb367f032d93F642f64180aa3 \
  zeph-oracle
  
- local
    cd oracle
    python3 -m venv .venv
    source .venv/bin/activate
    pip install -r requirements.txt
    python ./main.py --secret 0xac0974bec39a17e36ba4a6b4d238ff944bacb478cbed5efcae784d7bf4f2ff80 0x5FbDB2315678afecb367f032d93F642f64180aa3

To deploy contract
- forge create \
    --private-key 0xac0974bec39a17e36ba4a6b4d238ff944bacb478cbed5efcae784d7bf4f2ff80 \
    --rpc-url http://localhost:8545 \
    --broadcast \
    ChatBot \
    --constructor-args localhost 00d795c033fb4b94873d81b6327f5371768ffc6fcf 0xf39Fd6e51aad88F6F4ce6aB8827279cffFb92266


run everything locally
- podman-compose -f compose.localnet.yaml up


