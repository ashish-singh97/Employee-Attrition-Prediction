import os
import csv
import re
from googleapiclient.discovery import build
from textblob import TextBlob
from flask import Flask, request, render_template, redirect, url_for
import matplotlib
matplotlib.use('Agg')  # Use the Agg backend to avoid GUI-related issues
import matplotlib.pyplot as plt
import csv
from transformers import pipeline
from urllib.parse import unquote
import seaborn as sns
import numpy as np
from wordcloud import WordCloud
import nltk
nltk.download("wordnet")
nltk.download("stopwords")
nltk.download("punkt")
nltk.download('omw-1.4')
nltk.download("averaged_perceptron_tagger")
from nltk.corpus import stopwords
from nltk.tokenize import word_tokenize
from transformers import pipeline
app = Flask(__name__)
from dotenv import load_dotenv

load_dotenv()
# Set up the YouTube Data API using your API key
api_key = os.getenv('api_key')
api_key = ""# put your google api key here.
youtube = build('youtube', 'v3', developerKey=api_key)

# Initialize the sentiment analysis pipeline
sentiment_pipeline = pipeline("sentiment-analysis")


def get_video_details(video_url, output_csv):
    # Extract the video ID from the URL
    video_id = re.search(r'[?&]v=([^&]+)', video_url).group(1) if 'v=' in video_url else video_url.split('/')[-1]

    # Get video details, including description
    video_response = youtube.videos().list(id=video_id, part='snippet').execute()
    video_details = video_response['items'][0]['snippet']

    # Description of the video
    video_description = video_details['description']

    # Store video details in a CSV file
    with open(output_csv, 'w', newline='', encoding='utf-8') as csvfile:
        fieldnames = ['YouTube ID', 'Description']
        writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerow({'YouTube ID': video_id, 'Description': video_description})

def get_video_comments(video_url, output_csv):
    
    if not isinstance(video_url, str):
        print("Invalid video URL: Video URL is not a string")
        return []
    video_url = unquote(video_url)
    print("Video URL:", video_url)
    # Extract the video ID from the URL
    video_id = re.search(r'[?&]v=([^&]+)', video_url).group(1) if 'v=' in video_url else video_url.split('/')[-1]

    # Get all video comments along with user IDs and usernames
    all_comments = []
    next_page_token = None

    while True:
        comments_response = youtube.commentThreads().list(
            videoId=video_id,
            part='snippet',
            textFormat='plainText',
            pageToken=next_page_token
        ).execute()

        for comment in comments_response['items']:
            comment_text = comment['snippet']['topLevelComment']['snippet']['textDisplay']
            user_id = comment['snippet']['topLevelComment']['snippet']['authorChannelId']['value']

            # Get the username associated with the user ID
            user_info_response = youtube.channels().list(
                id=user_id,
                part='snippet'
            ).execute()

            username = user_info_response['items'][0]['snippet']['title']

            all_comments.append({'text': comment_text, 'user_id': user_id, 'username': username})

        next_page_token = comments_response.get('nextPageToken')

        if not next_page_token:
            break

    # Store comments, user IDs, and usernames in a CSV file
    with open(output_csv, 'w', newline='', encoding='utf-8') as csvfile:
        fieldnames = ['YouTube ID', 'User ID', 'Username', 'Comment']
        writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
        writer.writeheader()
        for comment_info in all_comments:
            writer.writerow({'YouTube ID': video_id, 'User ID': comment_info['user_id'], 'Username': comment_info['username'], 'Comment': comment_info['text']})
    return all_comments
