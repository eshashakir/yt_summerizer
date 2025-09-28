# YouTube Transcript to Notes Converter

A  Streamlit application that converts YouTube video transcripts into detailed, AI-powered notes using OpenAI's GPT models. Perfect for students, researchers, and content creators who want to quickly extract key information from YouTube videos.

## 🚀 Features

- **YouTube Video Processing**: Extract transcripts from any YouTube video with captions
- **AI-Powered Summarization**: Uses OpenAI GPT-3.5-turbo to generate concise, detailed notes
- **Smart Chunking**: Handles very long transcripts by processing them in chunks for better accuracy
- **Multi-language Support**: Automatically detects and processes transcripts in various languages
- **Modern UI**: Clean, responsive interface optimized for desktop and mobile
- **Video Preview**: Shows video thumbnail for better user experience

## 📋 Prerequisites

- Python 3.7 or higher
- OpenAI API key
- Internet connection

## 🛠️ Installation

1. **Clone the repository**

   ```bash
   git clone <your-repo-url>
   cd yt
   ```
2. **Install dependencies**

   ```bash
   pip install -r requirements.txt
   ```
3. **Set up environment variables**
   Create a `.env` file in the project root and add your OpenAI API key:

   ```
   OPENAI_API_KEY=your_openai_api_key_here
   ```

## 🚀 Usage

1. **Start the application**

   ```bash
   streamlit run app.py
   ```
2. **Open your browser**
   Navigate to `http://localhost:8501` (or the URL shown in your terminal)
3. **Enter a YouTube URL**

   - Paste any YouTube video URL in the input field
   - The app will show a preview of the video
   - Click "Generate Detailed Notes" to process the transcript
4. **Get your notes**

   - The AI will analyze the transcript and generate detailed notes
   - Notes are limited to 250 words for conciseness
   - Long videos are automatically processed in chunks for better accuracy

## 📦 Dependencies

- `streamlit` - Web application framework
- `openai` - OpenAI API client
- `youtube_transcript_api` - YouTube transcript extraction
- `python-dotenv` - Environment variable management
- `pathlib` - Path manipulation utilities

## 🔧 Configuration

The application uses the following environment variables:

- `OPENAI_API_KEY`: Your OpenAI API key (required)

## 📝 How It Works

1. **URL Validation**: Checks if the provided URL is a valid YouTube link
2. **Video ID Extraction**: Extracts the video ID from various YouTube URL formats
3. **Transcript Retrieval**: Fetches available transcripts, prioritizing English
4. **AI Processing**: Uses OpenAI GPT-3.5-turbo to summarize the transcript
5. **Smart Chunking**: For very long transcripts, processes them in chunks for better results
6. **Note Generation**: Creates concise, detailed notes within 250 words

## 🌐 Supported YouTube URL Formats

- `https://www.youtube.com/watch?v=VIDEO_ID`
- `https://youtu.be/VIDEO_ID`
- `https://www.youtube.com/embed/VIDEO_ID`
