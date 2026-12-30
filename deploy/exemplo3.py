# 1- IMPORTS =========================================
import requests
import json
from pprint import pprint

AGENT_ID = "agente-de-pdf"
ENDPOINT = f"http://localhost:7777/agents/{AGENT_ID}/runs"

# 2- Conexao com o Agno ===============================
def get_response_stream(message: str):
    response = requests.post(
        url=ENDPOINT,
        data={
            "message": message,
            "stream": "true"
            },
            stream=True
        )

    # 2.1 - Streaming (processamento) =================
    for line in response.iter_lines():
        if line:
            # Parse server-sent events (SSE)
            if line.startswith(b"data: "):
                data = line[6:] # Remove the "data: " prefix
                try:
                    event = json.loads(data)
                    yield event
                except json.JSONDecodeError:
                    continue

# 3- Printa a resposta ========================
def print_streaming_response(message: str):
    for event in get_response_stream(message):
        event_type = event.get("event", "")

        # Inicio da execução
        if event_type == "RunStarted":
            print("Execucao iniciada...")
        
        # Conteúdo da resposta
        if event_type == "RunContent":
            content = event.get("content", "")
            if content:
                print(content, end="", flush=True)

        # Tool call iniciada
        elif event_type == "ToolCallStarted":
            tool = event.get("tool", {})
            tool_name = tool.get("tool_name", "Unknown")
            tool_args = tool.get("tool_args", {})
            print(f"TOOL INCIADA: {tool_name}")
            print(f"ARGUMENTOS: {json.dumps(tool_args, indent=2)}")

        elif event_type == "ToolCallCompleted":
            tool_name = event.get("tool", {}).get("tool_name")
            print(f"TOOL CONCLUIDA: {tool_name}")
            print("-" * 50)

        # Fim da execução
        elif event_type == "RunCompleted":
            print("\nExecucao concluida.")
            metrics = event.get("metrics", {})
            if metrics:
                print(f"METRICAS: {json.dumps(metrics, indent=2)}")
            print("-" * 50)


# 4- Run ===============================================

if __name__ == "__main__":
    message = input("Digite uma mensagem: ")
    print_streaming_response(message)
    
    while True:
        message = input("Digite uma mensagem: ")
        print_streaming_response(message)
