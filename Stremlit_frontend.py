import streamlit as st
from langggraph_backend import workflow
from langchain_core.messages import HumanMessage

st.title("Friday")

#message_history=[]

if "message_history" not in st.session_state:
    st.session_state["message_history"]=[]

for i in st.session_state["message_history"]:
    with st.chat_message(i["role"]):
        st.text(i["content"])


user_input= st.chat_input("Type here")

if user_input:
    st.session_state["message_history"].append({"role":"user", "content": user_input})
    with st.chat_message("user"):
        st.text(user_input)



    response=workflow.invoke({"messages": [HumanMessage(content=user_input)]},
                             config={"configurable": {"thread_id": "1"}})
    ai_message=response["messages"][-1].content
    st.session_state["message_history"].append({"role":"assistant", "content": ai_message})
    with st.chat_message("assistant"):
        st.text(ai_message)