def perform_sentiment_analysis(input_csv, output_csv):
    # Ensure input_csv is a valid file path
    if not os.path.isfile(input_csv):
        print("Invalid input CSV file: File not found")
        return []

    sentiment_results = []  # Initialize an empty list to store the results

    with open(input_csv, 'r', encoding='utf-8') as csvfile:
        reader = csv.DictReader(csvfile)
        for row in reader:
            user_id = row['User ID']
            comment = row['Comment']

            # Split the comment into smaller segments if it's too long
            max_segment_length = 512  # Adjust this based on the model's maximum sequence length
            comment_segments = [comment[i:i + max_segment_length] for i in range(0, len(comment), max_segment_length)]

            keywords = []  # Store keywords for this comment

            for segment in comment_segments:
                # Perform sentiment analysis on the segment
                sentiment_result = sentiment_pipeline(segment)

                if sentiment_result:
                    # Extract sentiment and confidence values
                    sentiment = sentiment_result[0]['label']
                    confidence = sentiment_result[0]['score']

                    # Tokenize the segment and extract keywords
                    tokens = word_tokenize(segment)
                    tokens = [word.lower() for word in tokens if word.isalpha()]

                    # Remove stopwords
                    stop_words = set(stopwords.words('english'))
                    filtered_tokens = [word for word in tokens if word not in stop_words]

                    # Count the frequency of each word
                    word_freq = nltk.FreqDist(filtered_tokens)

                    # Extract the most common keywords
                    common_keywords = word_freq.most_common(10)

                    keywords.extend([keyword for keyword, frequency in common_keywords])

                    # Append the result to the list
                    sentiment_results.append({'User ID': user_id, 'Comment': segment, 'Sentiment': sentiment, 'Confidence': confidence, 'Keywords': ', '.join(keywords)})
                else:
                    print(f"Failed to analyze sentiment for: {segment}")

    if sentiment_results:
        with open(output_csv, 'w', newline='', encoding='utf-8') as new_csv_file:
            fieldnames = ['User ID', 'Comment', 'Sentiment', 'Confidence', 'Keywords']
            writer = csv.DictWriter(new_csv_file, fieldnames=fieldnames)
            writer.writeheader()
            for result in sentiment_results:
                writer.writerow(result)

        print("Sentiment analysis results have been saved to", output_csv)

    return sentiment_results




@app.route('/', methods=['GET', 'POST'])
def index():
    if request.method == 'POST':
        search_query = request.form['search_query']
        #max_results = int(request.form['max_results'])
        video_urls = search_and_store_youtube_videos(search_query)
        return render_template('index.html', video_urls=video_urls)
    return render_template('index.html')
import os

@app.route('/dashboard', methods=['GET', 'POST'])
def dashboard():
    # Define the paths to your image files
    sentiment_plot_path = 'static/sentiment_plot.png'
    sentiment_pie_chart_path = 'static/sentiment_pie_chart.png'
    line_plot_path = 'static/line_plot.png'
    scatter_plot_path = 'static/scatter_plot.png'
    word_cloud_path = 'static/word_cloud.png'

    if request.method == 'POST':
        video_url = request.form['video_url']
        
        # Delete image files when a new analysis is performed
        for path in [sentiment_plot_path, sentiment_pie_chart_path, line_plot_path, scatter_plot_path, word_cloud_path]:
            if os.path.exists(path):
                os.remove(path)

        # The rest of your analysis code here...
        comments_output_csv = 'comments.csv'
        comments = get_video_comments(video_url, comments_output_csv)
        sentiment_input_csv = 'comments.csv'
        sentiment_output_csv = 'comments_with_sentiment.csv'
        sentiment_results = perform_sentiment_analysis(sentiment_input_csv, sentiment_output_csv)
        sentiment_counts = get_sentiment_counts(sentiment_results)
        pie_plot = plot_sentiment_pie(sentiment_counts)
        bar_chat = plot_sentiment_distribution(sentiment_counts)
        line_x_data = list(range(1, len(sentiment_results) + 1))
        line_y_data = [result['Confidence'] for result in sentiment_results]
        line_x_label = 'Comment Index'
        line_y_label = 'Sentiment Confidence'
        line_title = 'Sentiment Confidence Over Comments'
        line_plot = plot_line_plot(line_x_data, line_y_data, line_x_label, line_y_label, line_title)
        scatter_url = plot_scatter_plot(sentiment_results)
        
        # Generate the word cloud and save it
        word_cloud_url = generate_word_cloud(comments)
        keyword_word_cloud_url = generate_keyword_word_cloud([result['Keywords'] for result in sentiment_results])
        return render_template('dashboard.html',keyword_word_cloud_url= keyword_word_cloud_url, comments=comments, sentiment_results=sentiment_results, word_cloud_url=word_cloud_url, video_url=video_url, sentiment_counts=sentiment_counts, scatter_url=scatter_url,line_plot = line_plot , bar_chat = bar_chat , pie_plot = pie_plot)

    video_url = request.args.get('video_url')
    return render_template('dashboard.html', video_url=video_url)


def get_sentiment_counts(sentiment_results):
    sentiment_counts = {'POSITIVE': 0, 'NEGATIVE': 0, 'NEUTRAL': 0}

    for result in sentiment_results:
        sentiment = result['Sentiment']
        if sentiment in sentiment_counts:
            sentiment_counts[sentiment] += 1

    return sentiment_counts


