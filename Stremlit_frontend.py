import streamlit as st
from langggraph_backend import workflow
from langchain_core.messages import HumanMessage
import uuid


st.title("SEC Filing Chatbot")

#********************************************************UTILITY FUNCTIONS**************************
def generate_thread_id():
    thread_id=uuid.uuid4()
    return thread_id


def reset_chat():
    thread_id=generate_thread_id()
    st.session_state["thread_id"]=thread_id
    add_thread(st.session_state["thread_id"])
    st.session_state["message_history"]=[]

def add_thread(thread_id):
    if thread_id not in st.session_state["chat_threads"]:
        st.session_state["chat_threads"].append(thread_id)

def load_conversation(thread_id):
    return workflow.get_state(config={"configurable": {"thread_id":thread_id}}).values["messages"]



#message_history=[]

#*************************************************************SETUP****************************************************

if "message_history" not in st.session_state:
    st.session_state["message_history"]=[]

if "thread_id" not in st.session_state:
    st.session_state["thread_id"]=generate_thread_id()

if "chat_threads" not in st.session_state:
    st.session_state["chat_threads"]=[]

add_thread(st.session_state["thread_id"])

#*************************************************************SIDEBAR UI**************************************************

st.sidebar.title("SEC Filing Chatbot")

if st.sidebar.button("New chat"):
    reset_chat()

st.sidebar.header("My Conversations")

for thread_id in st.session_state["chat_threads"]:
    if st.sidebar.button(str(thread_id)):
        st.session_state["thread_id"]=thread_id
        messages=load_conversation(thread_id)

        temp_messages=[]

        for msg in messages:
            if isinstance(msg, HumanMessage):
                role="user"
            else:
                role="assistant"
            temp_messages.append({"role":role, "content":msg.content})

        st.session_state["message_history"]=temp_messages


#*************************************************************MAIN UI**************************************************
for i in st.session_state["message_history"]:
    with st.chat_message(i["role"]):
        st.text(i["content"])


user_input= st.chat_input("Type here")

if user_input:
    st.session_state["message_history"].append({"role":"user", "content": user_input})
    with st.chat_message("user"):
        st.text(user_input)



   
    config={"configurable": {"thread_id": st.session_state["thread_id"]}}

    with st.chat_message("assistant"):
        ai_message=st.write_stream(
           message_chunk for message_chunk, metadata in workflow.stream(
                {"messages": [HumanMessage(content=user_input)]},
                config=config,
                stream_mode="messages"
            )
        )
    st.session_state["message_history"].append({"role":"assistant", "content": ai_message})   






