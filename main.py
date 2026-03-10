import wave
from gpt_index import GPTSimpleVectorIndex
from langchain.prompts import PromptTemplate
import openai
import streamlit as st
from streamlit_option_menu import option_menu
from langchain.llms import OpenAI
import requests
import time
import json
from PIL import Image
import numpy as np
import cv2
import azure.cognitiveservices.speech as speechsdk
import moviepy.editor as mp
from moviepy.editor import VideoFileClip, AudioFileClip, concatenate_audioclips
import os

# Set up the speech configuration
speech_config = speechsdk.SpeechConfig(subscription=os.environ.get(
    'SPEECH_KEY'), region=os.environ.get('SPEECH_REGION'))
audio_config = speechsdk.audio.AudioOutputConfig(use_default_speaker=True)
speech_config.speech_synthesis_voice_name = 'en-US-JennyNeural'
speech_synthesizer = speechsdk.SpeechSynthesizer(
    speech_config=speech_config, audio_config=audio_config)

API_KEY = os.getenv("LEAP_API_KEY")
openai.api_key = os.getenv("OPENAI_API_KEY")
st.title("CHILD CARE APP")
with st.sidebar:
    choice = option_menu(
        menu_title="MAIN MENU",
        options=["ASK-QUESTIONS", "ACTIVITIES"],
    )

# created a refresh button
if st.button("Refresh Model"):
    llm = OpenAI(model_name="text-davinci-003")
    st.write("Model refreshed.")

# If the model object is not present, it is created and stored in the session state,
# so that it can be used in subsequent runs of the app without being recreated every time.
if "llm" not in st.session_state:
    st.session_state.llm = OpenAI(model_name="text-davinci-003")

if choice == "ASK-QUESTIONS":
    st.subheader("Ask Questions About Your Child")
    llm = OpenAI(model_name="text-davinci-003", verbose=1)
    # Define the prompt template
    prompt_template = """Use the following pieces of context to answer the question at the end. If you don't know the answer, just say that you don't know, don't try to make up an answer.
    Make the response more detailed and relevant for the parents of the child.
    Context: {context}
    Question: {question}
    Answer:"""
    PROMPT = PromptTemplate(
        template=prompt_template, input_variables=["question", "context"],
    )

    # load index from disk
    index = GPTSimpleVectorIndex.load_from_disk('./data/index.json')
    user_input = st.text_area("ENTER YOUR TEXT")
    if st.button("GENERATE RESPONSE"):
        index_response = index.query(user_input)
        prompt = PROMPT.format(question=user_input,
                               context=index_response.response)
        response = llm(prompt)
        st.write(response)
        for s in index_response.source_nodes:
            url = s.extra_info['URL']
            st.write(f"<a href='{url}'>{url}</a>", unsafe_allow_html=True)


if "activities" not in st.session_state:
    st.session_state.activities = []

if "detail_prompts" not in st.session_state:
    st.session_state.detail_prompts = {}

if "results" not in st.session_state:
    st.session_state.results = {}

