# from langchain.agents import Tool
# from gpt_index import GPTSimpleVectorIndex
# from langchain.agents import ZeroShotAgent, Tool, AgentExecutor
# from langchain.chains.conversation.memory import ConversationBufferMemory
# from langchain import LLMChain, OpenAI
# from langchain.prompts import PromptTemplate
# from langchain.agents import ReactDescriptionAgent
# import openai
# import streamlit as st
# import os

# openai.api_key = os.getenv("OPENAI_API_KEY")

# # Define the prompt template
# prompt_template = """Use the following pieces of context to answer the question at the end. If you don't know the answer, just say that you don't know, don't try to make up an answer.
# Context: {context}
# Question: {question}
# Answer:"""
# PROMPT = PromptTemplate(
#     template=prompt_template, input_variables=["question","context"]
# )

# index = GPTSimpleVectorIndex.load_from_disk('./data/index.json')

# # Create the agent
# agent = ReactDescriptionAgent(
#     prompt_template=PROMPT,
#     context="The author grew up in the city of XYZ",
#     question="What did the author do growing up?"
# )

# # Add the tool
# tool = Tool(
#     name="GPT Index",
#     func=lambda q: str(index.query(q)),
#     description="useful for when you want to answer questions about the author. The input to this tool should be a complete english sentence.",
#     return_direct=True
# )
# agent.add_tool(tool)

# # Run the agent
# agent.run()


from gpt_index import GPTSimpleVectorIndex, LLMPredictor, PromptHelper
from langchain import OpenAI


def construct_index(directory_path):
  # set maximum input size
  max_input_size = 4096
  # set number of output tokens
  num_outputs = 256
  # set maximum chunk overlap
  max_chunk_overlap = 20
  # set chunk size limit
  chunk_size_limit = 600

  prompt_helper = PromptHelper(max_input_size, num_outputs, max_chunk_overlap, chunk_size_limit=chunk_size_limit)

  # define LLM
  llm_predictor = LLMPredictor(llm=OpenAI(temperature=0, model_name="text-ada-001", max_tokens=num_outputs))

def ask_bot(input_index = 'index.json'):
  index = GPTSimpleVectorIndex.load_from_disk('./data/index.json')
  while True:
    query = input('What do you want to ask the bot?\n')
    response = index.query(query, response_mode="compact")
    ("\nBot says:\n" + response.response)
    index = construct_index("/content/")
    ask_bot('index.json')