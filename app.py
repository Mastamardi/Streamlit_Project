import streamlit as st
import pandas as pd
st.title('Hello, i am Omkar Babu Mastamardi')
st.write('this app is running in Macbook M1 AIR')


name=st.text_input("Enter Your Name Here")
if st.button("Say hello"):
    st.success(f"Hello , {name} ! 🫡")

num =st.slider("select a number",0,100,25)
st.write(f'square of {num} is {num**2}')



st.subheader("📂 Upload a CSV File")
uploaded_file = st.file_uploader("Choose a CSV file", type="csv")
if uploaded_file is not None:
    df = pd.read_csv(uploaded_file)
    st.write(df.head())
    st.line_chart(df)