def plot_sentiment_distribution(sentiment_counts):
    plt.figure(figsize=(8, 6))
    sns.set_style("whitegrid")
    sns.barplot(x=list(sentiment_counts.keys()), y=list(sentiment_counts.values()))
    plt.xlabel('Sentiment')
    plt.ylabel('Count')
    plt.title('Sentiment Distribution')
    plt.savefig('static/sentiment_plot.png')  # Save the sentiment distribution plot
    plt.close()
    return 'static/sentiment_plot.png'
def plot_sentiment_pie(sentiment_counts):
    labels = sentiment_counts.keys()
    sizes = sentiment_counts.values()
    colors = ['lightgreen', 'lightcoral', 'lightskyblue']

    plt.figure(figsize=(8, 6))
    plt.pie(sizes, labels=labels, colors=colors, autopct='%1.1f%%', startangle=140)
    plt.axis('equal')  # Equal aspect ratio ensures that pie is drawn as a circle.
    plt.title('Sentiment Distribution')
    plt.savefig('static/sentiment_pie_chart.png')  # Save the pie chart
    plt.close()
    return 'static/sentiment_pie_chart.png'
def plot_tape_diagram(sentiment_counts):
    plt.figure(figsize=(8, 6))
    sns.set_style("whitegrid")
    sns.barplot(x=list(sentiment_counts.values()), y=list(sentiment_counts.keys()))
    plt.xlabel('Count')
    plt.ylabel('Sentiment')
    plt.title('Sentiment Distribution')
    plt.savefig('static/tape_diagram.png')  # Save the tape diagram
    plt.close()    
    return 'static/tape_diagram.png'
def plot_scatter_plot(sentiment_results):
    x_data = [result['Sentiment'] for result in sentiment_results]
    y_data = [result['Confidence'] for result in sentiment_results]
    x_label = 'Sentiment'
    y_label = 'Confidence'
    title = 'Sentiment Confidence Scatter Plot'

    plt.figure(figsize=(8, 6))
    plt.scatter(x_data, y_data, marker='o', c='blue', label='Scatter Plot')
    plt.xlabel(x_label)
    plt.ylabel(y_label)
    plt.title(title)
    plt.legend()
    plt.grid(True)
    plt.savefig('static/scatter_plot.png')  # Save the scatter plot
    plt.close()
    return 'static/scatter_plot.png'
def plot_line_plot(x_data, y_data, x_label, y_label, title):
    plt.figure(figsize=(8, 6))
    plt.plot(x_data, y_data, marker='o', linestyle='-')
    plt.xlabel(x_label)
    plt.ylabel(y_label)
    plt.title(title)
    line_url = 'static/line_plot.png'  # Define the file path
    plt.savefig(line_url)  # Save the line plot
    plt.close()
    return 'static/line_plot.png'
def generate_word_cloud(comments):
    # Extract the text from the comments and concatenate it into a single string
    comment_text = ' '.join(comment['text'] for comment in comments)

    # Generate the word cloud
    wordcloud = WordCloud(width=800, height=400, background_color='white').generate(comment_text)

    # Plot the WordCloud image
    plt.figure(figsize=(8, 4))
    plt.imshow(wordcloud, interpolation='bilinear')
    plt.axis('off')

    # Save the word cloud to an image file
    plt.savefig('static/word_cloud.png')

    # Return the URL to the generated word cloud image
    return 'static/word_cloud.png'

def generate_keyword_word_cloud(keywords):
    # Join the keywords into a single string
    keyword_text = ' '.join(keywords)

    # Generate the word cloud
    wordcloud = WordCloud(width=800, height=400, background_color='white').generate(keyword_text)

    # Plot the WordCloud image
    plt.figure(figsize=(8, 4))
    plt.imshow(wordcloud, interpolation='bilinear')
    plt.axis('off')

    # Save the word cloud to an image file
    plt.savefig('static/keyword_word_cloud.png')

    # Return the URL to the generated keyword word cloud image
    return 'static/keyword_word_cloud.png'
def search_and_store_youtube_videos(query, max_results=30):
    search_response = youtube.search().list(
        q=query,
        type='video',
        part='id',
        maxResults=max_results  # You can adjust maxResults to the desired number of results
    ).execute()

    video_urls = []
    for search_result in search_response.get('items', []):
        if search_result['id']['kind'] == 'youtube#video':
            video_id = search_result['id']['videoId']
            video_url = f'https://www.youtube.com/watch?v={video_id}'
            video_urls.append(video_url)

    return video_urls




if __name__ == '__main__':
    app.run(debug=True, port=5001)  # Use port 5001 (or any other available port)

