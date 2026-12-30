# ---------------------------------------------------------------
# Conta Corrente Bancaria - Fast API
# Gerenciar saques e depósitos de uma conta corrente bancária.
# ---------------------------------------------------------------

# Importar as bibliotecas necessárias
from fastapi import FastAPI
import uvicorn
from pydantic import BaseModel, Field

# Instancia do FastAPI
app = FastAPI(
    title="Conta Bancaria - Conta Corrente",
    description="Uma API simples para gerenciar saques e depósitos de uma conta corrente bancária",
    version="1.0.0",
    contact={
        "name": "Asimov",
        "email": "asimov@fastapi.com"
    }
)

# Adicionar clientes
db_clientes = {
    "Joao":500,
    "Pedro":0,
    "Maria":0,
}

# Criar uma classe para as movimentações da conta corrente OBS: usar Pydantic para nao acontecer erros.
class Movimentacao(BaseModel):
    cliente: str = Field(..., description="Nome do cliente")
    valor: float = Field(..., gt=0, description="Valor da movimentação")

# Criar endpoint Home (raiz)
@app.get("/")
def read_root():
    return {"message": "Bem-vindo à API de Conta Corrente Bancária"}


# Criar um endpoint para consultar saldos
@app.post("/saldo")
def saldo(cliente: str):
    return {"message": f"Saldo do cliente {cliente}: R${db_clientes[cliente]:.2f}"}

# Criar um endpoint para realizar saques
@app.post("/saque")
def saque(movimentacao: Movimentacao):
    db_clientes[movimentacao.cliente] -= movimentacao.valor
    return {"message": {"cliente": movimentacao.cliente, "valor_movimentacao": -movimentacao.valor, "saldo_atual": db_clientes[movimentacao.cliente]}}


# Criar um endpoint para realizar depósitos
@app.post("/deposito")
def deposito(movimentacao: Movimentacao):
    db_clientes[movimentacao.cliente] += movimentacao.valor
    return {"message": {"cliente": movimentacao.cliente, "valor_movimentacao": movimentacao.valor, "saldo_atual": db_clientes[movimentacao.cliente]}}

# Run
if __name__ == "__main__":
    uvicorn.run("exemplo2:app", host="127.0.0.1", port=8000, reload=True)