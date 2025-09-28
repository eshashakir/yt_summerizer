import streamlit as st
from dotenv import load_dotenv
import os
import re
from openai import OpenAI
from youtube_transcript_api import YouTubeTranscriptApi

load_dotenv() ##load all the environment variables

# Configure OpenAI API
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

prompt="""You are Yotube video summarizer. You will be taking the transcript text
and summarizing the entire video and providing the important summary in points
within 250 words. Please provide the summary of the text given here:  """


## getting the transcript data from yt videos
def extract_transcript_details(youtube_video_url):
    try:
        # Check if the URL is a YouTube link
        if not any(domain in youtube_video_url.lower() for domain in ['youtube.com', 'youtu.be']):
            raise ValueError("This application only works with YouTube videos. Please provide a valid YouTube URL.")
        
        # Extract video ID from various YouTube URL formats
        video_id = None
        
        # Handle different YouTube URL formats
        if "youtube.com/watch?v=" in youtube_video_url:
            video_id = youtube_video_url.split("v=")[1].split("&")[0]
        elif "youtu.be/" in youtube_video_url:
            video_id = youtube_video_url.split("youtu.be/")[1].split("?")[0]
        elif "youtube.com/embed/" in youtube_video_url:
            video_id = youtube_video_url.split("embed/")[1].split("?")[0]
        
        if not video_id:
            raise ValueError("Invalid YouTube URL format. Please provide a valid YouTube video URL.")
        
        # Create API instance
        ytt_api = YouTubeTranscriptApi()
        
        # First, try to get available transcripts
        try:
            transcript_list = ytt_api.list(video_id)
            st.info(f"Available transcripts: {[t.language for t in transcript_list]}")
            
            # Try to find a transcript in preferred languages (English first, then any available)
            transcript = None
            try:
                # Try English first
                transcript = transcript_list.find_transcript(['en'])
            except:
                # If English not available, try to get any available transcript
                try:
                    transcript = transcript_list.find_transcript([t.language_code for t in transcript_list])
                except:
                    # If that fails, get the first available transcript
                    if transcript_list:
                        transcript = transcript_list[0]
            
            if transcript:
                fetched_transcript = transcript.fetch()
                # Convert to text format
                transcript_text = ""
                for snippet in fetched_transcript:
                    transcript_text += " " + snippet.text
                return transcript_text
            else:
                raise Exception("No transcripts found")
                
        except Exception as list_error:
            # Fallback: try direct fetch with multiple language options
            try:
                fetched_transcript = ytt_api.fetch(video_id, languages=['en', 'hi', 'ur', 'es', 'fr', 'de'])
                transcript_text = ""
                for snippet in fetched_transcript:
                    transcript_text += " " + snippet.text
                return transcript_text
            except:
                raise list_error

    except Exception as e:
        st.error(f"Error extracting transcript: {str(e)}")
        return None
    
## getting the summary based on Prompt from OpenAI
def generate_openai_content(transcript_text, prompt):
    try:
        # Truncate transcript if it's too long (roughly 12,000 characters to stay within token limits)
        max_transcript_length = 12000
        if len(transcript_text) > max_transcript_length:
            st.warning(f"Transcript is very long ({len(transcript_text)} characters). Truncating to first {max_transcript_length} characters for processing.")
            transcript_text = transcript_text[:max_transcript_length] + "..."
        
        # Use a more efficient prompt
        system_prompt = "You are a YouTube video summarizer. Summarize the transcript in key points within 250 words."
        user_prompt = f"Please summarize this YouTube video transcript:\n\n{transcript_text}"
        
        response = client.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt}
            ],
            max_tokens=500,
            temperature=0.7
        )
        return response.choices[0].message.content
    except Exception as e:
        st.error(f"Error generating summary: {str(e)}")
        return None

## Alternative function for very long transcripts using chunking
def generate_openai_content_chunked(transcript_text, prompt):
    try:
        # Split transcript into chunks if it's very long
        chunk_size = 10000  # characters per chunk
        chunks = []
        
        if len(transcript_text) > chunk_size:
            for i in range(0, len(transcript_text), chunk_size):
                chunk = transcript_text[i:i + chunk_size]
                chunks.append(chunk)
        else:
            chunks = [transcript_text]
        
        # Process each chunk and get summaries
        chunk_summaries = []
        for i, chunk in enumerate(chunks):
            response = client.chat.completions.create(
                model="gpt-3.5-turbo",
                messages=[
                    {"role": "system", "content": "Summarize this part of a YouTube video transcript in key points."},
                    {"role": "user", "content": f"Summarize this transcript chunk:\n\n{chunk}"}
                ],
                max_tokens=300,
                temperature=0.7
            )
            chunk_summaries.append(response.choices[0].message.content)
        
        # Combine all chunk summaries
        combined_summary = " ".join(chunk_summaries)
        
        # Create final summary from chunk summaries
        final_response = client.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=[
                {"role": "system", "content": "You are a YouTube video summarizer. Create a comprehensive summary from multiple transcript summaries in key points within 250 words."},
                {"role": "user", "content": f"Create a final summary from these transcript summaries:\n\n{combined_summary}"}
            ],
            max_tokens=500,
            temperature=0.7
        )
        return final_response.choices[0].message.content
        
    except Exception as e:
        st.error(f"Error generating summary: {str(e)}")
        return None

