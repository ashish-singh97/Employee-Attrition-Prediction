YouTube Sentiment Analysis App
This application performs sentiment analysis on YouTube video comments. Users can search for YouTube videos using a query, analyze the sentiment of the comments, and visualize the results through various plots and charts.

Installation
Follow the steps below to set up and run the application on different operating systems.


1. Create and Activate a Virtual Environment
Linux/MacOS:
python3 -m venv myenv
source myenv/bin/activate
Windows:

python -m venv myenv
.\myenv\Scripts\activate
2. Install Requirements
Install the required Python packages using pip:


pip install -r requirements.txt
3. Set up Environment Variables
Create a .env file in the root directory of your project and add the YouTube Data API key:

makefile
Copy code
api_key=your_youtube_api_key_here
4. Run the Application
After setting up the environment, you can run the Flask application:

bash
Copy code
python app.py
Usage
Once the application is running:

Open your web browser and navigate to http://localhost:5001.
Enter a search query to find YouTube videos related to your query.
Click on a video URL to analyze the sentiment of its comments.
View various plots and charts representing sentiment analysis results.
Additional Notes
The application uses the YouTube Data API to fetch video details and comments. Make sure to provide a valid API key in the .env file.
Sentiment analysis is performed using the TextBlob library and visualized using Matplotlib and Seaborn.