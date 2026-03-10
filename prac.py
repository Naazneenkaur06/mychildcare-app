# import streamlit as st
# import openai
# from langchain import LLMChain, OpenAI
# from gpt_index import GPTSimpleVectorIndex, LLMPredictor, PromptHelper, SimpleDirectoryReader, BeautifulSoupWebReader
# import os
# import csv
# import re
# import urllib.parse
# from langchain import OpenAI

# urls = []
# with open('data/urls.csv', 'r') as f:
#     reader = csv.reader(f)
#     for row in reader:
#         # Check if the string is a valid URL
#         if re.match(r'^(http|https)://', row[0]):
#             urls.append(row[0])
#         # Check if the string is a valid relative URL
#         elif re.match(r'^[a-zA-Z0-9_/.-]*$', row[0]):
#             urls.append(urllib.parse.urljoin('https://example.com/', row[0]))

# def construct_index(directory_path):

#     # set maximum input size
#     max_input_size = 4096

#     # set number of output tokens
#     num_outputs = 256

#     # set maximum chunk overlap
#     max_chunk_overlap = 20

#     # set chunk size limit
#     chunk_size_limit = 600

#     prompt_helper = PromptHelper(
#         max_input_size, num_outputs, max_chunk_overlap, chunk_size_limit=chunk_size_limit)

#     # define LLM
#     llm_predictor = LLMPredictor(llm=OpenAI(
#         temperature=0, model_name="text-ada-001", max_tokens=num_outputs))

#     documents = BeautifulSoupWebReader(directory_path).load_data(urls=urls)

#     index = GPTSimpleVectorIndex(
#         documents, llm_predictor=llm_predictor, prompt_helper=prompt_helper)

#     # save index to disk
#     index.save_to_disk('./data/index.json')
#     return index

# openai.api_key = os.getenv("OPENAI_API_KEY")

# st.header("CHILD CARE APP")

# def ask_bot(input_index='index.json'):
#     index = GPTSimpleVectorIndex.load_from_disk(input_index)

#     query = st.text_area('What do you want to ask the bot?\n')
#     if st.button("GENERATE RESPONSE"):
#         urls = []
#         response = index.query(query, response_mode="compact")
#         st.write("\nBot says:\n" + response.response)
#         sources = response.source_nodes
#         for s in sources:
#             urls.append(s.extra_info['URL'])
#         for url in urls:
#             st.write(f"<a href='{url}'>{url}</a>", unsafe_allow_html=True)

# index = construct_index('./data/')
# ask_bot('./data/index.json')
# import openai
# import os
# from langchain import OpenAI
# openai.api_key = os.getenv("OPENAI_API_KEY")
# llm = OpenAI(model_name="text-ada-001")
# response = llm("Hello, world!")
# print(response)


import numpy as np
import cv2
import os
 
width = 1280
hieght = 720
channel = 3
 
fps = 30
sec = 5
 
# Syntax: VideoWriter_fourcc(c1, c2, c3, c4) # Concatenates 4 chars to a fourcc code
#  cv2.VideoWriter_fourcc('M','J','P','G') or cv2.VideoWriter_fourcc(*'MJPG)
 
fourcc = cv2.VideoWriter_fourcc(*'mp4v') # FourCC is a 4-byte code used to specify the video codec.
# A video codec is software or hardware that compresses and decompresses digital video. 
# In the context of video compression, codec is a portmanteau of encoder and decoder, 
# while a device that only compresses is typically called an encoder, and one that only 
# decompresses is a decoder. Source - Wikipedia
 
#Syntax: cv2.VideoWriter( filename, fourcc, fps, frameSize )
# video = cv2.VideoWriter('test1.mp4', fourcc, float(fps), (width, hieght))
 
# for frame_count in range(fps*sec):
#     img = np.random.randint(0,255, (hieght, width, channel), dtype = np.uint8)
#     video.write(img)
 
# video.release()


import streamlit as st

def long_computation():
    import time
    time.sleep(10)

st.header("TEST DOWNLOAD BUTTON")

with st.spinner("Running a long computation.."):
    long_computation()

st.download_button("Download", "a")