# Custom CSS for desktop-friendly styling
st.markdown("""
<style>
    .main-header {
        text-align: center;
        color: #1f1f1f;
        font-size: 2rem;
        font-weight: 600;
        margin-bottom: 1rem;
    }
    .subtitle {
        text-align: center;
        color: #666;
        font-size: 1rem;
        margin-bottom: 2rem;
    }
    .input-section {
        background: #f8f9fa;
        padding: 1.5rem;
        border-radius: 8px;
        border: 1px solid #e9ecef;
        margin-bottom: 1.5rem;
    }
    .video-preview {
        background: #ffffff;
        padding: 1rem;
        border-radius: 8px;
        border: 1px solid #e9ecef;
        margin: 1rem 0;
    }
    .summary-container {
        background: #ffffff;
        padding: 1.5rem;
        border-radius: 8px;
        border: 1px solid #e9ecef;
        margin-top: 1.5rem;
    }
    .summary-title {
        color: #1f1f1f;
        font-size: 1.25rem;
        font-weight: 600;
        margin-bottom: 1rem;
    }
    .summary-content {
        background: #f8f9fa;
        padding: 1rem;
        border-radius: 6px;
        line-height: 1.6;
        border: 1px solid #e9ecef;
    }
    .stButton > button {
        background: #dc3545;
        color: white;
        border: none;
        border-radius: 6px;
        padding: 0.5rem 1rem;
        font-size: 1rem;
        font-weight: 500;
        transition: all 0.2s ease;
    }
    .stButton > button:hover {
        background: #c82333;
    }
    .stTextInput > div > div > input {
        border-radius: 6px;
        border: 1px solid #ced4da;
        padding: 0.5rem 0.75rem;
        font-size: 1rem;
    }
    .stTextInput > div > div > input:focus {
        border-color: #dc3545;
        box-shadow: 0 0 0 0.2rem rgba(220, 53, 69, 0.25);
    }
    .main-container {
        max-width: 1200px;
        margin: 0 auto;
        padding: 1rem;
    }
    .two-column {
        display: flex;
        gap: 2rem;
        align-items: flex-start;
    }
    .left-column {
        flex: 1;
    }
    .right-column {
        flex: 1;
    }
    @media (max-width: 768px) {
        .two-column {
            flex-direction: column;
        }
    }
</style>
""", unsafe_allow_html=True)

# Main header
st.markdown('<h1 class="main-header">YouTube Transcript to Notes Converter</h1>', unsafe_allow_html=True)
st.markdown('<p class="subtitle">Transform any YouTube video into detailed, AI-powered notes</p>', unsafe_allow_html=True)

# Input section
st.markdown('<div class="input-section">', unsafe_allow_html=True)
st.markdown("**Enter YouTube Video URL**")
youtube_link = st.text_input("YouTube Video URL", placeholder="https://www.youtube.com/watch?v=...", label_visibility="collapsed")

if youtube_link:
    # Extract video ID for thumbnail display
    video_id = None
    if "youtube.com/watch?v=" in youtube_link:
        video_id = youtube_link.split("v=")[1].split("&")[0]
    elif "youtu.be/" in youtube_link:
        video_id = youtube_link.split("youtu.be/")[1].split("?")[0]
    elif "youtube.com/embed/" in youtube_link:
        video_id = youtube_link.split("embed/")[1].split("?")[0]
    
    if video_id:
        st.markdown('<div class="video-preview">', unsafe_allow_html=True)
        st.markdown("**Video Preview**")
        st.image(f"http://img.youtube.com/vi/{video_id}/0.jpg", use_container_width=True)
        st.markdown('</div>', unsafe_allow_html=True)

st.markdown('</div>', unsafe_allow_html=True)

# Generate button
if st.button("Generate Detailed Notes", use_container_width=True):
    if youtube_link:
        with st.spinner("Processing your video transcript..."):
            transcript_text = extract_transcript_details(youtube_link)
            
            if transcript_text:
                # Use chunked approach for very long transcripts
                if len(transcript_text) > 15000:  # If transcript is very long
                    summary = generate_openai_content_chunked(transcript_text, prompt)
                else:
                    summary = generate_openai_content(transcript_text, prompt)
                
                if summary:
                    st.markdown('<div class="summary-container">', unsafe_allow_html=True)
                    st.markdown('<h2 class="summary-title">Detailed Notes</h2>', unsafe_allow_html=True)
                    st.markdown('<div class="summary-content">', unsafe_allow_html=True)
                    st.write(summary)
                    st.markdown('</div>', unsafe_allow_html=True)
                    st.markdown('</div>', unsafe_allow_html=True)
            else:
                st.error("Failed to extract transcript. Please check the video URL and ensure the video has captions.")
    else:
        st.warning("Please enter a YouTube video link first.")




