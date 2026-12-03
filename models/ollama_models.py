from langchain_ollama import ChatOllama

reasoning_model = ChatOllama(
    model="llama3.2:3b",
    temperature=0,
    num_ctx=16384
)

writing_model = ChatOllama(
    model="llama3.2:3b",
    temperature=0.5,
    num_ctx=16384
)