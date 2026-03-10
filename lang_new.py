# from langchain.embeddings.openai import OpenAIEmbeddings
# from langchain.vectorstores import Chroma
# from langchain.text_splitter import CharacterTextSplitter
# from langchain import OpenAI, VectorDBQA
# from langchain.document_loaders import TextLoader

# loader = TextLoader('./data/raw')
# documents = loader.load()
# text_splitter = CharacterTextSplitter(chunk_size=1000, chunk_overlap=0)
# texts = text_splitter.split_documents(documents)

# embeddings = OpenAIEmbeddings()
# docsearch = Chroma.from_documents(texts, embeddings)

# qa = VectorDBQA.from_chain_type(llm=OpenAI(), chain_type="stuff", vectorstore=docsearch)
# query = "tell something about weighted blanket"
# qa.run(query)

from gpt_index import GPTSimpleVectorIndex
from langchain.prompts import PromptTemplate
import openai
import streamlit as st
import os

openai.api_key = os.getenv("OPENAI_API_KEY1")

# Define the prompt template
template = """Use the following pieces of context to answer the question at the end. If you don't know the answer, just say that you don't know, don't try to make up an answer.
Context: Child-care and Parenting.
Question: {query}
Answer:"""
prompt_template = PromptTemplate(
    input_variables=["query"],
    template=template

)
print(prompt_template.format(
        query="tell something about weighted blanket"))
