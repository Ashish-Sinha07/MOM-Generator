import os
import streamlit as st
import google.generativeai as genai
from pdf_extractor import text_extractor
from word_extractor import doc_text_extract
from image2text import extract_text_image

# lets configure genai model
gemini_key = os.getenv('GEMINI-API-KEY-3')
genai.configure(api_key=gemini_key)
model = genai.GenerativeModel('gemini-2.5-flash-lite',generation_config={'temperature':0.9})

# Lets create the sidebar
st.sidebar.title('Upload Your Notes.')
st.sidebar.subheader('Only upload Images, PDFs, DOCX')
user_file = st.sidebar.file_uploader('Upload Here:',type=['pdf','docx','png','jpeg','jpg','jfif'])

if user_file:
    st.sidebar.success('File Uploaded Successfully.')
    if user_file.type == 'application/pdf':
        user_text = text_extractor(user_file)
    elif user_file.type in ['image/png','image/jpeg','image/jpg','image/jfif']:
        user_text = extract_text_image(user_file)
    elif user_file.type == 'application/vnd.openxmlformats-officedocument.wordprocessingml.document':
        user_text = doc_text_extract(user_file)
    else:
        st.sidebar.error('Please enter the correct file type [pdf,docx,image].')

# Lets create main page
st.title(':orange[MoM generator:-] :green[AI asisted Minutes of Meeting Generator.]')
st.subheader(':violet[This application create generalize minutes of meetings from notes]')
st.write('''
Follow the steps need to follow:-
1. Upload the notes in PDF,DOCX, Image format in sidebar.
2. CLick "Generate" to generate the MoM''')

if st.button('Generate'):
    with st.spinner('Please Wait.....'):
        prompt = f'''
                <Role> You are an expert in writing and formatting Minutes of Meetings.
                <Goal> Create Minutes of Meetings from the notes user has provided.
                <Context> The user has provided some rough notes as text. Here are the notes: {user_text}
                <Format> The output must follow the below format:
                * Title: Assume title of the meeting.
                * Agenda: Assume agenda of the meeting.
                * Attendees: Name of the attendees (If name of the attendies are not there keep it NA.)
                * Date and Place: Date and Place of the meeting, if not provided keep it Online.
                * Body: The body should follow the following sequence of points.
                    * Key Points discussed.
                    * Highlight any decision that has been taken.
                    * Mention Actionable Items.
                    * Mention any deadline if discussed.
                    * Next meeting date if discussed.
                    * Add a 2-3 line of summary.
                <Instructions>
                * Use bullet points and highlight the important keyword by making them bold.
                * Generate the output in docx format.

                '''
        response  = model.generate_content(prompt)
        st.write(response.text)

    if st.download_button(label='Download',
                       data=response.text,
                       file_name='mom_generated.txt',
                       mime='text/plain'):
        st.success('Your File has been downloaded')