if choice == "ACTIVITIES":
    st.subheader("Ask The Activities For Your Child")

    llm = OpenAI(model_name="text-davinci-003")
    user_input = st.text_area("ENTER YOUR TEXT")
    if st.button("SUBMIT"):
        prompt_template = """Generate a list of 8 appropriate activity names that can help improve your child's skills and provide value to parents. Use good vocabulary and make sure the results are relevant to the child interests.
        If the provided keyword or issue is not relevant, say that please suggest a proper keyword or issue.

        Question: {question}"""
        prompt = PromptTemplate(
            template=prompt_template, input_variables=["question"]
        )
        prompt = prompt.format(question=user_input)

        llm = st.session_state.llm
        response = llm(prompt)

        activities = response.split("\n")
        st.session_state.activities = activities

        st.session_state.results = {}

    for i, activity in enumerate(st.session_state.activities):
        if not activity:
            continue

        col1, col2 = st.columns([6, 5])
        with col1:
            st.write(activity)

        with col2:
            if activity in st.session_state.detail_prompts:
                detail_prompt = st.session_state.detail_prompts[activity]
            else:
                detail_prompt_template = """Generate a detailed activity guide for the "{activity}" activity that includes 2 brief, step-by-step instructions. Each instruction should be a bullet point and include clear,
                concise language to help parents understand how to implement the activity with their child.
                Ensure that the instructions are designed to improve the child's skills or promote their development in some way.

                Instructions: {instructions}
                """
                detail_prompt = PromptTemplate(
                    template=detail_prompt_template, input_variables=[
                        "activity", "instructions"]
                )
                detail_prompt = detail_prompt.format(
                    activity=activity, instructions="")
                st.session_state.detail_prompts[activity] = detail_prompt

            result_key = f"{activity}_button_{i}"

            result = st.button(f"View More Details", key=result_key)
            st.session_state.results[result_key] = result
        if result:
            with st.expander("ACTIVITY DETAILS"):
                detail_prompt = st.session_state.detail_prompts[activity]
                detail_prompt = detail_prompt.format(
                    activity=activity, instructions="")
                detail_response = llm(detail_prompt)
                instructions = detail_response.split("\n")
                instruction_images = []

                def generate_image(model_id, instruction):
                    url = f"https://api.tryleap.ai/api/v1/images/models/{model_id}/inferences"

                    # write prompt here
                    image_prompt_template = """
                        Prompt Example: Generate a realistic image of a child sleeping peacefully in a dimly-lit bedroom, with soft blankets and pillows.digital art, concept art, dramatic lighting, intricate, highly detailed and animated.
                                        Generate a realistic image of a child celebrating a holiday or special occasion, such as a birthday or Christmas, with decorations and gifts. The image should have a festive, joyful feel and be highly detailed.
                                        Generate a realistic image of a child reading a book, with a lamp and a warm blanket.The image should have bright, vibrant colors and an animated feel.
                                        Generate a realistic image of a child practicing a musical instrument, with sheet music and other instruments nearby. The image should have warm, inviting colors and an animated feel.
                                        Generate a realistic image of a child playing outside in the rain, with rain boots and an umbrella. The image should be highly detailed and have a dynamic, lively feel.
                                        Generate a realistic image of a child washing hands under the tap. The image should be highly detailed, intricate, sharp focus and animated.
                                        Generate a realistic image of a child baking cookies in the kitchen with a parent, with ingredients and utensils on the counter. The image should have warm, inviting colors and an intricate, detailed feel.
                                        Generate a realistic image of a child playing a video game or using a computer, with headphones and a controller or keyboard. The image should have a tech-savvy, modern feel and be highly detailed.
                                        Generate a realistic image of a child learning and exploring in a classroom, with books, pencils, and other school supplies nearby. The image should have a scholarly, studious feel and be highly detailed.

                        Using the above set of examples, generate a prompt for
                        Generating a realistic image for{instruction}.The image needs to have a child, parents if required and other necessary things as per instruction with a clear, real, and bright background.
                        The image should be high resolution and should not be blurry or pixelated.
                        """

                    image_prompt = llm(
                        image_prompt_template.format(instruction=instruction))

                    payload = {
                        "prompt": image_prompt,
                        "negativePrompt": "unreal,unnatural,text,error,cropped,worst-quality,low-quality,ugly,duplicate,out of frame,mutated-hands,poorly-drawn-hands,poorly-drawn-face,mutation,deformed,blurry,bad-proportions,extra-limbs,cloned-face,disfigured,malformed-limbs,missing-arms,missing-legs,extra arms,extra-legs,fused fingers,too many fingers,long neck,watermark",
                        "steps": 30,
                        "width": 480,
                        "height": 480,
                        "promptStrength": 7.5,
                        "numberOfImages": 1,
                        "seed": 4523184
                    }

                    response = requests.post(
                        url, json=payload, headers=headers)
                    print(response.text)

                    data = json.loads(response.text)

                    inference_id = data["id"]
                    status = data["status"]

                    print(
                        f"Inference ID: {inference_id}. Status: {status}")
                    return inference_id, status

                def get_inference_job(model_id, inference_id):
                    url = f"https://api.tryleap.ai/api/v1/images/models/{model_id}/inferences/{inference_id}"

                    response = requests.get(url, headers=headers)
                    data = json.loads(response.text)

                    inference_id = data["id"]
                    state = data["state"]
                    image = None
                    if len(data["images"]):
                        image = data["images"][0]["uri"]

                    print(f"Inference ID: {inference_id}. State: {state}")
                    return inference_id, state, image

                for j, instruction in enumerate(instructions):
                    if not instruction:
                        continue

                    headers = {
                        "accept": "application/json",
                        "content-type": "application/json",
                        "authorization": f"Bearer {API_KEY}"
                    }

                    model_id = "1e7737d7-545e-469f-857f-e4b46eaa151d"

                    inference_id, status = generate_image(
                        model_id,
                        instruction=instruction,
                    )

                    while status != "finished":
                        time.sleep(10)
                        inference_id, status, image = get_inference_job(
                            model_id, inference_id)

                    instruction_images.append((instruction, image))

                img_array = []

                for i, (instruction, image) in enumerate(instruction_images):
                    col1, col2 = st.columns([2, 2])
                    with col1:
                        st.write(instruction)
                    with col2:
                        st.image(image)

                    img = np.array(Image.open(
                        requests.get(image, stream=True).raw))
                    img_array.append(img)

                audio_files = []
                height, width, layers = img_array[0].shape

                # Synthesize speech and save to audio file for each instruction image
                for i in range(len(instruction_images)):
                    text = instruction_images[i][0]
                    speech_synthesis_result = speech_synthesizer.speak_text_async(
                        text).get()

                    # Check if speech synthesis was successful
                    if speech_synthesis_result.reason == speechsdk.ResultReason.SynthesizingAudioCompleted:
                        # Convert the synthesized speech to a numpy array
                        speech_audio = speech_synthesis_result.audio_data
                        speech_audio = np.frombuffer(
                            speech_audio, dtype=np.int16)

                        # Save the speech audio to a WAV file with a unique file name
                        filename = f"speech_{i}.wav"
                        with wave.open(filename, "w") as wavfile:
                            wavfile.setparams(
                                (1, 2, 16000, len(speech_audio), "NONE", "not compressed"))
                            wavfile.writeframes(speech_audio.tobytes())

                        # Append audio file name to list
                        audio_files.append(filename)

                # Concatenate audio files into one file
                audio_clips = [mp.AudioFileClip(
                    audio_file) for audio_file in audio_files]
                audio_concatenated = mp.concatenate_audioclips(audio_clips)

                # Calculate the duration of the audio file
                audio_duration = audio_concatenated.duration

                # Calculate the desired fps based on the audio duration
                fps = len(img_array) / audio_duration

                # Create video writer object
                frameSize = (width, height)
                out = cv2.VideoWriter(
                    'output.mp4', cv2.VideoWriter_fourcc(*'MP4V'), fps, frameSize)

                # Write images to video
                for i in range(len(img_array)):
                    text = instruction_images[i][0]
                    # Convert image from RGB to BGR
                    img_bgr = cv2.cvtColor(img_array[i], cv2.COLOR_RGB2BGR)
                    # Update text size and position
                    font = cv2.FONT_HERSHEY_COMPLEX
                    scale = 0.3  # Update this value to adjust text size
                    # Update this value to adjust text thickness (increase for bold)
                    thickness = 1
                    text = instruction_images[i][0]
                    text_width, text_height = cv2.getTextSize(
                        text, font, scale, thickness)[0][:2]
                    x = 10  # Update this value to adjust horizontal position of text

                    # Check if text height exceeds image height
                    if text_height > height:
                        # Increase image height to accommodate text
                        # Update this value to adjust the additional height for text
                        new_height = text_height + 70
                        img_bgr = cv2.copyMakeBorder(
                            img_bgr, 0, new_height - height, 0, 0, cv2.BORDER_CONSTANT, None, value=(0, 0, 0))
                        height = new_height

                    # Update y position of text
                    y = height - 50  # Update this value to adjust vertical position of text

                    # Wrap text to next line if it exceeds image width
                    max_width = width - 20  # Update this value to adjust maximum width of text within image
                    if text_width > max_width:
                        lines = []
                        words = text.split(' ')
                        line = ''
                        for word in words:
                            if cv2.getTextSize(line + ' ' + word, font, scale, thickness)[0][0] <= max_width:
                                line += ' ' + word
                            else:
                                lines.append(line.strip())
                                line = word
                        lines.append(line.strip())

                        # Update y position for each line of text
                        for i, line in enumerate(lines):
                            # Draw a filled rectangle as background
                            rect_height = text_height + 5
                            rect_width, _ = cv2.getTextSize(
                                line, font, scale, thickness)[0]
                            rect_width += 10
                            rect_x = x
                            rect_y = y + (i * rect_height)
                            cv2.rectangle(img_bgr, (rect_x, rect_y), (rect_x +
                                          rect_width, rect_y + rect_height), (0, 255, 255), -1)
                            # Draw the text on top of the rectangle
                            cv2.putText(img_bgr, line, (x + 5, y + (i * rect_height) +
                                        text_height), font, scale, (0, 0, 0), thickness, cv2.LINE_AA)
                    else:
                        # Draw a filled rectangle as background
                        rect_height = text_height + 5
                        rect_width, _ = cv2.getTextSize(
                            text, font, scale, thickness)[0]
                        rect_width += 10
                        rect_x = x
                        rect_y = y
                        cv2.rectangle(img_bgr, (rect_x, rect_y), (rect_x +
                                      rect_width, rect_y + rect_height), (0, 255, 255), -1)
                        # Draw the text on top of the rectangle
                        cv2.putText(img_bgr, text, (x + 5, y + text_height),
                                    font, scale, (0, 0, 0), thickness, cv2.LINE_AA)

                    # Write the image with overlay and audio to the video file
                    out.write(img_bgr)

                # Release the video file
                out.release()
                audio_concatenated.write_audiofile("output_audio.wav")

                # Load video file and concatenate with audio file
                video_clip = mp.VideoFileClip("output.mp4")
                audio_clip = mp.AudioFileClip("output_audio.wav")
                final_clip = video_clip.set_audio(audio_clip)
                final_clip.write_videofile("output_final.mp4")

                # Delete intermediate files
                os.remove("output_audio.wav")

                # enter the filename with filepath
                video_file = open('output_final.mp4', 'rb')
                video_bytes = video_file.read()  # reading the file
                st.video(video_bytes)
