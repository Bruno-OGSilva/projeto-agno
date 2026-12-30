# 1- IMPORTS =========================================
import requests
import json
import streamlit as st

AGENT_ID = "agente-de-pdf"
ENDPOINT = f"https://projeto-agno-api.onrender.com/agents/{AGENT_ID}/runs"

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

# 3 - Streamlit interface ==========================
st.set_page_config(page_title="Agente Chat PDF")
st.title("Agente Chat PDF")

# 3.1 - Historico ==================================
if "messages" not in st.session_state:
    st.session_state.messages =[]

# 3.2 Mostrar historico ============================
for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        if msg["role"] == "assistant" and msg.get("process"):
            with st.expander(label="Process", expanded=False):
                st.json(msg["process"])
        st.markdown(msg["content"])

# 3.3 Input do Usuario
if prompt := st.chat_input("Digite sua mensagem..."):
    # Adicione a mensagem do usuario (memoria do streamlit)
    st.session_state.messages.append({"role": "user", "content":prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    # Resposta do assistente
    with st.chat_message("assistant"):
        response_placeholder = st.empty()
        full_response = ""

    # Processamento streaming
    for event in get_response_stream(prompt):
        event_type = event.get("event", "")

        if event_type == "ToolCallStarted":
            tool_name = event.get("tool", {}).get("tool_name")
            with st.status(f"Execitamdp {tool_name}...", expanded=True):
                st.json(event.get("tool", {}).get("tool_args", {}))


        # Conteudo da resposta
        elif event_type == "RunContent":
            content = event.get("content", "")
            if content:
                full_response += content
                response_placeholder.markdown(full_response + "▌")

    response_placeholder.markdown(full_response)

    # salvear a resposta e historico na session state
    st.session_state.messages.append({
            "role": "assistant",
            "content": full_response
        }
    )






