def get_retriever_tool(api_key, session_id):
    vectorstore = get_chroma_vectorstore(api_key)
    # ruleid: secureloop.chroma-retriever-without-session-filter
    retriever = vectorstore.as_retriever()
    return create_retriever_tool(retriever)


def get_retriever_tool_fixed(api_key, session_id):
    vectorstore = get_chroma_vectorstore(api_key)
    # ok: secureloop.chroma-retriever-without-session-filter
    retriever = vectorstore.as_retriever(
        search_kwargs={"filter": {"session_id": session_id}}
    )
    return create_retriever_tool(retriever)


def unrelated_retriever(vectorstore):
    # ok: secureloop.chroma-retriever-without-session-filter
    return vectorstore.as_retriever()
