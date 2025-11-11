import streamlit as st
import google.generativeai as genai
import os
from dotenv import load_dotenv
import json

# Load environment variables
load_dotenv()

# Load the API Key from the environment variable
GOOGLE_API_KEY = os.getenv("AIzaSyB19r9SJ4ynVodpRpLip-8zc_L1QrTKa-U")
if GOOGLE_API_KEY:
    genai.configure(api_key= 'AIzaSyB19r9SJ4ynVodpRpLip-8zc_L1QrTKa-U')
else:
    st.error("Google API Key not found. Please configure it in the .env file.")

def extract_text_from_uploaded_file(uploaded_file):
    try:
        return uploaded_file.read().decode("utf-8")
    except UnicodeDecodeError:
        try:
            return uploaded_file.read().decode("latin-1")
        except Exception as e:
            st.error(f"Error decoding the file. Please make sure it's a text-based file (such as .txt or .pdf): {e}")
            return None

def analyze_resume(resume_text, job_description):
    """Analyzes a resume for its ATS compatibility using Gemini."""
    prompt = f"""
    Analyze the following resume text and provide an ATS compatibility score on a scale of 1 to 10,
    where 1 is very poor and 10 is excellent, as well as a short explanation for the score, with comparison to the provided job description.
    Also provide key areas for improvement in the resume to make it more compatible with the job description.

    Resume Text:
    {resume_text}

    Job Description:
    {job_description}

    Provide the score in JSON format like:
        
        {{"score": number, "explanation": string, "improvements": list}}
    """

    try:
        # Use the correct method to generate a response
        response = genai.generate_text(model="gemini-pro", prompt=prompt)

        # Return the raw text response
        return response.text if hasattr(response, "text") else None
    except Exception as e:
        st.error(f"Error during API call: {e}")
        return None

def main():
    st.title("ATS Resume Analyzer")

    # File upload and text area for job description
    resume_file = st.file_uploader("Upload your resume (txt or pdf):", type=["txt", "pdf"])
    job_description = st.text_area("Paste the job description here:")

    analysis_result = None  # Variable to store the analysis result

    if st.button("Analyze"):
        if resume_file and job_description:
            with st.spinner("Analyzing your resume..."):
                resume_text = extract_text_from_uploaded_file(resume_file)
                if resume_text:
                    analysis_result = analyze_resume(resume_text, job_description)

        else:
            st.warning("Please upload a resume and paste a job description to proceed.")

    # Display the analysis result
    if analysis_result:
        try:
            analysis_json = json.loads(analysis_result)

            # Render the JSON output
            st.subheader("ATS Analysis Result")
            st.metric("ATS Score", analysis_json.get("score", "N/A"))
            st.write(f"**Explanation:** {analysis_json.get('explanation', 'No explanation provided.')}")
            st.write("**Improvements:**")
            improvements = analysis_json.get("improvements", [])
            if improvements and isinstance(improvements, list):
                for item in improvements:
                    st.markdown(f"- {item}")
            else:
                st.write("No specific improvements found.")

            # Render raw JSON for debugging or additional context
            st.subheader("Raw JSON Result")
            st.json(analysis_json)

        except json.JSONDecodeError:
            st.error(f"Could not decode analysis results. Raw Output: {analysis_result}")
        except Exception as e:
            st.error(f"Unexpected error: {e}")

if __name__ == "__main__":
    main()
